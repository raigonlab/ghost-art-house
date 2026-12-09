"""Access rules shared by views in several apps."""

from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import redirect


class ArtistRequiredMixin(LoginRequiredMixin):
    """Lets in only logged-in users who have an artist profile."""

    def dispatch(self, request, *args, **kwargs):
        if (request.user.is_authenticated
                and not hasattr(request.user, 'artist_profile')):
            messages.info(
                request, 'Activate your artist profile to sell your work.'
            )
            return redirect('accounts:become_artist')
        return super().dispatch(request, *args, **kwargs)
