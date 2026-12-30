"""Context shared by every page: the theme the visitor chose, and the
house's contact email."""

from django.conf import settings

# The themes on offer; the first is the default
THEMES = ('black', 'white')
THEME_COOKIE = 'theme'


def chosen_theme(request):
    """Return the visitor's theme from its cookie, or the default."""
    theme = request.COOKIES.get(THEME_COOKIE)
    return theme if theme in THEMES else THEMES[0]


def theme(request):
    """Give every template the theme, so the page is drawn in it."""
    return {'theme': chosen_theme(request)}


def house(request):
    """Give every template the house's email, for the footer."""
    return {'contact_email': settings.CONTACT_EMAIL}
