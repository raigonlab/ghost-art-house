"""Admin panel settings for the artworks app: the curation desk."""

from django.contrib import admin, messages
from django.db.models import Case, IntegerField, Value, When
from django.utils.html import format_html

from .models import Artwork
from .templatetags.artwork_tags import picture

# The artist's own details: the curator reads them but never changes them
ARTIST_FIELDS = (
    'artist', 'title', 'image_preview', 'alt_text', 'medium', 'year',
    'size_label', 'signed', 'description', 'shipping_price', 'ships_from',
    'dispatch_days', 'framing_price', 'framing_days', 'created_at',
)


@admin.register(Artwork)
class ArtworkAdmin(admin.ModelAdmin):
    """
    The curator sees each artwork and decides only its status and, when
    rejecting, the reason shown to the artist.
    """

    list_display = ('thumbnail', 'title', 'artist', 'status', 'created_at')
    list_display_links = ('thumbnail', 'title')
    list_filter = ('status', 'style', 'colour', 'mood')
    search_fields = ('title', 'artist__display_name')
    readonly_fields = ARTIST_FIELDS
    fieldsets = (
        ('Decision', {
            'fields': (
                'status', 'rejection_reason', 'style', 'colour', 'mood',
            ),
            'description': 'A rejection needs a reason, which the artist '
                           'sees on their list. Correct the style, colour '
                           'or mood if they do not fit the artwork.',
        }),
        ('Artwork', {'fields': ARTIST_FIELDS}),
    )
    actions = ('approve_selected',)

    def get_ordering(self, request):
        # Artworks waiting for review come first, then the newest
        waiting_first = Case(
            When(status=Artwork.Status.PENDING, then=Value(0)),
            default=Value(1),
            output_field=IntegerField(),
        )
        return [waiting_first, '-created_at']

    def has_add_permission(self, request):
        # Artworks only come from artists' submissions
        return False

    @admin.display(description='Image')
    def thumbnail(self, artwork):
        return format_html(
            '<img src="{}" alt="{}" style="width:4rem;height:4rem;'
            'object-fit:contain;">',
            picture(artwork.image, 200), artwork.alt_text,
        )

    @admin.display(description='Image')
    def image_preview(self, artwork):
        return format_html(
            '<img src="{}" alt="{}" '
            'style="max-width:24rem;max-height:24rem;">',
            picture(artwork.image, 1200), artwork.alt_text,
        )

    @admin.display(description='Size')
    def size_label(self, artwork):
        return artwork.size_label

    @admin.action(description='Approve selected artworks')
    def approve_selected(self, request, queryset):
        # One by one, through the model's own rule, never a bulk update
        for artwork in queryset:
            artwork.approve()
            artwork.save()
        self.message_user(
            request, f'{queryset.count()} artwork(s) approved.',
            messages.SUCCESS,
        )
