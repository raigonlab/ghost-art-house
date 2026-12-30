"""Views for the auctions app."""

from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.exceptions import ValidationError
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import dateformat, timezone
from django.views import View
from django.views.generic import CreateView, ListView

from accounts.mixins import ArtistRequiredMixin
from artworks.models import Artwork

from .forms import AuctionFilterForm, BidForm, StartAuctionForm
from .models import Auction, format_euros


# The two ways to hang the auctions (#60, V7): the Drift, first, to look
# at the works as on a wall; the Grid, to compare prices and times
VIEWS = ('drift', 'grid')
VIEW_COOKIE = 'view'
# A year, like the theme, so the choice is there on the next visit
VIEW_COOKIE_AGE = 60 * 60 * 24 * 365


class AuctionListView(ListView):
    """
    Every live auction, open to everyone, on the Drift or in a Grid as
    the visitor chooses, narrowed by the search and filters in the
    address.
    """

    template_name = 'auctions/auction_list.html'
    context_object_name = 'auctions'

    def get_queryset(self):
        self.form = AuctionFilterForm(self.request.GET)
        # Arriving from the menu's magnifier (#58): the panel opens with
        # the cursor in the search, since the visitor came to search
        self.searching = self.request.GET.get('search') == '1'
        if self.searching:
            self.form.fields['q'].widget.attrs['autofocus'] = True
        filters = self.form.filters()
        # Whether the list is narrowed, so the page can offer to clear it
        self.filtered = any(filters.values())
        words = filters.pop('q')
        shape = filters.pop('shape')
        return (
            Auction.objects.live().search(words).described_as(**filters)
            .shaped(shape).select_related('artwork__artist')
        )

    def chosen_view(self):
        """The view asked for in the address, else the one kept in the
        cookie, else the Drift. An unknown name is ignored."""
        for choice in (
            self.request.GET.get('view'),
            self.request.COOKIES.get(VIEW_COOKIE),
        ):
            if choice in VIEWS:
                return choice
        return VIEWS[0]

    def view_options(self, current):
        """A link for each view that keeps the search and filters, so
        switching never loses what the visitor narrowed."""
        options = []
        for name in VIEWS:
            query = self.request.GET.copy()
            # Arriving from the menu's magnifier is not kept
            query.pop('search', None)
            query['view'] = name
            options.append({
                'name': name,
                'href': '?' + query.urlencode(),
                'current': name == current,
            })
        return options

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['form'] = self.form
        context['filtered'] = self.filtered
        context['searching'] = self.searching
        context['view'] = self.chosen_view()
        context['view_options'] = self.view_options(context['view'])
        return context

    def get(self, request, *args, **kwargs):
        """Draw the list, and keep a view chosen in the address in a
        cookie. Only how this page looks changes, and the address can
        be shared, so a plain link is enough, unlike the theme."""
        response = super().get(request, *args, **kwargs)
        choice = request.GET.get('view')
        if choice in VIEWS:
            response.set_cookie(
                VIEW_COOKIE, choice, max_age=VIEW_COOKIE_AGE,
                samesite='Lax', secure=request.is_secure(),
            )
        return response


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
        messages.success(
            self.request, f'Your auction is live. It ends {ends}.'
        )
        return redirect('artworks:detail', pk=self.get_artwork().pk)


class PlaceBidView(LoginRequiredMixin, View):
    """
    A bid in two steps. The first post checks the amount and asks the
    buyer to confirm; only the second post, with confirm=yes, saves it.
    The rules themselves live in the Auction model.
    """

    http_method_names = ['post']

    def post(self, request, pk):
        auction = get_object_or_404(
            Auction.objects.select_related('artwork__artist'), pk=pk
        )
        artwork = auction.artwork
        form = BidForm(request.POST)
        if not form.is_valid():
            messages.error(request, 'Enter a valid amount in euros.')
            return redirect('artworks:detail', pk=artwork.pk)
        amount = form.cleaned_data['amount']
        try:
            if request.POST.get('confirm') != 'yes':
                # Step one: check without saving, then ask to confirm
                auction.check_bid(request.user, amount)
                return render(request, 'auctions/confirm_bid.html', {
                    'auction': auction, 'artwork': artwork, 'amount': amount,
                })
            # Step two: save under the database lock
            auction.place_bid(request.user, amount)
        except ValidationError as error:
            messages.error(request, error.messages[0])
            return redirect('artworks:detail', pk=artwork.pk)
        messages.success(
            request, f'Your bid of {format_euros(amount)} is the highest bid.'
        )
        return redirect('artworks:detail', pk=artwork.pk)
