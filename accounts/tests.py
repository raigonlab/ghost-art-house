"""Tests for the accounts app: accounts, login and artist profiles."""

from datetime import timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.db.models import ProtectedError
from django.core.files.storage import default_storage
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from artworks.models import Artwork
from artworks.tests import IN_MEMORY_STORAGE, make_artwork, make_image
from auctions.models import Auction

from .models import ArtistProfile

User = get_user_model()

# Test-only credentials, created in the test database and destroyed after
USERNAME = 'collector'
PASSWORD = 'test-pass-4821'


class LoginTests(TestCase):
    """Visitors log in with their username and password."""

    def setUp(self):
        self.user = User.objects.create_user(
            username=USERNAME, password=PASSWORD
        )
        self.url = reverse('accounts:login')

    def test_login_page_loads_for_visitors(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'accounts/login.html')

    def test_logged_in_user_is_sent_away_from_login_page(self):
        self.client.login(username=USERNAME, password=PASSWORD)
        response = self.client.get(self.url)
        self.assertRedirects(response, reverse('home:index'))

    def test_valid_login_signs_in_and_confirms(self):
        response = self.client.post(
            self.url,
            {'username': USERNAME, 'password': PASSWORD},
            follow=True,
        )
        self.assertRedirects(response, reverse('home:index'))
        self.assertTrue(response.context['user'].is_authenticated)
        self.assertContains(response, 'You are logged in.')

    def test_wrong_password_shows_error_without_signing_in(self):
        response = self.client.post(
            self.url, {'username': USERNAME, 'password': 'wrong-password'}
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.context['user'].is_authenticated)
        # The same message for a wrong username or a wrong password,
        # so the page never reveals which accounts exist
        self.assertContains(
            response, 'Please enter a correct username and password.'
        )


class LogoutTests(TestCase):
    """Logged-in users log out with a button, never with a plain link."""

    def setUp(self):
        User.objects.create_user(username=USERNAME, password=PASSWORD)
        self.client.login(username=USERNAME, password=PASSWORD)
        self.url = reverse('accounts:logout')

    def test_logout_signs_out_and_confirms(self):
        response = self.client.post(self.url, follow=True)
        self.assertRedirects(response, reverse('home:index'))
        self.assertFalse(response.context['user'].is_authenticated)
        self.assertContains(response, 'You are logged out.')

    def test_logout_refuses_get_requests(self):
        # A link or image elsewhere must not be able to log anyone out
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 405)


class AccountMenuTests(TestCase):
    """The menu offers the right account action to each user."""

    def test_visitor_sees_log_in_link(self):
        response = self.client.get(reverse('home:index'))
        self.assertContains(
            response,
            f'<a class="nav-link" href="{reverse("accounts:login")}">'
            'Log in</a>',
            html=True,
        )

    def test_logged_in_user_sees_log_out_button_in_a_form(self):
        User.objects.create_user(username=USERNAME, password=PASSWORD)
        self.client.login(username=USERNAME, password=PASSWORD)
        response = self.client.get(reverse('home:index'))
        self.assertContains(
            response,
            f'<form method="post" action="{reverse("accounts:logout")}"',
        )
        self.assertNotContains(response, '>Log in</a>')


