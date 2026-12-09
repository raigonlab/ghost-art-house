"""Views for the accounts app: logging in and out."""

from django.contrib import messages
from django.contrib.auth import views as auth_views
from django.contrib.messages.views import SuccessMessageMixin

from .forms import LoginForm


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
