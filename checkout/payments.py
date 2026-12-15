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
    If the total changed since (the buyer chose a frame), the amount on
    Stripe is updated first, so it always matches the order.
    https://docs.stripe.com/api/payment_intents/update
    """
    _use_secret_key()
    if order.stripe_payment_intent_id:
        intent = stripe.PaymentIntent.retrieve(order.stripe_payment_intent_id)
        if intent.amount != order.total_in_cents:
            intent = stripe.PaymentIntent.modify(
                intent.id, amount=order.total_in_cents
            )
        return intent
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


def read_webhook_event(payload, signature):
    """
    Return the event Stripe sent, or None if its signature does not match
    our webhook secret, so a forged notice can never mark an order paid.
    https://docs.stripe.com/webhooks#verify-official-libraries
    """
    if not signature:
        return None
    try:
        return stripe.Webhook.construct_event(
            payload, signature, settings.STRIPE_WEBHOOK_SECRET
        )
    except (ValueError, stripe.SignatureVerificationError):
        return None


def confirmed_amount(payment_intent_id):
    """
    Ask Stripe itself whether a payment succeeded, and for how much.
    A notice is trusted only after this second check, so even a leaked
    webhook secret cannot mark an order paid. Returns None otherwise.
    """
    _use_secret_key()
    try:
        intent = stripe.PaymentIntent.retrieve(payment_intent_id)
    except stripe.StripeError:
        return None
    if intent.status != 'succeeded':
        return None
    return intent.amount_received
