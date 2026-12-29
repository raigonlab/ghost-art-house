"""Forms for the auctions app."""

from datetime import timedelta
from decimal import Decimal

from django import forms
from django.utils import timezone

from artworks.models import Artwork

from .models import Auction

# Fixed durations: choosing from a list avoids mistyped or too-short end times
DURATION_DAYS = (3, 5, 7, 10, 14)


class StartAuctionForm(forms.ModelForm):
    """
    The artist sets the starting price and chooses a duration. The end time
    is worked out here, on the server, never sent by the browser.
    """

    duration_days = forms.TypedChoiceField(
        label='Duration',
        choices=[(days, f'{days} days') for days in DURATION_DAYS],
        coerce=int,
        initial=7,
        help_text='The auction ends this many days from now.',
    )

    class Meta:
        model = Auction
        fields = ('starting_price',)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Bootstrap's input and select classes:
        # https://getbootstrap.com/docs/5.3/forms/form-control/
        # https://getbootstrap.com/docs/5.3/forms/select/
        self.fields['starting_price'].widget.attrs['class'] = 'form-control'
        self.fields['duration_days'].widget.attrs['class'] = 'form-select'

    def clean(self):
        cleaned_data = super().clean()
        days = cleaned_data.get('duration_days')
        if days:
            self.instance.ends_at = timezone.now() + timedelta(days=days)
        return cleaned_data


class BidForm(forms.Form):
    """The amount of a bid. Whether it is high enough is the model's call."""

    amount = forms.DecimalField(
        max_digits=8, decimal_places=2, min_value=Decimal('1')
    )


def any_of(label, choices):
    """A list of choices that starts with 'Any …', for an optional filter."""
    return [('', f'Any {label}')] + list(choices)


class AuctionFilterForm(forms.Form):
    """
    The search and filters on the auctions page. Sent with GET, so a
    filtered list has its own address that can be shared or bookmarked.
    The fixed choices refuse any value outside the lists.
    """

    # SearchInput renders type="search", so the browser offers to clear it
    q = forms.CharField(
        label='Search', required=False, max_length=100,
        widget=forms.SearchInput,
    )
    style = forms.ChoiceField(
        required=False, choices=any_of('style', Artwork.Style.choices)
    )
    colour = forms.ChoiceField(
        required=False, choices=any_of('colour', Artwork.Colour.choices)
    )
    mood = forms.ChoiceField(
        required=False, choices=any_of('mood', Artwork.Mood.choices)
    )
    shape = forms.ChoiceField(
        required=False, choices=any_of('shape', Artwork.Shape.choices)
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['q'].widget.attrs.update({
            'class': 'form-control',
            'placeholder': 'Title, artist, medium…',
        })
        for name in ('style', 'colour', 'mood', 'shape'):
            self.fields[name].widget.attrs['class'] = 'form-select'

    def filters(self):
        """
        The valid values, with an empty value for anything missing or
        outside the lists, so a wrong address shows every auction
        instead of an error.
        """
        self.is_valid()
        values = getattr(self, 'cleaned_data', {})
        return {
            name: values.get(name) or ''
            for name in ('q', 'style', 'colour', 'mood', 'shape')
        }
