from django.apps import AppConfig


class AccountsConfig(AppConfig):
    """Accounts: registration, login and artist profiles."""

    default_auto_field = 'django.db.models.BigAutoField'
    name = 'accounts'