class RegisterTests(TestCase):
    """Visitors create an account with a username, email and password."""

    def setUp(self):
        self.url = reverse('accounts:register')
        self.valid_data = {
            'username': 'newcollector',
            'email': 'newcollector@example.com',
            'password1': 'gallery-night-2931',
            'password2': 'gallery-night-2931',
        }

    def test_form_keeps_each_hint_to_one_short_line(self):
        # The rules still apply on the server; the page only shows less
        response = self.client.get(self.url)
        self.assertContains(
            response,
            'At least 8 characters, not only numbers, not a common word.',
        )
        self.assertContains(response, 'Letters, digits and @ . + - _ only.')
        self.assertContains(response, 'Confirm password')
        self.assertNotContains(response, 'too similar to your other')
        self.assertNotContains(response, 'Enter the same password as before')

    def test_the_door_hangs_in_the_soft_room(self):
        for name in ('accounts:register', 'accounts:login'):
            response = self.client.get(reverse(name))
            self.assertContains(response, 'class="page-wall page-soft"')
            self.assertContains(response, 'images/story-hand.jpg')

    def test_register_page_loads_for_visitors(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'accounts/register.html')

    def test_logged_in_user_is_sent_away_from_register_page(self):
        User.objects.create_user(username=USERNAME, password=PASSWORD)
        self.client.login(username=USERNAME, password=PASSWORD)
        response = self.client.get(self.url)
        self.assertRedirects(response, reverse('home:index'))

    def test_valid_details_create_account_and_log_in(self):
        response = self.client.post(self.url, self.valid_data, follow=True)
        self.assertRedirects(response, reverse('home:index'))
        self.assertTrue(User.objects.filter(username='newcollector').exists())
        self.assertTrue(response.context['user'].is_authenticated)
        self.assertContains(response, 'Welcome, your account is ready.')

    def test_email_is_required(self):
        data = {**self.valid_data, 'email': ''}
        response = self.client.post(self.url, data)
        self.assertFormError(
            response.context['form'], 'email', 'This field is required.'
        )
        self.assertFalse(User.objects.filter(username='newcollector').exists())

    def test_email_must_be_unique_ignoring_case(self):
        User.objects.create_user(
            username='existing', email='newcollector@example.com',
            password=PASSWORD,
        )
        data = {**self.valid_data, 'email': 'NewCollector@Example.com'}
        response = self.client.post(self.url, data)
        self.assertFormError(
            response.context['form'], 'email',
            'Use a different email address.',
        )
        self.assertFalse(User.objects.filter(username='newcollector').exists())

    def test_mismatched_passwords_show_error_next_to_field(self):
        data = {**self.valid_data, 'password2': 'another-pass-7730'}
        response = self.client.post(self.url, data)
        self.assertTrue(response.context['form'].errors['password2'])
        self.assertFalse(User.objects.filter(username='newcollector').exists())

    def test_menu_offers_one_door_marked_on_register(self):
        # One Log in in the menu (#65); the register page is the same
        # door, so the menu marks Log in as the current page there too
        response = self.client.get(self.url)
        self.assertNotContains(response, '>Register</a>')
        self.assertContains(
            response,
            f'<a class="nav-link" href="{reverse("accounts:login")}" '
            'aria-current="page">Log in</a>',
            html=True,
        )


class ArtistProfileModelTests(TestCase):
    """An artist profile extends one user account."""

    def setUp(self):
        self.user = User.objects.create_user(
            username=USERNAME, password=PASSWORD
        )
        self.profile = ArtistProfile.objects.create(
            user=self.user, display_name='Rai Viana', bio='Painter.'
        )

    def test_profile_is_shown_by_its_display_name(self):
        self.assertEqual(str(self.profile), 'Rai Viana')

    def test_user_reaches_their_profile(self):
        self.assertEqual(self.user.artist_profile, self.profile)

    def test_user_with_profile_cannot_be_deleted(self):
        # Accounts are deactivated, never deleted, so sales history survives
        with self.assertRaises(ProtectedError):
            self.user.delete()


