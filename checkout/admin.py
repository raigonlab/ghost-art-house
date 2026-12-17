"""Admin panel settings for the checkout app."""

from django.contrib import admin

from auctions.models import format_euros

from .models import Order


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    """
    The curator follows every order here, to help a buyer or an artist
    with a problem. An order is a receipt: only the site creates it and
    only Stripe's confirmed payment marks it paid, so nobody can add,
    change or delete one here.
    """

    list_display = (
        'auction', 'buyer', 'total', 'status', 'payment_due_at', 'paid_at'
    )
    list_filter = ('status',)
    search_fields = ('auction__artwork__title', 'buyer__username')
    fieldsets = (
        ('Sale', {'fields': (
            'auction', 'buyer', 'amount', 'shipping_price', 'status',
            'payment_due_at', 'paid_at', 'stripe_payment_intent_id',
            'created_at',
        )}),
        ('Shipping address', {'fields': (
            'full_name', 'address_line1', 'address_line2', 'city',
            'postcode', 'country',
        )}),
    )
    readonly_fields = ('created_at',)

    @admin.display(description='Total')
    def total(self, order):
        return format_euros(order.total)

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
