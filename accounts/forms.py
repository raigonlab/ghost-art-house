"""Forms for the accounts app."""

from django.contrib.auth.forms import AuthenticationForm


class LoginForm(AuthenticationForm):
    """Django's login form, with Bootstrap styling and autocomplete hints."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # 'form-control' is Bootstrap's input class:
        # https://getbootstrap.com/docs/5.3/forms/form-control/
        self.fields['username'].widget.attrs.update(
            {'class': 'form-control', 'autocomplete': 'username'}
        )
        self.fields['password'].widget.attrs.update(
            {'class': 'form-control', 'autocomplete': 'current-password'}
        )