class BecomeArtistTests(TestCase):
    """Any logged-in user can activate an artist profile."""

    def setUp(self):
        self.user = User.objects.create_user(
            username=USERNAME, password=PASSWORD
        )
        self.url = reverse('accounts:become_artist')

    def test_visitor_is_sent_to_login(self):
        response = self.client.get(self.url)
        self.assertRedirects(
            response, f'{reverse("accounts:login")}?next={self.url}'
        )

    def test_logged_in_user_sees_the_form(self):
        self.client.login(username=USERNAME, password=PASSWORD)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'accounts/artist_form.html')

    def test_valid_details_activate_profile_for_this_user(self):
        self.client.login(username=USERNAME, password=PASSWORD)
        response = self.client.post(
            self.url, {'display_name': 'Rai Viana', 'bio': 'Painter.'},
            follow=True,
        )
        self.assertRedirects(response, reverse('home:index'))
        self.assertEqual(self.user.artist_profile.display_name, 'Rai Viana')
        self.assertContains(response, 'Your artist profile is active.')

    def test_display_name_is_required(self):
        self.client.login(username=USERNAME, password=PASSWORD)
        response = self.client.post(self.url, {'display_name': ''})
        self.assertFormError(
            response.context['form'], 'display_name',
            'This field is required.',
        )
        self.assertFalse(ArtistProfile.objects.exists())

    def test_form_is_a_door_card_with_the_studio_photo(self):
        self.client.login(username=USERNAME, password=PASSWORD)
        response = self.client.get(self.url)
        self.assertTemplateUsed(response, 'accounts/door.html')
        self.assertContains(response, 'story-studio.jpg')
        self.assertContains(response, 'class="door door-entry"')

    def test_bio_box_is_short(self):
        self.client.login(username=USERNAME, password=PASSWORD)
        response = self.client.get(self.url)
        self.assertContains(response, 'rows="4"')

    def test_existing_artist_is_sent_to_edit_page(self):
        ArtistProfile.objects.create(user=self.user, display_name='Rai')
        self.client.login(username=USERNAME, password=PASSWORD)
        response = self.client.get(self.url)
        self.assertRedirects(response, reverse('accounts:edit_artist_profile'))


class EditArtistProfileTests(TestCase):
    """An artist can edit their own profile, and only their own."""

    def setUp(self):
        self.user = User.objects.create_user(
            username=USERNAME, password=PASSWORD
        )
        self.profile = ArtistProfile.objects.create(
            user=self.user, display_name='Rai Viana', bio='Painter.'
        )
        self.url = reverse('accounts:edit_artist_profile')

    def test_visitor_is_sent_to_login(self):
        response = self.client.get(self.url)
        self.assertRedirects(
            response, f'{reverse("accounts:login")}?next={self.url}'
        )

    def test_user_without_profile_is_sent_to_activate_one(self):
        User.objects.create_user(username='buyer', password=PASSWORD)
        self.client.login(username='buyer', password=PASSWORD)
        response = self.client.get(self.url)
        self.assertRedirects(response, reverse('accounts:become_artist'))

    def test_artist_sees_form_with_current_details(self):
        self.client.login(username=USERNAME, password=PASSWORD)
        response = self.client.get(self.url)
        self.assertTemplateUsed(response, 'accounts/artist_form.html')
        self.assertContains(response, 'value="Rai Viana"')

    def test_portrait_field_is_a_plain_file_picker(self):
        # No raw "Currently: path / Clear": the page shows the portrait
        from django import forms
        from accounts.forms import ArtistProfileForm
        widget = ArtistProfileForm().fields['portrait'].widget
        self.assertIs(type(widget), forms.FileInput)

    def test_artist_updates_own_profile(self):
        self.client.login(username=USERNAME, password=PASSWORD)
        response = self.client.post(
            self.url,
            {'display_name': 'Rai V.', 'bio': 'Painter and UX designer.'},
            follow=True,
        )
        self.profile.refresh_from_db()
        self.assertEqual(self.profile.display_name, 'Rai V.')
        self.assertContains(response, 'Your artist profile is updated.')

    def test_edit_never_changes_another_artists_profile(self):
        other = User.objects.create_user(username='other', password=PASSWORD)
        other_profile = ArtistProfile.objects.create(
            user=other, display_name='Other Artist'
        )
        self.client.login(username=USERNAME, password=PASSWORD)
        self.client.post(self.url, {'display_name': 'Changed', 'bio': ''})
        other_profile.refresh_from_db()
        self.assertEqual(other_profile.display_name, 'Other Artist')


