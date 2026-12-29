"""Forms for the artworks app."""

from django import forms

from ghost_art_house.validators import IMAGE_FORMATS

from .models import Artwork


class ArtworkForm(forms.ModelForm):
    """
    The details an artist submits. The artist and the review status are
    not fields: the view and the curator set them, never the browser.
    """

    class Meta:
        model = Artwork
        fields = (
            'title', 'image', 'alt_text', 'room_image', 'medium', 'year',
            'height_cm', 'width_cm', 'depth_cm', 'signed', 'description',
            'style', 'colour', 'mood',
            'shipping_price', 'ships_from', 'dispatch_days',
            'framing_price', 'framing_days',
        )
        widgets = {
            # A plain file input: the page already shows the current image,
            # and the input sits inside the drop zone
            'image': forms.FileInput,
            'description': forms.Textarea(attrs={'rows': 5}),
            'alt_text': forms.Textarea(attrs={'rows': 2}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # 'form-control' is Bootstrap's input class:
        # https://getbootstrap.com/docs/5.3/forms/form-control/
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'
        # A checkbox uses Bootstrap's own class:
        # https://getbootstrap.com/docs/5.3/forms/checks-radios/
        self.fields['signed'].widget.attrs['class'] = 'form-check-input'
        # The image input covers the drop zone, invisible but still real
        self.fields['image'].widget.attrs['class'] = 'drop-zone-input'
        # Optional in the database for older artworks, required for every
        # new submission or edit, so filters always find the artwork.
        # A list uses Bootstrap's own class:
        # https://getbootstrap.com/docs/5.3/forms/select/
        for name in ('style', 'colour', 'mood'):
            self.fields[name].required = True
            self.fields[name].widget.attrs['class'] = 'form-select'
        # Lets the file picker show only the accepted formats
        for name in ('image', 'room_image'):
            self.fields[name].widget.attrs['accept'] = ', '.join(
                f'.{extension}' for extension in IMAGE_FORMATS
            )
        # Editing an artwork at auction cancels the auction: the artist
        # must confirm it, and the server checks that they did
        if self.instance.pk and self.instance.has_live_auction():
            self.fields['confirm_cancel_auction'] = forms.BooleanField(
                label='I understand that saving cancels the live auction.',
                error_messages={
                    'required': (
                        'Please confirm that saving cancels the live auction.'
                    ),
                },
            )
            self.fields['confirm_cancel_auction'].widget.attrs['class'] = (
                'form-check-input'
            )
