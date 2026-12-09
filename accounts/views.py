"""Views for the accounts app: registering, logging in and out."""

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth import views as auth_views
from django.contrib.messages.views import SuccessMessageMixin
from django.shortcuts import redirect
from django.views.generic import CreateView

from .forms import LoginForm, RegisterForm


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
