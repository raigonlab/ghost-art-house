"""Template filters and tags for the auctions app: how auction times
read, and the rows of related works under an artwork."""

from django import template
from django.utils import dateformat, timezone

from ..models import Auction

register = template.Library()


@register.simple_tag
def more_by(artwork):
    """The artist's other works on sale, for the row under an artwork.
    A tag, so the artworks app never has to import auctions."""
    return Auction.objects.more_by(artwork)


@register.simple_tag
def similar_to(artwork):
    """Works on sale by other artists with the same style or mood."""
    return Auction.objects.similar_to(artwork)


def plural(count, word):
    """'1 day', '4 days': the number with its word, singular or plural."""
    return f'{count} {word}' if count == 1 else f'{count} {word}s'


@register.filter
def time_left(ends_at, now=None):
    """
    Time left as calm text, e.g. '4 days left · ends Mon 14 Dec, 20:01'.
    In the last day the date is dropped: '5 hours left · ends 17:30'.
    """
    now = now or timezone.now()
    remaining = ends_at - now
    if remaining.total_seconds() <= 0:
        return 'Ended'
    end = timezone.localtime(ends_at)
    if remaining.days >= 1:
        return (
            f'{plural(remaining.days, "day")} left · '
            f'ends {dateformat.format(end, "D j M, H:i")}'
        )
    hours = remaining.seconds // 3600
    if hours >= 1:
        left = plural(hours, 'hour')
    else:
        left = plural(max(remaining.seconds // 60, 1), 'minute')
    return f'{left} left · ends {dateformat.format(end, "H:i")}'


@register.filter
def time_left_short(ends_at, now=None):
    """
    Only the count, for captions: '4 days left', '5 hours left'. The
    artwork page keeps the full text with the end time.
    """
    return time_left(ends_at, now).split(' · ')[0]
