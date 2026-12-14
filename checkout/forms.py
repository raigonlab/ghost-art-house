"""Forms for the checkout app."""

from django import forms

from .models import Order


class ShippingForm(forms.ModelForm):
    """Where the artwork is sent. Every line but the second is required."""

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