class MainMenuTests(TestCase):
    """The menu shows only the main areas: Sell and Account (#42)."""

    def setUp(self):
        self.user = User.objects.create_user(
            username=USERNAME, password=PASSWORD
        )

    def test_visitor_sees_sell_and_log_in(self):
        response = self.client.get(reverse('home:index'))
        self.assertContains(
            response,
            f'<a class="nav-link" href="{reverse("home:for_artists")}">'
            'Sell</a>',
            html=True,
        )
        self.assertContains(response, '>Log in</a>')
        self.assertNotContains(response, '>Register</a>')
        self.assertNotContains(response, '>Account</a>')

    def test_logged_in_user_sees_account_link(self):
        self.client.login(username=USERNAME, password=PASSWORD)
        response = self.client.get(reverse('home:index'))
        self.assertContains(
            response,
            f'<a class="nav-link" href="{reverse("accounts:account")}">'
            'Account</a>',
            html=True,
        )
        self.assertNotContains(response, '>Register</a>')

    def test_personal_links_live_on_the_account_page_not_the_menu(self):
        ArtistProfile.objects.create(user=self.user, display_name='Rai')
        self.client.login(username=USERNAME, password=PASSWORD)
        response = self.client.get(reverse('home:index'))
        self.assertNotContains(response, '>My artworks</a>')
        self.assertNotContains(response, '>Artist profile</a>')

    def test_account_link_is_marked_on_the_account_page(self):
        self.client.login(username=USERNAME, password=PASSWORD)
        response = self.client.get(reverse('accounts:account'))
        self.assertContains(
            response,
            f'<a class="nav-link" href="{reverse("accounts:account")}" '
            'aria-current="page">Account</a>',
            html=True,
        )

    def test_sell_sends_a_visitor_to_log_in(self):
        url = reverse('artworks:submit')
        response = self.client.get(url)
        self.assertRedirects(
            response, f'{reverse("accounts:login")}?next={url}'
        )

    def test_sell_sends_a_buyer_to_become_an_artist(self):
        self.client.login(username=USERNAME, password=PASSWORD)
        response = self.client.get(reverse('artworks:submit'))
        self.assertRedirects(response, reverse('accounts:become_artist'))


class AccountPageTests(TestCase):
    """The account page gathers each user's personal links (#42)."""

    def setUp(self):
        self.user = User.objects.create_user(
            username=USERNAME, password=PASSWORD, email='collector@example.com'
        )
        self.url = reverse('accounts:account')

    def test_visitor_is_sent_to_log_in(self):
        response = self.client.get(self.url)
        self.assertRedirects(
            response, f'{reverse("accounts:login")}?next={self.url}'
        )

    def test_page_shows_the_users_details(self):
        self.client.login(username=USERNAME, password=PASSWORD)
        response = self.client.get(self.url)
        self.assertContains(response, '<h1>My account</h1>', html=True)
        self.assertContains(response, USERNAME)
        self.assertContains(response, 'collector@example.com')

    def test_buyer_is_invited_to_become_an_artist(self):
        self.client.login(username=USERNAME, password=PASSWORD)
        response = self.client.get(self.url)
        self.assertContains(
            response, f'href="{reverse("accounts:become_artist")}"'
        )
        self.assertNotContains(response, reverse('artworks:mine'))

    def test_artist_sees_their_artist_links(self):
        profile = ArtistProfile.objects.create(
            user=self.user, display_name='Rai'
        )
        self.client.login(username=USERNAME, password=PASSWORD)
        response = self.client.get(self.url)
        self.assertContains(response, f'href="{reverse("artworks:mine")}"')
        self.assertContains(
            response, f'href="{reverse("accounts:edit_artist_profile")}"'
        )
        self.assertContains(
            response, f'href="{reverse("accounts:artist", args=[profile.pk])}"'
        )
        self.assertNotContains(response, 'Become an artist')


