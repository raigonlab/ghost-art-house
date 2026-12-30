"""Middleware for the home app: the demo that keeps itself fresh."""

from datetime import timedelta
from io import StringIO

from django.conf import settings
from django.core.cache import cache
from django.core.exceptions import MiddlewareNotUsed
from django.core.management import CommandError, call_command
from django.utils import timezone

from checkout.models import Order
from home.management.commands.refresh_demo import PAY_NOW_TITLE

# How often a visit may look at the demo, and how much of Hook's payment
# window must be left for the demo to count as fresh
CHECK_EVERY = timedelta(hours=1)
FRESH_FOR = timedelta(hours=24)
CACHE_KEY = 'demo-refresh-checked'


class DemoRefreshMiddleware:
    """
    The live site is assessed weeks after its last deploy, when every demo
    auction would be over and Hook's 48 hours to pay long gone. Free hosting
    runs no scheduled tasks, so a visit does the work: at most once an hour,
    if Hook's payment has less than a day left, or collector-a has paid for
    it, refresh_demo runs, the same command a deploy runs. It touches only
    the demo artworks.
    Off unless the DEMO_AUTO_REFRESH environment variable is True.
    Middleware pattern from Django's documentation:
    https://docs.djangoproject.com/en/5.2/topics/http/middleware/
    """

    def __init__(self, get_response):
        if not settings.DEMO_AUTO_REFRESH:
            # Django then leaves this middleware out entirely
            raise MiddlewareNotUsed
        self.get_response = get_response

    def __call__(self, request):
        # cache.add only stores the key if it is absent: one look an hour
        if cache.add(CACHE_KEY, True, CHECK_EVERY.total_seconds()):
            if not self.demo_is_fresh():
                self.refresh()
        return self.get_response(request)

    def demo_is_fresh(self):
        """True while Hook waits for payment with a day or more left."""
        return Order.objects.filter(
            auction__artwork__title=PAY_NOW_TITLE,
            status=Order.Status.AWAITING_PAYMENT,
            payment_due_at__gte=timezone.now() + FRESH_FOR,
        ).exists()

    def refresh(self):
        try:
            call_command('refresh_demo', stdout=StringIO())
        except CommandError:
            # No demo data on this site: nothing to renew
            pass
