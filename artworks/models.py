"""Models for the artworks app."""

from django.core.exceptions import ValidationError
from django.core.validators import (
    FileExtensionValidator,
    MaxValueValidator,
    MinValueValidator,
)
from django.db import models, transaction
from django.db.models import Max, Q
from django.utils import timezone

from accounts.models import ArtistProfile
from ghost_art_house.validators import (
    IMAGE_FORMATS,
    MAX_IMAGE_MB,
    validate_image_size,
)


def validate_year_not_in_future(year):
    """An artwork cannot have been made after the current year."""
    if year > timezone.now().year:
        raise ValidationError('The year cannot be in the future.')


class ArtworkQuerySet(models.QuerySet):
    """Ready-made selections of artworks, so each rule is written once."""

    def public(self):
        """Artworks anyone may see: approved, by an artist whose account
        is still active."""
        return self.filter(
            status=Artwork.Status.APPROVED, artist__user__is_active=True
        )

    def awaiting_first_auction(self):
        """Approved artworks that have never been put up for auction:
        the ones whose artist should be told they can start one."""
        return self.filter(
            status=Artwork.Status.APPROVED, auctions__isnull=True
        )

    def sold(self):
        """Artworks whose sale is paid, each with its sold_price."""
        return self.with_sold_price().filter(sold_price__isnull=False)

    def with_sold_price(self):
        """
        Add sold_price to each artwork: its winning bid once the sale is
        paid, or None. One query for the whole gallery. The status is
        written out because checkout builds on this app, never the other
        way round.
        """
        return self.annotate(
            sold_price=Max(
                'auctions__order__amount',
                filter=Q(auctions__order__status='paid'),
            )
        )


