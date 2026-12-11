"""Views for the auctions app."""

from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect
from django.utils import dateformat, timezone
from django.views.generic import CreateView, ListView

from accounts.mixins import ArtistRequiredMixin
from artworks.models import Artwork

from .forms import StartAuctionForm
from .models import Auction


class AuctionListView(ListView):
    """Every live auction, in a Grid, open to everyone."""

    template_name = 'auctions/auction_list.html'
    context_object_name = 'auctions'

    def get_queryset(self):
        return Auction.objects.live().select_related('artwork__artist')


class StartAuctionView(ArtistRequiredMixin, CreateView):
    """An artist starts an auction for one of their own approved artworks."""

    form_class = StartAuctionForm
    template_name = 'auctions/start_auction.html'

    def get_artwork(self):
        # Only the artist's own artworks: any other address gives a 404
        if not hasattr(self, 'artwork'):
            self.artwork = get_object_or_404(
                Artwork, pk=self.kwargs['pk'],
                artist__user=self.request.user,
            )
        return self.artwork

    def get(self, request, *args, **kwargs):
        return self.refuse_if_not_possible() or super().get(
            request, *args, **kwargs
        )

    def post(self, request, *args, **kwargs):
        return self.refuse_if_not_possible() or super().post(
            request, *args, **kwargs
        )

    def refuse_if_not_possible(self):
        """Send the artist back when the model says no auction can start."""
        if not self.get_artwork().can_be_auctioned():
            messages.error(
                self.request,
                'This artwork cannot be auctioned right now: it must be '
                'approved and not already in a live auction.',
            )
            return redirect('artworks:mine')
        return None

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        # The artwork comes from the address, never from the form
        kwargs['instance'] = Auction(artwork=self.get_artwork())
        return kwargs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['artwork'] = self.get_artwork()
        return context

    def form_valid(self, form):
        auction = form.save()
        ends = dateformat.format(
            timezone.localtime(auction.ends_at), 'D j M, H:i T'
        )
        messages.success(self.request, f'Your auction is live. It ends {ends}.')
        return redirect('artworks:detail', pk=self.get_artwork().pk)
