"""Tests for the accounts app: logging in and out."""

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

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
