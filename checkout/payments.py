"""
The only place that talks to Stripe. Views ask here for a payment; the
amount always comes from the order on the server, never from the browser.
Calls follow Stripe's documentation for the Payment Element:
https://docs.stripe.com/payments/accept-a-payment?platform=web&ui=elements
"""

import stripe
from django.conf import settings


def _use_secret_key():
    stripe.api_key = settings.STRIPE_SECRET_KEY


def get_payment_intent(order):
    """
    Return the order's PaymentIntent, creating it on the first visit.
    Reusing it on later visits means the buyer is never charged twice.
    """
    _use_secret_key()
    if order.stripe_payment_intent_id:
        return stripe.PaymentIntent.retrieve(order.stripe_payment_intent_id)
    intent = stripe.PaymentIntent.create(
        amount=order.total_in_cents,
        currency=settings.STRIPE_CURRENCY,
        metadata={'order_id': order.pk},
        automatic_payment_methods={'enabled': True},
    )
    order.stripe_payment_intent_id = intent.id
    order.save(update_fields=['stripe_payment_intent_id'])
    return intent


def get_payment_status(order):
    """Ask Stripe how the order's payment stands, e.g. 'succeeded'."""
    _use_secret_key()
    return stripe.PaymentIntent.retrieve(order.stripe_payment_intent_id).status
