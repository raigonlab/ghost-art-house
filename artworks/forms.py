"""Forms for the artworks app."""

from django import forms

from .models import IMAGE_FORMATS, Artwork


class ArtworkForm(forms.ModelForm):
    """
    The details an artist submits. The artist and the review status are
    not fields: the view and the curator set them, never the browser.
    """

    class Meta:
        model = Artwork
        fields = (
            'title', 'image', 'alt_text', 'medium', 'dimensions', 'year',
            'description', 'dispatch_days', 'framing_price', 'framing_days',
        )
        widgets = {
            'description': forms.Textarea(attrs={'rows': 5}),
            'alt_text': forms.Textarea(attrs={'rows': 2}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # 'form-control' is Bootstrap's input class:
        # https://getbootstrap.com/docs/5.3/forms/form-control/
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'
        # Lets the file picker show only the accepted formats
        self.fields['image'].widget.attrs['accept'] = ', '.join(
            f'.{extension}' for extension in IMAGE_FORMATS
        )
