"""Views for the home app."""

from django.db.models import Prefetch
from django.shortcuts import render

from artworks.models import Artwork
from auctions.models import Auction

# The home page shows the show as a wall to scroll: three times the
# Drift's pattern of eight. The full list stays on the auctions page
HOME_ARTWORK_COUNT = 24


def index(request):
    """Show the public home page: the newest artworks, on the Drift wall."""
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
    context = {'artworks': artworks[:HOME_ARTWORK_COUNT]}
    return render(request, 'home/index.html', context)
