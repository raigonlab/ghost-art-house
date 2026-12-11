"""Models for the auctions app: an auction of one artwork."""

from decimal import Decimal

from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models
from django.utils import timezone

from artworks.models import Artwork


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

    @property
    def current_price(self):
        """The price to beat. Until bids exist (B2, #26), the starting price."""
        return self.starting_price

    @property
    def bid_count(self):
        """How many bids the auction has. Zero until bids exist (B2, #26)."""
        return 0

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
