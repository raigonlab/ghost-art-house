"""Admin panel settings for the accounts app."""

from django.contrib import admin, messages
from django.contrib.auth import get_user_model
from django.contrib.auth.admin import UserAdmin
from django.utils.translation import ngettext

from .models import ArtistProfile

User = get_user_model()


@admin.register(ArtistProfile)
class ArtistProfileAdmin(admin.ModelAdmin):
    """Lets the administrator find artists by name or username."""

    list_display = ('display_name', 'user')
    search_fields = ('display_name', 'user__username')


# Replace Django's default user admin with one that deactivates accounts
# instead of deleting them, so bids, artworks and orders are kept
admin.site.unregister(User)


@admin.register(User)
class AccountAdmin(UserAdmin):
    """Django's user admin, with deactivation in place of deletion."""

    list_display = ('username', 'email', 'is_active', 'is_staff')
    list_filter = ('is_active', 'is_staff')
    actions = ['deactivate_selected']

    def has_delete_permission(self, request, obj=None):
        """Accounts are never deleted, only deactivated."""
        return False

    @admin.action(description='Deactivate selected accounts')
    def deactivate_selected(self, request, queryset):
        """Blocks the selected accounts from logging in.

        The administrator's own account is skipped, so they cannot
        lock themselves out of the admin panel.
        """
        if queryset.filter(pk=request.user.pk).exists():
            self.message_user(
                request,
                'You cannot deactivate your own account.',
                messages.WARNING,
            )
        count = queryset.exclude(pk=request.user.pk).update(is_active=False)
        if count:
            self.message_user(
                request,
                ngettext(
                    '%d account was deactivated.',
                    '%d accounts were deactivated.',
                    count,
                ) % count,
                messages.SUCCESS,
            )