class DeactivateAccountTests(TestCase):
    """The administrator deactivates abusive accounts instead of deleting
    them, so the person cannot log in but their history is kept."""

    def setUp(self):
        self.admin_user = User.objects.create_superuser(
            username='curator', password=PASSWORD
        )
        self.user = User.objects.create_user(
            username=USERNAME, password=PASSWORD
        )
        self.profile = ArtistProfile.objects.create(
            user=self.user, display_name='Abusive artist'
        )
        self.changelist = reverse('admin:auth_user_changelist')

    def deactivate(self, *users):
        """Runs the admin action on the given users, as the curator."""
        self.client.login(username='curator', password=PASSWORD)
        return self.client.post(
            self.changelist,
            {
                'action': 'deactivate_selected',
                '_selected_action': [user.pk for user in users],
            },
            follow=True,
        )

    def test_deactivated_user_cannot_log_in(self):
        self.user.is_active = False
        self.user.save()
        response = self.client.post(
            reverse('accounts:login'),
            {'username': USERNAME, 'password': PASSWORD},
        )
        self.assertFalse(response.context['user'].is_authenticated)
        # Neutral message: the page does not reveal the account is blocked
        self.assertContains(
            response, 'Please enter a correct username and password.'
        )

    def test_open_session_ends_after_deactivation(self):
        self.client.login(username=USERNAME, password=PASSWORD)
        self.user.is_active = False
        self.user.save()
        response = self.client.get(reverse('home:index'))
        self.assertFalse(response.context['user'].is_authenticated)

    def test_admin_action_deactivates_and_keeps_history(self):
        response = self.deactivate(self.user)
        self.user.refresh_from_db()
        self.assertFalse(self.user.is_active)
        # The account and its artist profile are still there
        self.assertTrue(
            ArtistProfile.objects.filter(pk=self.profile.pk).exists()
        )
        self.assertContains(response, '1 account was deactivated.')

    def test_admin_cannot_deactivate_own_account(self):
        response = self.deactivate(self.admin_user, self.user)
        self.admin_user.refresh_from_db()
        self.assertTrue(self.admin_user.is_active)
        self.assertContains(
            response, 'You cannot deactivate your own account.'
        )

    def test_accounts_cannot_be_deleted_in_admin(self):
        self.client.login(username='curator', password=PASSWORD)
        response = self.client.get(
            reverse('admin:auth_user_delete', args=[self.user.pk])
        )
        self.assertEqual(response.status_code, 403)
        self.assertTrue(User.objects.filter(pk=self.user.pk).exists())

    def test_user_list_shows_active_status(self):
        self.client.login(username='curator', password=PASSWORD)
        response = self.client.get(self.changelist)
        self.assertContains(response, 'column-is_active')


