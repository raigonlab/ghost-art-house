"""Views for the home app."""

from django.shortcuts import render

from artworks.models import Artwork

# The home page shows a small, calm selection: six to eight artworks
HOME_ARTWORK_COUNT = 8


def index(request):
    """Show the public home page: one sentence and the newest artworks."""
    artworks = Artwork.objects.public().select_related('artist')
    context = {'artworks': artworks[:HOME_ARTWORK_COUNT]}
    return render(request, 'home/index.html', context)
