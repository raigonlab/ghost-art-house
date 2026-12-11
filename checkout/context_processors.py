"""Context processors for the checkout app."""

from .models import Order


def pending_payment(request):
    """Give every page the user's order awaiting payment, if any."""
    if not request.user.is_authenticated:
        return {}
    order = (
        Order.objects.pending_for(request.user)
        .select_related('auction__artwork')
        .first()
    )
    return {'pending_order': order}
