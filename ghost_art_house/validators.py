"""Validators shared by more than one app.

Artwork images and artist portraits follow the same upload rules, so
the rules live here once instead of in either app.
"""

from django.core.exceptions import ValidationError
from django.core.validators import FileExtensionValidator

MAX_IMAGE_MB = 10
IMAGE_FORMATS = ['jpg', 'jpeg', 'png', 'webp']


def validate_image_size(image):
    """Refuse images over the size limit, to protect the storage quota."""
    if image.size > MAX_IMAGE_MB * 1024 * 1024:
        raise ValidationError(
            f'The image must be {MAX_IMAGE_MB} MB or smaller.'
        )


def validate_image_extension(image):
    """Accept only JPG, PNG or WebP files, checked when they are uploaded.

    Cloudinary stores each file under a name without its extension, so an
    image already saved is not checked again: an edit that keeps it would
    otherwise be refused for an extension it never lost.
    """
    if getattr(image, '_committed', False):
        return
    FileExtensionValidator(IMAGE_FORMATS)(image)