@override_settings(STORAGES=IN_MEMORY_STORAGE)
class ArtistPageTests(TestCase):
    """Visitors learn who made a work: the artist's public page shows
    their details and their approved artworks only."""

    def setUp(self):
        self.user = User.objects.create_user(
            username='artist', password=PASSWORD
        )
        self.profile = ArtistProfile.objects.create(
            user=self.user, display_name='Rai Viana', bio='Painter of tides.'
        )
        self.url = reverse('accounts:artist', args=[self.profile.pk])

    def add_artwork(self, title, status):
        artwork = make_artwork(self.user, title=title)
        artwork.status = status
        artwork.save()
        return artwork

    def test_artist_page_is_public(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'accounts/artist_detail.html')
        self.assertContains(response, '<h1>Rai Viana</h1>', html=True)
        self.assertContains(response, 'Painter of tides.')

    def test_only_approved_artworks_are_listed(self):
        approved = self.add_artwork('Low Tide', Artwork.Status.APPROVED)
        self.add_artwork('Unseen', Artwork.Status.PENDING)
        self.add_artwork('Refused', Artwork.Status.REJECTED)
        response = self.client.get(self.url)
        self.assertContains(
            response,
            f'href="{reverse("artworks:detail", args=[approved.pk])}"',
        )
        self.assertNotContains(response, 'Unseen')
        self.assertNotContains(response, 'Refused')

    def test_artist_sees_the_same_public_list(self):
        self.add_artwork('Unseen', Artwork.Status.PENDING)
        self.client.login(username='artist', password=PASSWORD)
        self.assertNotContains(self.client.get(self.url), 'Unseen')

    def test_artist_without_approved_artworks_says_so(self):
        response = self.client.get(self.url)
        self.assertContains(response, 'No artworks on show yet.')

    def test_missing_artist_returns_404(self):
        url = reverse('accounts:artist', args=[self.profile.pk + 1])
        self.assertEqual(self.client.get(url).status_code, 404)

    def test_deactivated_artist_is_not_found(self):
        self.user.is_active = False
        self.user.save()
        self.assertEqual(self.client.get(self.url).status_code, 404)

    def test_page_hangs_in_the_soft_room(self):
        # The same room and parts as the auctions list
        response = self.client.get(self.url)
        self.assertContains(response, 'class="page-wall page-soft"')
        self.assertContains(response, 'class="wall-leaves"')

    def test_works_hang_in_the_shared_grid(self):
        self.add_artwork('Low Tide', Artwork.Status.APPROVED)
        response = self.client.get(self.url)
        self.assertContains(response, 'class="auction-grid"')
        self.assertContains(response, 'class="auction-picture"')
        self.assertContains(
            response, '<p class="section-count">1 work on show</p>',
            html=True,
        )

    def test_each_work_says_where_its_sale_stands(self):
        on_sale = self.add_artwork('Low Tide', Artwork.Status.APPROVED)
        Auction.objects.create(
            artwork=on_sale, starting_price=Decimal('120.00'),
            ends_at=timezone.now() + timedelta(days=7, hours=1),
        )
        self.add_artwork('Resting', Artwork.Status.APPROVED)
        response = self.client.get(self.url)
        self.assertContains(
            response,
            '<span class="auction-data">€120 · 7 days left</span>',
            html=True,
        )
        self.assertContains(
            response,
            '<span class="auction-data">Not at auction</span>',
            html=True,
        )

    def test_portrait_is_shown_with_a_description(self):
        self.profile.portrait = make_image('portrait.png')
        self.profile.save()
        response = self.client.get(self.url)
        self.assertContains(response, 'alt="Portrait of Rai Viana"')

    def test_page_without_portrait_shows_no_image(self):
        response = self.client.get(self.url)
        self.assertNotContains(response, 'Portrait of')


@override_settings(STORAGES=IN_MEMORY_STORAGE)
class ArtistPortraitTests(TestCase):
    """Artists add an optional portrait, with the same upload rules
    as artworks."""

    def setUp(self):
        self.user = User.objects.create_user(
            username=USERNAME, password=PASSWORD
        )
        self.profile = ArtistProfile.objects.create(
            user=self.user, display_name='Rai Viana'
        )
        self.url = reverse('accounts:edit_artist_profile')
        self.client.login(username=USERNAME, password=PASSWORD)

    def upload(self, portrait):
        return self.client.post(
            self.url,
            {'display_name': 'Rai Viana', 'bio': '', 'portrait': portrait},
            follow=True,
        )

    def test_form_accepts_files_and_links_to_public_page(self):
        response = self.client.get(self.url)
        self.assertContains(response, 'enctype="multipart/form-data"')
        self.assertContains(
            response,
            f'href="{reverse("accounts:artist", args=[self.profile.pk])}"',
        )

    def test_portrait_is_saved_in_its_own_folder(self):
        self.upload(make_image('portrait.png'))
        self.profile.refresh_from_db()
        self.assertTrue(
            self.profile.portrait.name.startswith('ghost-art-house/artists/')
        )

    def test_portrait_over_the_size_limit_is_refused(self):
        response = self.upload(make_image(padding=10 * 1024 * 1024))
        self.assertContains(response, 'The image must be 10 MB or smaller.')
        self.profile.refresh_from_db()
        self.assertFalse(self.profile.portrait)

    def test_portrait_in_another_format_is_refused(self):
        response = self.upload(make_image('portrait.gif', 'GIF'))
        self.assertContains(response, 'File extension')
        self.profile.refresh_from_db()
        self.assertFalse(self.profile.portrait)

    def test_saving_again_keeps_a_portrait_stored_without_extension(self):
        # Cloudinary stores the portrait under a name with no extension
        stored = default_storage.save(
            'ghost-art-house/artists/portrait_ab12cd', make_image()
        )
        ArtistProfile.objects.filter(pk=self.profile.pk).update(
            portrait=stored
        )
        response = self.client.post(
            self.url, {'display_name': 'Rai', 'bio': 'New words.'}
        )
        self.assertEqual(response.status_code, 302)
        self.profile.refresh_from_db()
        self.assertEqual(self.profile.bio, 'New words.')
        self.assertEqual(self.profile.portrait.name, stored)

    def test_new_portrait_replaces_and_deletes_the_old_one(self):
        self.upload(make_image('first.png'))
        self.profile.refresh_from_db()
        old_name = self.profile.portrait.name
        self.upload(make_image('second.png'))
        self.profile.refresh_from_db()
        self.assertNotEqual(self.profile.portrait.name, old_name)
        self.assertFalse(default_storage.exists(old_name))


