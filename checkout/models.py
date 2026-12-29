"""Models for the checkout app: the winner's order and its deadline."""

from datetime import timedelta
from decimal import ROUND_HALF_UP, Decimal

from django.conf import settings
from django.db import models
from django.db.models import Q
from django.utils import timezone

from auctions.models import Auction

# The house's share of the winning bid, the promise on the For artists
# page: 5%, never more. Shipping and the frame go to the artist in full
COMMISSION_RATE = Decimal('0.05')


class OrderQuerySet(models.QuerySet):
    """Selections of orders, defined once and used by every page."""

    def pending_for(self, user):
        """The user's orders still waiting for payment, within 48 hours."""
        return self.filter(
            buyer=user,
            status=Order.Status.AWAITING_PAYMENT,
            payment_due_at__gt=timezone.now(),
        )

    def expire_overdue(self):
        """Lapse every unpaid order past its deadline, in one query."""
        return self.filter(
            status=Order.Status.AWAITING_PAYMENT,
            payment_due_at__lte=timezone.now(),
        ).update(status=Order.Status.EXPIRED)

    def confirm_payment(self, payment_intent_id, amount_received):
        """
        Mark as paid the order of a payment Stripe has confirmed, once.
        The amount must match the order's total. The update only touches
        an unpaid order, so a repeated notice from Stripe changes nothing,
        and two notices at the same moment cannot both count. A payment
        confirmed just after the deadline still counts: the buyer could
        only start it while the order could be paid.
        """
        order = self.filter(
            stripe_payment_intent_id=payment_intent_id
        ).first()
        if order is None or amount_received != order.total_in_cents:
            return 0
        return self.filter(
            pk=order.pk,
            status__in=[Order.Status.AWAITING_PAYMENT, Order.Status.EXPIRED],
        ).update(status=Order.Status.PAID, paid_at=timezone.now())


class Order(models.Model):
    """
    The sale that follows an auction won with a bid. It copies the amount
    and shipping price, so it reads like a receipt that never changes.
    """

    # The winner has this long to pay, from the end of the auction
    PAYMENT_WINDOW = timedelta(hours=48)

    class Status(models.TextChoices):
        AWAITING_PAYMENT = 'awaiting_payment', 'Awaiting payment'
        PAID = 'paid', 'Paid'
        EXPIRED = 'expired', 'Expired'

    # PROTECT: an auction or a buyer with an order is never deleted
    auction = models.OneToOneField(
        Auction, on_delete=models.PROTECT, related_name='order'
    )
    buyer = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT,
        related_name='orders',
    )
    amount = models.DecimalField(max_digits=8, decimal_places=2)
    shipping_price = models.DecimalField(max_digits=8, decimal_places=2)
    # The buyer's framing choice, copied from the artwork at checkout
    framed = models.BooleanField(default=False)
    framing_price = models.DecimalField(
        max_digits=8, decimal_places=2, default=0
    )
    # Working days to dispatch after payment, frame included
    dispatch_days = models.PositiveSmallIntegerField(default=0)
    status = models.CharField(
        max_length=20, choices=Status.choices,
        default=Status.AWAITING_PAYMENT,
    )
    payment_due_at = models.DateTimeField()
    # Empty until Stripe confirms the payment
    paid_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    # Shipping address, filled in by the buyer at checkout
    full_name = models.CharField(max_length=100, blank=True)
    address_line1 = models.CharField('Address', max_length=120, blank=True)
    address_line2 = models.CharField(
        'Address line 2 (optional)', max_length=120, blank=True
    )
    city = models.CharField(max_length=60, blank=True)
    postcode = models.CharField(max_length=20, blank=True)
    country = models.CharField(max_length=60, blank=True)

    # Links the order to its payment on Stripe
    stripe_payment_intent_id = models.CharField(max_length=255, blank=True)

    objects = OrderQuerySet.as_manager()

    class Meta:
        ordering = ['-created_at']
        constraints = [
            # One Stripe payment can never belong to two orders
            models.UniqueConstraint(
                fields=['stripe_payment_intent_id'],
                condition=~Q(stripe_payment_intent_id=''),
                name='unique_payment_intent',
            ),
        ]

    def __str__(self):
        return f'Order for {self.auction.artwork}'

    @property
    def total(self):
        """What the buyer pays: winning bid, shipping and any frame. No fee."""
        return self.amount + self.shipping_price + self.framing_price

    @property
    def commission(self):
        """The house's 5% of the winning bid, rounded to the cent."""
        return (self.amount * COMMISSION_RATE).quantize(
            Decimal('0.01'), rounding=ROUND_HALF_UP
        )

    @property
    def artist_receives(self):
        """What the sale brings the artist: the total less commission."""
        return self.total - self.commission

    def offers_framing(self):
        """True when the artist offers a frame for this artwork."""
        return self.auction.artwork.framing_price is not None

    def choose_framing(self, framed):
        """
        Copy the buyer's choice and the artist's frame price and days onto
        the order. A frame is only added when the artist offers one, so a
        forged form cannot add it; the total always comes from here.
        """
        artwork = self.auction.artwork
        self.framed = bool(framed) and self.offers_framing()
        self.framing_price = artwork.framing_price if self.framed else 0
        self.dispatch_days = artwork.dispatch_days + (
            artwork.framing_days if self.framed else 0
        )

    @property
    def total_in_cents(self):
        """The total as Stripe expects it: a whole number of cents."""
        return int(self.total * 100)

    def can_be_paid(self):
        """Still waiting for payment, and within the 48 hours."""
        return (
            self.status == self.Status.AWAITING_PAYMENT
            and self.payment_due_at > timezone.now()
        )

    def has_shipping_address(self):
        return all((
            self.full_name, self.address_line1, self.city,
            self.postcode, self.country,
        ))
