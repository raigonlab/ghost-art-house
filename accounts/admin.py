"""Admin panel settings for the accounts app."""

from django.contrib import admin

from .models import ArtistProfile


@admin.register(ArtistProfile)
class ArtistProfileAdmin(admin.ModelAdmin):
    """Lets the administrator find artists by name or username."""

    list_display = ('display_name', 'user')
    search_fields = ('display_name', 'user__username')
