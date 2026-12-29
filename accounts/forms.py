"""Forms for the accounts app."""

from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.core.exceptions import ValidationError

from ghost_art_house.validators import IMAGE_FORMATS

from .models import ArtistProfile

User = get_user_model()


def add_bootstrap_classes(form, autocomplete):
    """Give every field Bootstrap's input class and an autocomplete hint."""
    # 'form-control' is Bootstrap's input class:
    # https://getbootstrap.com/docs/5.3/forms/form-control/
    for name, field in form.fields.items():
        field.widget.attrs['class'] = 'form-control'
        # HTML allows no autocomplete hint on a file input
        if not isinstance(field.widget, forms.FileInput):
            field.widget.attrs['autocomplete'] = autocomplete[name]


class LoginForm(AuthenticationForm):
    """Django's login form, with Bootstrap styling and autocomplete hints."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        add_bootstrap_classes(self, {
            'username': 'username',
            'password': 'current-password',
        })


class RegisterForm(UserCreationForm):
    """Django's sign-up form, with a required, unique email address."""

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ('username', 'email')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['email'].required = True
        # One short line per field instead of Django's long rules: the
        # rules still apply, and a broken one is named under its field
        self.fields['username'].help_text = (
            'Letters, digits and @ . + - _ only.'
        )
        self.fields['password1'].help_text = (
            'At least 8 characters, not only numbers, not a common word.'
        )
        self.fields['password2'].label = 'Confirm password'
        self.fields['password2'].help_text = ''
        add_bootstrap_classes(self, {
            'username': 'username',
            'email': 'email',
            'password1': 'new-password',
            'password2': 'new-password',
        })

    def clean_email(self):
        """Store emails in lowercase and refuse one already in use."""
        email = self.cleaned_data['email'].lower()
        if User.objects.filter(email__iexact=email).exists():
            # Neutral wording: it does not confirm who owns the address
            raise ValidationError('Use a different email address.')
        return email


class ArtistProfileForm(forms.ModelForm):
    """The details an artist shows to buyers."""

    class Meta:
        model = ArtistProfile
        fields = ('display_name', 'bio', 'portrait')
        # A plain picker: the page shows the current portrait itself,
        # instead of Django's raw "Currently: path" and Clear box
        widgets = {'portrait': forms.FileInput}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        add_bootstrap_classes(self, {
            'display_name': 'name',
            'bio': 'off',
        })
        # A few lines, not a page: a short box says so
        self.fields['bio'].widget.attrs['rows'] = 4
        # Lets the file picker show only the accepted formats
        self.fields['portrait'].widget.attrs['accept'] = ', '.join(
            f'.{extension}' for extension in IMAGE_FORMATS
        )
