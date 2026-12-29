"""Models for the auctions app: an auction of one artwork and its bids."""

from decimal import Decimal

from django.apps import apps
from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models, transaction
from django.db.models import F, Max, Q
from django.db.models.functions import Coalesce
from django.utils import timezone

from artworks.models import Artwork

# Each new bid must beat the current one by at least this much
BID_INCREMENT = Decimal('1')

# How many works the More by and Similar works rows show
RELATED_SHOWN = 4

# How each order status reads, for the winner and for the artist. Written
# out because checkout builds on auctions, never the other way round
WINNER_PAYMENT_LABELS = {
    'awaiting_payment': 'Payment pending',
    'paid': 'Paid',
    'expired': 'Payment expired',
}
ARTIST_RESULT_LABELS = {
    'awaiting_payment': 'Awaiting payment',
    'paid': 'Sold',
    'expired': 'Payment expired',
}


def format_euros(amount):
    """'€1,130' for whole euros, '€1,130.50' otherwise."""
    if amount == amount.to_integral_value():
        return f'€{amount:,.0f}'
    return f'€{amount:,.2f}'


class AuctionQuerySet(models.QuerySet):
    """Selections of auctions, defined once and used by every page."""

    def live(self):
        """
        Auctions open for bids right now: live, not past their end, and of
        a public artwork. One past its end leaves the list at once, even
        before it is formally closed.
        """
        return self.filter(
            status=Auction.Status.LIVE,
            ends_at__gt=timezone.now(),
            artwork__in=Artwork.objects.public(),
        )

    def search(self, words):
        """
        Auctions whose artwork matches the words in its title, its
        artist's name, its medium or its description, ignoring case.
        Only the start of a word counts, so "rai" finds the artist Rai
        and never the inside of "portrait". The ORM escapes the words, so
        a search can never change the query.
        """
        words = words.strip()
        if not words:
            return self
        match = Q()
        for field in ('title', 'artist__display_name', 'medium',
                      'description'):
            # At the very start of the text, or after a space
            match |= Q(**{f'artwork__{field}__istartswith': words})
            match |= Q(**{f'artwork__{field}__icontains': f' {words}'})
        return self.filter(match)

    def described_as(self, style='', colour='', mood=''):
        """
        Auctions whose artwork has the given style, colour and mood. An
        empty value means any, so the filters combine freely.
        """
        tags = {'style': style, 'colour': colour, 'mood': mood}
        return self.filter(**{
            f'artwork__{name}': value for name, value in tags.items() if value
        })

    def shaped(self, shape=''):
        """
        Auctions whose artwork is vertical (taller than wide), horizontal
        (wider than tall) or square, worked out from its height and width
        by the database. An empty value means any shape.
        """
        height, width = 'artwork__height_cm', 'artwork__width_cm'
        rules = {
            Artwork.Shape.VERTICAL: {f'{height}__gt': F(width)},
            Artwork.Shape.HORIZONTAL: {f'{width}__gt': F(height)},
            Artwork.Shape.SQUARE: {height: F(width)},
        }
        if shape not in rules:
            return self
        return self.filter(**rules[shape])

    def with_price_now(self):
        """
        Add price_now to each auction: the highest bid, or the starting
        price before the first bid. The same rule as current_price, worked
        out by the database, so a list of auctions needs one query.
        """
        return self.annotate(
            price_now=Coalesce(Max('bids__amount'), 'starting_price')
        )

    def more_by(self, artwork):
        """
        Other works on sale by the same artist, ending first first: the
        "More by" row under an artwork. Four at most, with their price.
        """
        return (
            self.live().with_price_now()
            .filter(artwork__artist=artwork.artist)
            .exclude(artwork=artwork)
            .select_related('artwork__artist')
            .order_by('ends_at')[:RELATED_SHOWN]
        )

    def similar_to(self, artwork):
        """
        Works on sale by other artists that share the artwork's style or
        its mood: the "Similar works" row. Four at most, with their price.
        """
        return (
            self.live().with_price_now()
            .exclude(artwork__artist=artwork.artist)
            .filter(
                Q(artwork__style=artwork.style)
                | Q(artwork__mood=artwork.mood)
            )
            .select_related('artwork__artist')
            .order_by('ends_at')[:RELATED_SHOWN]
        )

    def bid_on_by(self, user):
        """Every auction the user has bid on, once each."""
        return self.filter(bids__bidder=user).distinct()

    def close_ended(self):
        """Close every live auction already past its end."""
        overdue = self.filter(
            status=Auction.Status.LIVE, ends_at__lte=timezone.now()
        )
        for auction in overdue:
            auction.close_if_ended()


