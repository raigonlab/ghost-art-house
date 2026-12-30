from django.apps import AppConfig


class AuctionsConfig(AppConfig):
    """Auctions: the auction of each artwork and its bids."""

    default_auto_field = 'django.db.models.BigAutoField'
    name = 'auctions'
