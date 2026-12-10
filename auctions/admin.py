"""Admin panel settings for the auctions app."""

from django.contrib import admin

from .models import Auction


@admin.register(Auction)
class AuctionAdmin(admin.ModelAdmin):
    """
    The curator follows auctions here but does not create or change them:
    artists start auctions on the site. Cancelling arrives with D2 (#37).
    """

    list_display = (
        'artwork', 'starting_price', 'starts_at', 'ends_at', 'status'
    )
    list_filter = ('status',)
    search_fields = ('artwork__title',)
    readonly_fields = (
        'artwork', 'starting_price', 'starts_at', 'ends_at', 'status'
    )

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
