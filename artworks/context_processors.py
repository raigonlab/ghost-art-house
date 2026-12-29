"""Context processors for the artworks app."""

from .models import Artwork


def approved_artwork(request):
    """
    Give every page the artist's newest artwork that the curator has
    approved and that has no auction yet, so the artist is told, and can
    start its auction from wherever they are.
    """
    user = request.user
    if not user.is_authenticated or not hasattr(user, 'artist_profile'):
        return {}
    artwork = (
        Artwork.objects.awaiting_first_auction()
        .filter(artist=user.artist_profile)
        .order_by('-created_at').first()
    )
    return {'approved_artwork': artwork}