class Auction(models.Model):
    """
    One auction of one artwork. An artwork can be auctioned again later,
    but only one of its auctions may be live at a time.
    """

    class Status(models.TextChoices):
        LIVE = 'live', 'Live'
        ENDED = 'ended', 'Ended'
        CANCELLED = 'cancelled', 'Cancelled'

    # PROTECT: an artwork with an auction history is never deleted
    artwork = models.ForeignKey(
        Artwork, on_delete=models.PROTECT, related_name='auctions'
    )
    starting_price = models.DecimalField(
        'Starting price (€)', max_digits=8, decimal_places=2,
        validators=[MinValueValidator(Decimal('1'))],
        help_text='The lowest first bid. At least €1.',
    )
    starts_at = models.DateTimeField(default=timezone.now)
    ends_at = models.DateTimeField()
    status = models.CharField(
        max_length=10, choices=Status.choices, default=Status.LIVE
    )

    objects = AuctionQuerySet.as_manager()

    class Meta:
        ordering = ['ends_at']
        constraints = [
            # The database itself refuses a second live auction of the same
            # artwork, even if two requests arrive at the same moment:
            # https://docs.djangoproject.com/en/5.2/ref/models/constraints/#condition
            models.UniqueConstraint(
                fields=['artwork'],
                condition=models.Q(status='live'),
                name='one_live_auction_per_artwork',
            ),
        ]

    def __str__(self):
        return f'Auction of {self.artwork}'

    def highest_bid(self):
        """The leading bid, or None before the first bid."""
        return self.bids.order_by('-amount').first()

    @property
    def current_price(self):
        """The highest bid, or the starting price before the first bid."""
        highest = self.highest_bid()
        return highest.amount if highest else self.starting_price

    @property
    def bid_count(self):
        return self.bids.count()

    @property
    def minimum_bid(self):
        """The lowest amount the next bid may be."""
        highest = self.highest_bid()
        if highest:
            return highest.amount + BID_INCREMENT
        return self.starting_price

    def get_order(self):
        """The order that followed this auction, or None."""
        # A missing one-to-one raises an AttributeError subclass
        return getattr(self, 'order', None)

    def bid_status_for(self, user):
        """Where a bidder stands, in words: Winning, Outbid, Won or Lost."""
        highest = self.highest_bid()
        leading = highest is not None and highest.bidder_id == user.pk
        if self.status == self.Status.LIVE:
            return 'Winning' if leading else 'Outbid'
        if not leading:
            return 'Lost'
        order = self.get_order()
        if order is None:
            return 'Won'
        return f'Won · {WINNER_PAYMENT_LABELS[order.status]}'

    @property
    def result_label(self):
        """How the auction ended, for its artist, in words."""
        if self.status == self.Status.LIVE:
            return 'Live'
        if self.status == self.Status.CANCELLED:
            return 'Cancelled'
        order = self.get_order()
        if order is None:
            return 'Unsold'
        return ARTIST_RESULT_LABELS[order.status]

    def is_open(self):
        """Live and not yet past its end time."""
        return (
            self.status == self.Status.LIVE and self.ends_at > timezone.now()
        )

    def check_bid(self, user, amount):
        """Raise a ValidationError with the reason if this bid is not valid."""
        if not self.is_open():
            raise ValidationError('This auction has ended.')
        if self.artwork.artist.user_id == user.pk:
            raise ValidationError('You cannot bid on your own artwork.')
        highest = self.highest_bid()
        if highest and highest.bidder_id == user.pk:
            raise ValidationError('You already have the highest bid.')
        if amount < self.minimum_bid:
            raise ValidationError(
                f'Your bid must be at least {format_euros(self.minimum_bid)}.'
            )

    def close_if_ended(self):
        """
        Close the auction once its end has passed and, if it has bids,
        create the winner's order. The row is locked, so two requests
        closing at the same moment can never create two orders.
        """
        # Looked up by name: checkout builds on auctions, so importing it
        # at the top of this file would make the imports go in a circle
        order_model = apps.get_model('checkout', 'Order')
        with transaction.atomic():
            locked = Auction.objects.select_for_update().get(pk=self.pk)
            if (locked.status != self.Status.LIVE
                    or locked.ends_at > timezone.now()):
                return
            locked.status = self.Status.ENDED
            locked.save(update_fields=['status'])
            winning = locked.highest_bid()
            if winning:
                order_model.objects.create(
                    auction=locked,
                    buyer=winning.bidder,
                    amount=winning.amount,
                    shipping_price=locked.artwork.shipping_price,
                    dispatch_days=locked.artwork.dispatch_days,
                    payment_due_at=(
                        locked.ends_at + order_model.PAYMENT_WINDOW
                    ),
                )
        self.status = locked.status

    def place_bid(self, user, amount):
        """
        Save a bid, one at a time. The auction's row is locked until the
        bid is saved, so a second bid arriving at the same moment waits,
        then is checked against the new highest bid:
        https://docs.djangoproject.com/en/5.2/ref/models/querysets/#select-for-update
        """
        with transaction.atomic():
            locked = Auction.objects.select_for_update().get(pk=self.pk)
            # Checked again on fresh data: this copy may be out of date
            locked.check_bid(user, amount)
            return Bid.objects.create(
                auction=locked, bidder=user, amount=amount
            )

    def clean(self):
        """Keep the auction consistent before it is saved."""
        if self.ends_at and self.starts_at and self.ends_at <= self.starts_at:
            raise ValidationError(
                {'ends_at': 'The end must be after the start.'}
            )
        if self.artwork_id is None:
            return
        if self.artwork.status != Artwork.Status.APPROVED:
            raise ValidationError(
                'Only approved artworks can be auctioned.'
            )
        # The friendly check for the user; the constraint above is the
        # safety net
        if self.status == self.Status.LIVE:
            other_live = Auction.objects.filter(
                artwork=self.artwork, status=self.Status.LIVE
            ).exclude(pk=self.pk)
            if other_live.exists():
                raise ValidationError(
                    'This artwork already has a live auction.'
                )


class Bid(models.Model):
    """One bid by one user in one auction. Bids are never edited."""

    # PROTECT: an auction or a user with bids is never deleted
    auction = models.ForeignKey(
        Auction, on_delete=models.PROTECT, related_name='bids'
    )
    bidder = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT,
        related_name='bids',
    )
    amount = models.DecimalField(max_digits=8, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-amount']
        constraints = [
            # Two bids of the same amount can never both stand
            models.UniqueConstraint(
                fields=['auction', 'amount'], name='unique_amount_per_auction'
            ),
        ]

    def __str__(self):
        return f'{format_euros(self.amount)} on {self.auction.artwork}'
