"""Views for the home app."""

from django.shortcuts import render


def index(request):
    """Show the public home page."""
    return render(request, 'home/index.html')
