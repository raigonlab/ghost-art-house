"""Views for the artworks app."""

from django.contrib import messages
from django.shortcuts import redirect
from django.views.generic import CreateView, ListView

from accounts.mixins import ArtistRequiredMixin

from .forms import ArtworkForm


class SubmitArtworkView(ArtistRequiredMixin, CreateView):
    """An artist submits an artwork, which then waits for review."""

    form_class = ArtworkForm
    template_name = 'artworks/artwork_form.html'

    def form_valid(self, form):
        # The artist always comes from the session, never from the form
        form.instance.artist = self.request.user.artist_profile
        form.save()
        messages.success(
            self.request, 'Your artwork was submitted for review.'
        )
        # The artist lands on their list and sees the new artwork's status
        return redirect('artworks:mine')


class MyArtworksView(ArtistRequiredMixin, ListView):
    """The logged-in artist's own artworks, newest first, with status."""

    template_name = 'artworks/my_artworks.html'
    context_object_name = 'artworks'

    def get_queryset(self):
        # Only this artist's artworks: the filter comes from the session
        return self.request.user.artist_profile.artworks.all()
