"""Views for the home app."""

from django.db.models import Prefetch
from django.shortcuts import render

from artworks.models import Artwork
from auctions.models import Auction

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
