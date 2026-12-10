"""Tests for the accounts app: accounts, login and artist profiles."""

from django.contrib.auth import get_user_model
from django.db.models import ProtectedError
from django.test import TestCase
from django.urls import reverse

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

    def test_visitor_sees_register_link_in_menu(self):
        response = self.client.get(reverse('home:index'))
        self.assertContains(
            response,
            f'<a class="nav-link" href="{self.url}">Register</a>',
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


class ArtistMenuTests(TestCase):
    """The menu leads users to activate or edit their artist profile."""

    def setUp(self):
        self.user = User.objects.create_user(
            username=USERNAME, password=PASSWORD
        )
        self.client.login(username=USERNAME, password=PASSWORD)

    def test_user_without_profile_sees_become_an_artist(self):
        response = self.client.get(reverse('home:index'))
        self.assertContains(
            response,
            f'<a class="nav-link" href="{reverse("accounts:become_artist")}">'
            'Become an artist</a>',
            html=True,
        )

    def test_artist_sees_link_to_their_profile(self):
        ArtistProfile.objects.create(user=self.user, display_name='Rai')
        response = self.client.get(reverse('home:index'))
        self.assertContains(
            response,
            '<a class="nav-link" href="'
            f'{reverse("accounts:edit_artist_profile")}">Artist profile</a>',
            html=True,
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