class Artwork(models.Model):
    """One physical artwork submitted by an artist for review."""

    class Status(models.TextChoices):
        PENDING = 'pending', 'Pending review'
        APPROVED = 'approved', 'Approved'
        REJECTED = 'rejected', 'Rejected'

    # Three fixed lists, so buyers can filter the auctions. Fixed choices,
    # not free tags: every artwork is described in the same words, and a
    # filter never misses a work spelt differently
    class Style(models.TextChoices):
        ABSTRACT = 'abstract', 'Abstract'
        FIGURATIVE = 'figurative', 'Figurative'
        MINIMAL = 'minimal', 'Minimal'
        EXPRESSIONIST = 'expressionist', 'Expressionist'
        LINE = 'line', 'Line drawing'

    class Colour(models.TextChoices):
        MONO = 'mono', 'Black & white'
        WARM = 'warm', 'Warm'
        COOL = 'cool', 'Cool'
        VIVID = 'vivid', 'Vivid'
        EARTH = 'earth', 'Earth & neutral'

    class Mood(models.TextChoices):
        CALM = 'calm', 'Calm'
        JOYFUL = 'joyful', 'Joyful'
        INTENSE = 'intense', 'Intense'
        SOMBRE = 'sombre', 'Sombre'
        CONTEMPLATIVE = 'contemplative', 'Contemplative'

    # Not a stored field: the shape follows from the height and width,
    # so it can never disagree with them. Buyers filter by it
    class Shape(models.TextChoices):
        VERTICAL = 'vertical', 'Vertical'
        HORIZONTAL = 'horizontal', 'Horizontal'
        SQUARE = 'square', 'Square'

    # PROTECT: an artwork always keeps its author
    artist = models.ForeignKey(
        ArtistProfile, on_delete=models.PROTECT, related_name='artworks'
    )
    title = models.CharField(max_length=120)
    medium = models.CharField(
        max_length=120, help_text='For example: oil on canvas.'
    )
    # Numbers, not free text: they are validated, read the same way on
    # every artwork and give the gallery each artwork's real proportions
    height_cm = models.PositiveSmallIntegerField(
        'Height (cm)', validators=[MinValueValidator(1)]
    )
    width_cm = models.PositiveSmallIntegerField(
        'Width (cm)', validators=[MinValueValidator(1)]
    )
    depth_cm = models.PositiveSmallIntegerField(
        'Depth (cm)', null=True, blank=True,
        validators=[MinValueValidator(1)],
        help_text='Optional. Leave empty for works on paper.',
    )
    signed = models.BooleanField(
        'Signed by the artist', default=False
    )
    year = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1900), validate_year_not_in_future]
    )
    description = models.TextField(max_length=3000)
    image = models.ImageField(
        upload_to='ghost-art-house/artworks/',
        validators=[
            FileExtensionValidator(IMAGE_FORMATS),
            validate_image_size,
        ],
        help_text=f'JPG, PNG or WebP, up to {MAX_IMAGE_MB} MB.',
    )
    # Optional: the artwork photographed in a room, so buyers see its
    # scale and presence. Checked like the main image
    room_image = models.ImageField(
        'Photo in a room',
        upload_to='ghost-art-house/rooms/',
        blank=True,
        validators=[
            FileExtensionValidator(IMAGE_FORMATS),
            validate_image_size,
        ],
        help_text=(
            'Optional: the artwork on a wall, to show its scale. JPG, PNG '
            f'or WebP, up to {MAX_IMAGE_MB} MB.'
        ),
    )
    # Blank in the database, so artworks submitted before these lists
    # still validate; the artist's form requires all three
    style = models.CharField(
        max_length=20, choices=Style.choices, blank=True
    )
    colour = models.CharField(
        max_length=20, choices=Colour.choices, blank=True
    )
    mood = models.CharField(
        max_length=20, choices=Mood.choices, blank=True
    )
    alt_text = models.CharField(
        'Image description',
        max_length=250,
        help_text='Describe what the image shows, for people who use '
                  'screen readers.',
    )
    status = models.CharField(
        max_length=10, choices=Status.choices, default=Status.PENDING
    )
    rejection_reason = models.TextField(blank=True)
    # Buyers see the full cost before bidding: the price plus shipping
    shipping_price = models.DecimalField(
        'Shipping price (€)', max_digits=7, decimal_places=2,
        validators=[MinValueValidator(0)],
        help_text='A fixed price for sending the artwork. 0 for free.',
    )
    ships_from = models.CharField(
        'Ships from', max_length=60, help_text='The country it is sent from.'
    )
    dispatch_days = models.PositiveSmallIntegerField(
        'Days to dispatch',
        validators=[MinValueValidator(1), MaxValueValidator(60)],
        help_text='Working days to send the unframed artwork after payment.',
    )
    framing_price = models.DecimalField(
        max_digits=8, decimal_places=2, null=True, blank=True,
        validators=[MinValueValidator(1)],
        help_text='Optional. Price in euros for a frame.',
    )
    framing_days = models.PositiveSmallIntegerField(
        'Extra days for framing',
        null=True, blank=True,
        validators=[MinValueValidator(1), MaxValueValidator(60)],
        help_text='Optional. Extra working days needed to frame it.',
    )
    created_at = models.DateTimeField(auto_now_add=True)

    objects = ArtworkQuerySet.as_manager()

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title

    def can_be_changed(self):
        """
        Whether the artist may still edit or delete this artwork: only
        until it receives its first bid, so bidders know what they bid on.
        """
        return not self.auctions.filter(bids__isnull=False).exists()

    def can_be_auctioned(self):
        """
        Whether the artist may start an auction: the artwork is approved,
        has no live auction, and is neither sold nor waiting for the
        winner's payment. Statuses are written out because the auctions
        and checkout apps build on this one, never the other way round.
        """
        return (
            self.status == self.Status.APPROVED
            and not self.auctions.filter(status='live').exists()
            and not self.auctions.filter(
                order__status__in=['awaiting_payment', 'paid']
            ).exists()
        )

    def save(self, *args, **kwargs):
        # A reason belongs only to a rejection: any other status drops it,
        # whichever page or action saves the artwork
        if self.status != self.Status.REJECTED:
            self.rejection_reason = ''
        super().save(*args, **kwargs)

    def approve(self):
        """Approve the artwork for auction."""
        self.status = self.Status.APPROVED

    def is_mono(self):
        """Black and white, like the charcoal drawings on white paper."""
        return self.colour == self.Colour.MONO

    def is_landscape(self):
        """Wider than tall: the Drift gives it a wider place."""
        return self.width_cm > self.height_cm

    def has_live_auction(self):
        return self.auctions.filter(status='live').exists()

    def mark_for_review(self):
        """
        An edited artwork is reviewed again before it can go to auction,
        so its live auction (which has no bids, or the artwork could not
        be edited) is cancelled. Returns how many auctions were cancelled.
        """
        self.status = self.Status.PENDING
        return self.auctions.filter(status='live').update(status='cancelled')

    def delete_with_empty_auctions(self):
        """
        Delete the artwork together with its auctions that never received a
        bid: they hold no history worth keeping. If any auction has bids,
        the database refuses (ProtectedError) and nothing is deleted.
        """
        with transaction.atomic():
            self.auctions.filter(bids__isnull=True).delete()
            self.delete()

    @property
    def size_label(self):
        """The size as buyers read it: height × width (× depth) cm."""
        sides = [self.height_cm, self.width_cm, self.depth_cm]
        return ' × '.join(str(side) for side in sides if side) + ' cm'

    def clean(self):
        """
        A rejection always carries a reason for the artist, and framing is
        offered with both a price and a time, or not at all.
        """
        if self.status == self.Status.REJECTED and not self.rejection_reason:
            raise ValidationError(
                {'rejection_reason': 'Give a reason when rejecting an '
                                     'artwork, so the artist knows what to '
                                     'change.'}
            )
        has_price = self.framing_price is not None
        has_days = self.framing_days is not None
        if has_price and not has_days:
            raise ValidationError(
                {'framing_days': 'Add the extra days needed for framing.'}
            )
        if has_days and not has_price:
            raise ValidationError(
                {'framing_price': 'Add the price of framing.'}
            )
