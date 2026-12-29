"""Views for the home app."""

from django.db.models import Count, Prefetch, Q
from django.shortcuts import redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from accounts.models import ArtistProfile
from artworks.models import Artwork
from auctions.models import Auction

from .context_processors import THEME_COOKIE, THEMES

# The home page shows the show as a wall to scroll: three times the
# Drift's pattern of eight. The full list stays on the auctions page
HOME_ARTWORK_COUNT = 24


def ending_first(artworks):
    """
    Choose the artwork named under the story: of those on sale, the one
    whose auction ends first, so the visitor meets the most urgent work.
    None if nothing is on sale.
    """
    live = [a for a in artworks if a.live_auctions]
    if not live:
        return None
    return min(live, key=lambda a: a.live_auctions[0].ends_at)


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
    Show the public home page: the story, from the studio to the wall,
    then the newest artworks on the dark wall.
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
        'ending_first': ending_first(artworks),
        'artworks': wall,
        'live_count': sum(1 for a in artworks if a.live_auctions),
        'has_ghosts': any(a.sold_price for a in wall),
    }
    return render(request, 'home/index.html', context)


# How many sold works and artists the For artists page shows
SOLD_SHOWN = 4
ARTISTS_SHOWN = 6


def for_artists(request):
    """
    Speak to artists: why sell here, how a sale works from their side,
    and proof from the real data, the works already sold and the artists
    already showing.
    """
    sold = (
        Artwork.objects.public().with_sold_price()
        .filter(sold_price__isnull=False)
        .select_related('artist').order_by('-created_at')[:SOLD_SHOWN]
    )
    # Only artists a visitor can see, with at least one public work; the
    # newest one stands for them, and says where they ship from
    public = Q(artworks__status=Artwork.Status.APPROVED)
    artists = (
        ArtistProfile.objects.filter(user__is_active=True)
        .annotate(public_works=Count('artworks', filter=public))
        .filter(public_works__gt=0).order_by('-public_works')
        .prefetch_related(Prefetch(
            'artworks',
            queryset=Artwork.objects.filter(
                status=Artwork.Status.APPROVED
            ).order_by('-created_at'),
            to_attr='shown_works',
        ))[:ARTISTS_SHOWN]
    )
    context = {'sold': sold, 'artists': artists}
    return render(request, 'home/for_artists.html', context)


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
