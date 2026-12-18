"""Views for the home app."""

from django.db.models import Prefetch
from django.shortcuts import render

from artworks.models import Artwork
from auctions.models import Auction

# The home page shows the show as a wall to scroll: three times the
# Drift's pattern of eight. The full list stays on the auctions page
HOME_ARTWORK_COUNT = 24

# Places on the hero wall
WALL_PLACES = 8


def hang_wall(artworks, places=WALL_PLACES):
    """
    Choose the artworks for the hero wall, taking turns between artists:
    each artist's newest first, then each one's second, and so on, so no
    artist fills the wall. The artworks come newest first.
    """
    by_artist = {}
    for artwork in artworks:
        by_artist.setdefault(artwork.artist_id, []).append(artwork)
    wall = []
    turn = 0
    while len(wall) < places and any(
        turn < len(works) for works in by_artist.values()
    ):
        for works in by_artist.values():
            if turn < len(works) and len(wall) < places:
                wall.append(works[turn])
        turn += 1
    return wall


def index(request):
    """
    Show the public home page: the hero wall of artworks on sale, then the
    other newest artworks on the Drift.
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
    # Only artworks on sale go on the wall; it reuses the prices already
    # fetched, so the page makes no extra query
    wall = hang_wall([a for a in artworks if a.live_auctions])
    on_wall = {artwork.pk for artwork in wall}
    drift = [a for a in artworks if a.pk not in on_wall]
    context = {'wall': wall, 'artworks': drift[:HOME_ARTWORK_COUNT]}
    return render(request, 'home/index.html', context)
