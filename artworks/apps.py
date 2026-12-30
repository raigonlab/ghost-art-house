from django.apps import AppConfig


class ArtworksConfig(AppConfig):
    """Artworks: what artists publish, and the curator's review."""

    default_auto_field = 'django.db.models.BigAutoField'
    name = 'artworks'
