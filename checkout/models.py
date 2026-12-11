"""Models for the checkout app: the winner's order and its deadline."""

from datetime import timedelta

from django.conf import settings
from django.db import models
from django.utils import timezone

from auctions.models import Auction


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
    status = models.CharField(
        max_length=20, choices=Status.choices,
        default=Status.AWAITING_PAYMENT,
    )
    payment_due_at = models.DateTimeField()
    created_at = models.DateTimeField(auto_now_add=True)

    objects = OrderQuerySet.as_manager()

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'Order for {self.auction.artwork}'
