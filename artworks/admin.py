"""Admin panel settings for the artworks app."""

from django.contrib import admin

from .models import Artwork


@admin.register(Artwork)
class ArtworkAdmin(admin.ModelAdmin):
    """Lists artworks with their artist and review status."""

    list_display = ('title', 'artist', 'status', 'created_at')
    list_filter = ('status',)
    search_fields = ('title', 'artist__display_name')
