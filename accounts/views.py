"""Views for the accounts app: accounts, login and artist profiles."""

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth import views as auth_views
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.messages.views import SuccessMessageMixin
from django.shortcuts import redirect
from django.views.generic import CreateView, UpdateView

from .forms import ArtistProfileForm, LoginForm, RegisterForm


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
        form.save()
        messages.success(self.request, 'Your artist profile is updated.')
        return redirect('home:index')
