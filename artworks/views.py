"""Views for the artworks app."""

from django.contrib import messages
from django.db import transaction
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.views.generic import (
    CreateView,
    DeleteView,
    DetailView,
    ListView,
    UpdateView,
)

from accounts.mixins import ArtistRequiredMixin

from .forms import ArtworkForm
from .models import Artwork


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


class OwnArtworkMixin(ArtistRequiredMixin):
    """
    Limits a view to the logged-in artist's own artworks, and only while
    they may still change. Another artist's artwork is simply not found,
    so the site never confirms that it exists.
    """

    def get_queryset(self):
        return self.request.user.artist_profile.artworks.all()

    def get(self, request, *args, **kwargs):
        return self.refuse_if_locked() or super().get(request, *args, **kwargs)

    def post(self, request, *args, **kwargs):
        return self.refuse_if_locked() or super().post(
            request, *args, **kwargs
        )

    def refuse_if_locked(self):
        """Redirect with a message when the model says it cannot change."""
        if not self.get_object().can_be_changed():
            messages.error(
                self.request,
                'This artwork has bids and can no longer be changed.',
            )
            return redirect('artworks:mine')
        return None


class EditArtworkView(OwnArtworkMixin, UpdateView):
    """The artist edits their artwork, which then goes back to review."""

    form_class = ArtworkForm
    template_name = 'artworks/artwork_form.html'

    def form_valid(self, form):
        # Read the stored image first, so it can be removed if replaced
        old_image = Artwork.objects.get(pk=self.object.pk).image
        artwork = form.save(commit=False)
        # Both changes are saved together, or neither is
        with transaction.atomic():
            cancelled = artwork.mark_for_review()
            artwork.save()
        if 'image' in form.changed_data:
            old_image.delete(save=False)
        message = (
            'Your changes were saved. The artwork will be reviewed again.'
        )
        if cancelled:
            message += ' The auction was cancelled.'
        messages.success(self.request, message)
        return redirect('artworks:mine')


class DeleteArtworkView(OwnArtworkMixin, DeleteView):
    """The artist confirms, then the artwork and its image are deleted."""

    template_name = 'artworks/artwork_confirm_delete.html'
    success_url = reverse_lazy('artworks:mine')

    def form_valid(self, form):
        image = self.object.image
        title = self.object.title
        # Auctions that never had a bid go with the artwork
        self.object.delete_with_empty_auctions()
        # Also removes the file from Cloudinary, so no orphan images remain
        image.delete(save=False)
        messages.success(self.request, f'“{title}” was deleted.')
        return redirect(self.success_url)


class ArtworkDetailView(DetailView):
    """The public page of an artwork.

    Visitors see approved artworks only; anything else is simply not
    found. The artist may also preview their own artwork while it waits
    for review or after it was rejected.
    """

    model = Artwork

    def get_queryset(self):
        artworks = Artwork.objects.public()
        if self.request.user.is_authenticated:
            # The artist may also preview their own artworks
            artworks |= Artwork.objects.filter(artist__user=self.request.user)
        # A sold artwork says so, with its final price
        return artworks.with_sold_price().select_related('artist')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Through the reverse relation, so this app never imports auctions
        context['auction'] = self.object.auctions.live().first()
        # For the card about the artist: their public works and sales
        artist = self.object.artist
        context['artist_works'] = (
            Artwork.objects.public().filter(artist=artist).count()
        )
        context['artist_sold'] = Artwork.objects.sold().filter(
            artist=artist
        ).count()
        return context