class ValidHtmlTests(TestCase):
    """
    Small fixes found by the W3C Nu HTML checker, kept by tests so they
    do not come back.
    """

    def test_file_input_has_no_autocomplete(self):
        # autocomplete is not allowed on a file input
        user = User.objects.create_user(username=USERNAME, password=PASSWORD)
        self.client.force_login(user)
        response = self.client.get(reverse('accounts:become_artist'))
        content = response.content.decode()
        start = content.index('type="file"')
        tag = content[content.rindex('<', 0, start):content.index('>', start)]
        self.assertNotIn('autocomplete', tag)

    def test_search_field_has_one_type(self):
        response = self.client.get(reverse('auctions:list'))
        self.assertContains(response, 'type="search" name="q"', count=1)
        self.assertNotContains(response, 'type="text" name="q"')


class DoorTests(TestCase):
    """
    Logging in and creating an account happen on one card over the
    site's wall: a photo from the story, framed in the card with a short
    sentence, and the form beside it on light paper.
    """

    def test_login_is_a_card_with_the_hand_photo(self):
        # Both doors share the hand with the brush (Rai, 29 Dec)
        response = self.client.get(reverse('accounts:login'))
        self.assertContains(response, 'class="door door-entry"')
        self.assertContains(response, 'images/story-hand.jpg')
        self.assertContains(response, 'Every work here was made by hand.')

    def test_register_is_the_same_card_with_the_hand_photo(self):
        response = self.client.get(reverse('accounts:register'))
        self.assertContains(response, 'class="door door-entry"')
        self.assertContains(response, 'images/story-hand.jpg')

    def test_both_doors_share_one_fixed_card(self):
        # The card keeps one size from Log in to Create an account
        # (#53): only the words and the form change
        for name in ('accounts:login', 'accounts:register'):
            response = self.client.get(reverse(name))
            self.assertContains(response, 'class="door door-entry"')

    def test_a_phone_sees_only_the_form(self):
        # On a phone the photo and its words step aside, so the form,
        # the task of the page, fills the first screen
        for name in ('accounts:login', 'accounts:register'):
            response = self.client.get(reverse(name))
            self.assertContains(
                response, '<div class="door-picture d-none d-md-block">'
            )

    def test_the_photo_is_decorative(self):
        response = self.client.get(reverse('accounts:login'))
        self.assertContains(
            response, '<img class="door-photo" src="', count=1
        )
        self.assertRegex(
            response.content.decode(),
            r'<img class="door-photo" src="[^"]+" alt="">',
        )

    def test_the_other_door_is_offered_before_the_form(self):
        login = self.client.get(reverse('accounts:login')).content.decode()
        self.assertLess(
            login.index('New here?'), login.index('<form method="post"')
        )
        register = self.client.get(
            reverse('accounts:register')
        ).content.decode()
        self.assertLess(
            register.index('Already have an account?'),
            register.index('<form method="post"'),
        )
