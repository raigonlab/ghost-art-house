"""Views for the home app."""

from django.db.models import Prefetch
from django.shortcuts import redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from artworks.models import Artwork
from auctions.models import Auction

from .context_processors import THEME_COOKIE, THEMES

# The home page shows the show as a wall to scroll: three times the
# Drift's pattern of eight. The full list stays on the auctions page
HOME_ARTWORK_COUNT = 24


def choose_story(artworks):
    """
    Choose the artwork that tells the story at the top of the page: of
    those on sale with a photo in a room, the one whose auction ends
    first. None if there is none; the page then opens with words only.
    """
    candidates = [a for a in artworks if a.live_auctions and a.room_image]
    if not candidates:
        return None
    return min(candidates, key=lambda a: a.live_auctions[0].ends_at)


def hang_collection(artworks):
    """
    Hang the newest sold artwork third, so a visitor meets a ghost on the
    first rows of the wall and sees at once that works here really sell.
    The others keep their order, newest first.
    """
    sold = [a for a in artworks if a.sold_price]
    if not sold:
        return artworks
    rest = [a for a in artworks if a is not sold[0]]
    return rest[:2] + [sold[0]] + rest[2:]


def index(request):
    """
    Show the public home page: one artwork's story, from the studio to
    the wall, then the newest artworks on the Drift.
    """
    # Sold artworks come with their final price, to show as ghosts. The
    # order is given again: Django drops the model's default ordering
    # from queries that aggregate, such as with_sold_price()
    artworks = (
        Artwork.objects.public().with_sold_price()
        .select_related('artist').order_by('-created_at')
        # Each artwork's live auction, with its price, in one more query
        .prefetch_related(Prefetch(
            'auctions',
            queryset=Auction.objects.live().with_price_now(),
            to_attr='live_auctions',
        ))
    )
    artworks = list(artworks)
    wall = hang_collection(artworks[:HOME_ARTWORK_COUNT])
    context = {
        'story': choose_story(artworks),
        'artworks': wall,
        'live_count': sum(1 for a in artworks if a.live_auctions),
        'has_ghosts': any(a.sold_price for a in wall),
    }
    return render(request, 'home/index.html', context)


# A year, so the choice is still there on the next visit
THEME_COOKIE_AGE = 60 * 60 * 24 * 365


@require_POST
def set_theme(request):
    """
    Keep the visitor's choice of theme in a cookie and return them to the
    page they were on. It changes how every page looks, so it is a POST,
    never a link. An unknown theme changes nothing, and the way back must
    stay on this site, so a crafted link cannot send the visitor away.
    """
    back = request.POST.get('next', '/')
    if not url_has_allowed_host_and_scheme(
        back, allowed_hosts={request.get_host()},
        require_https=request.is_secure(),
    ):
        back = '/'
    response = redirect(back)
    choice = request.POST.get('theme')
    if choice in THEMES:
        response.set_cookie(
            THEME_COOKIE, choice, max_age=THEME_COOKIE_AGE, samesite='Lax',
            secure=request.is_secure(),
        )
    return response
