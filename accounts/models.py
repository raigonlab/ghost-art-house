"""Models for the accounts app."""

from django.conf import settings
from django.core.validators import FileExtensionValidator
from django.db import models

from ghost_art_house.validators import (
    IMAGE_FORMATS,
    MAX_IMAGE_MB,
    validate_image_size,
)


class ArtistProfile(models.Model):
    """
    The selling side of an account. Any user can activate one; buyers
    never need it, so Django's own User model stays unchanged.
    """

    # PROTECT: an artist's account is deactivated, never deleted,
    # so their artworks and sales history always keep their author
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='artist_profile',
    )
    display_name = models.CharField(
        max_length=80, help_text='The name buyers see on your artworks.'
    )
    bio = models.TextField(
        blank=True, max_length=1500,
        help_text='Optional. A few lines about you and your work.',
    )
    # Same upload rules as artwork images; its description is written
    # by the page itself ("Portrait of ..."), so artists type nothing more
    portrait = models.ImageField(
        upload_to='ghost-art-house/artists/',
        blank=True,
        validators=[
            FileExtensionValidator(IMAGE_FORMATS),
            validate_image_size,
        ],
        help_text=f'Optional. JPG, PNG or WebP, up to {MAX_IMAGE_MB} MB.',
    )

    class Meta:
        ordering = ['display_name']

    def __str__(self):
        return self.display_name
