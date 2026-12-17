"""Forms for the checkout app."""

from django import forms
from django.template.defaultfilters import floatformat, pluralize

from .models import Order


def option_label(name, total, days):
    """One framing option, with what it costs and when it is sent."""
    return (
        f'{name} · €{floatformat(total, "-2g")} total · dispatched within '
        f'{days} working day{pluralize(days)}'
    )


class ShippingForm(forms.ModelForm):
    """
    Where the artwork is sent, and framed or unframed when the artist
    offers a frame. Every line but the second is required.
    """

    framing = forms.ChoiceField(
        label='Framing', widget=forms.RadioSelect,
        help_text='Bids are for the unframed artwork.',
    )

    class Meta:
        model = Order
        fields = (
            'full_name', 'address_line1', 'address_line2',
            'city', 'postcode', 'country',
        )
        widgets = {
            'full_name': forms.TextInput(attrs={'autocomplete': 'name'}),
            'address_line1': forms.TextInput(
                attrs={'autocomplete': 'address-line1'}
            ),
            'address_line2': forms.TextInput(
                attrs={'autocomplete': 'address-line2'}
            ),
            'city': forms.TextInput(attrs={'autocomplete': 'address-level2'}),
            'postcode': forms.TextInput(
                attrs={'autocomplete': 'postal-code'}
            ),
            'country': forms.TextInput(
                attrs={'autocomplete': 'country-name'}
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            # Bootstrap's input class:
            # https://getbootstrap.com/docs/5.3/forms/form-control/
            field.widget.attrs['class'] = 'form-control'
            field.required = name != 'address_line2'
        self.set_up_framing()

    def set_up_framing(self):
        """
        Offer framed or unframed only when the artist offers a frame,
        each option showing its total and dispatch time, worked out from
        the artist's prices on the server.
        """
        order = self.instance
        if not order.offers_framing():
            del self.fields['framing']
            return
        artwork = order.auction.artwork
        base = order.amount + order.shipping_price
        self.fields['framing'].choices = [
            ('unframed', option_label(
                'Unframed', base, artwork.dispatch_days
            )),
            ('framed', option_label(
                f'Framed (+€{floatformat(artwork.framing_price, "-2g")})',
                base + artwork.framing_price,
                artwork.dispatch_days + artwork.framing_days,
            )),
        ]
        if order.has_shipping_address():
            self.initial['framing'] = (
                'framed' if order.framed else 'unframed'
            )

    def save(self, commit=True):
        # The server, not the form, sets the frame price and dispatch time
        self.instance.choose_framing(
            self.cleaned_data.get('framing') == 'framed'
        )
        return super().save(commit)
