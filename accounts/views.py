"""Views for the accounts app: accounts, login and artist profiles."""

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth import views as auth_views
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.messages.views import SuccessMessageMixin
from django.db.models import Prefetch
from django.shortcuts import redirect
from django.views.generic import (
    CreateView, DetailView, TemplateView, UpdateView,
)

from auctions.models import Auction

from .forms import ArtistProfileForm, LoginForm, RegisterForm
from .models import ArtistProfile


class RegisterView(CreateView):
    """Sign-up for visitors only; the new user is logged in straight away."""

    form_class = RegisterForm
    template_name = 'accounts/register.html'

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            return redirect('home:index')
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        user = form.save()
        login(self.request, user)
        messages.success(self.request, 'Welcome, your account is ready.')
        return redirect('home:index')


class LoginView(SuccessMessageMixin, auth_views.LoginView):
    """Django's login, for visitors only, with a confirmation message."""

    template_name = 'accounts/login.html'
    authentication_form = LoginForm
    redirect_authenticated_user = True
    success_message = 'You are logged in.'


class LogoutView(auth_views.LogoutView):
    """Django's logout, which accepts POST only, with a confirmation."""

    def post(self, request, *args, **kwargs):
        response = super().post(request, *args, **kwargs)
        messages.success(request, 'You are logged out.')
        return response


class AccountView(LoginRequiredMixin, TemplateView):
    """The user's own page: their details, bids, sales and personal links.

    Everything is read from the logged-in user, so nobody can open
    another person's account page.
    """

    template_name = 'accounts/account.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        bids = (
            Auction.objects.bid_on_by(user)
            .select_related('artwork').order_by('-ends_at')
        )
        # Each auction paired with where this user stands in it
        context['bids'] = [
            (auction, auction.bid_status_for(user)) for auction in bids
        ]
        if hasattr(user, 'artist_profile'):
            context['sales'] = (
                Auction.objects.filter(artwork__artist__user=user)
                .select_related('artwork').order_by('-ends_at')
            )
        return context


class BecomeArtistView(LoginRequiredMixin, CreateView):
    """Activates an artist profile for the logged-in user."""

    form_class = ArtistProfileForm
    template_name = 'accounts/artist_form.html'

    def dispatch(self, request, *args, **kwargs):
        # One profile per user: an artist goes to edit theirs instead
        if hasattr(request.user, 'artist_profile'):
            return redirect('accounts:edit_artist_profile')
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        # The owner always comes from the session, never from the form
        form.instance.user = self.request.user
        form.save()
        messages.success(self.request, 'Your artist profile is active.')
        return redirect('home:index')


class EditArtistProfileView(LoginRequiredMixin, UpdateView):
    """Edits the logged-in user's own artist profile, and no other."""

    form_class = ArtistProfileForm
    template_name = 'accounts/artist_form.html'

    def dispatch(self, request, *args, **kwargs):
        if (request.user.is_authenticated
                and not hasattr(request.user, 'artist_profile')):
            return redirect('accounts:become_artist')
        return super().dispatch(request, *args, **kwargs)

    def get_object(self, queryset=None):
        # No id in the URL: the profile is always the user's own
        return self.request.user.artist_profile

    def form_valid(self, form):
        # Read the stored portrait first, so it can be removed if replaced
        old_portrait = ArtistProfile.objects.get(pk=self.object.pk).portrait
        form.save()
        if 'portrait' in form.changed_data and old_portrait:
            # Also removes the file from Cloudinary, so no orphans remain
            old_portrait.delete(save=False)
        messages.success(self.request, 'Your artist profile is updated.')
        return redirect('home:index')


class ArtistDetailView(DetailView):
    """The public page of an artist: who they are and what is on show.

    A deactivated account is simply not found, and only approved
    artworks are listed, even when the artist views their own page.
    """

    model = ArtistProfile
    template_name = 'accounts/artist_detail.html'
    context_object_name = 'artist'

    def get_queryset(self):
        return ArtistProfile.objects.filter(user__is_active=True)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Each work with its live auction and price, or its final price
        # once sold, so its caption says where its sale stands
        context['artworks'] = (
            self.object.artworks.public().with_sold_price()
            .prefetch_related(Prefetch(
                'auctions',
                queryset=Auction.objects.live().with_price_now(),
                to_attr='live_auctions',
            ))
        )
        return context
