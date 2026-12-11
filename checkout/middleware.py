"""Middleware for the checkout app: the clock that closes auctions."""

from auctions.models import Auction

from .models import Order


class AuctionClockMiddleware:
    """
    Free hosting runs no background tasks, so time-based changes happen
    when a page is requested: before each request is answered, auctions
    past their end are closed and unpaid orders past 48 hours expire.
    Both queries look only for overdue rows, so they are cheap.
    Middleware pattern from Django's documentation:
    https://docs.djangoproject.com/en/5.2/topics/http/middleware/
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        Auction.objects.close_ended()
        Order.objects.expire_overdue()
        return self.get_response(request)
