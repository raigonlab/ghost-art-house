from django.apps import AppConfig


class CheckoutConfig(AppConfig):
    """Checkout: the winner's payment with Stripe and the order."""

    default_auto_field = 'django.db.models.BigAutoField'
    name = 'checkout'
