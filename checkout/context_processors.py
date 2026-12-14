"""Context processors for the checkout app."""

from django.conf import settings

from .models import Order


def pending_payment(request):
    """
    Give every page the user's order awaiting payment, if any, and the
    Stripe public key, which is safe to show in the page.
    """
    context = {'STRIPE_PUBLIC_KEY': settings.STRIPE_PUBLIC_KEY}
    if request.user.is_authenticated:
        context['pending_order'] = (
            Order.objects.pending_for(request.user)
            .select_related('auction__artwork')
            .first()
        )
    return context
