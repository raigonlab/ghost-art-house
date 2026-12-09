"""Tests for the artworks app: submitting and listing artworks."""

import io
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.db.models import ProtectedError
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone
from PIL import Image

from accounts.models import ArtistProfile

from .models import Artwork

User = get_user_model()

# Test-only credentials, created in the test database and destroyed after
PASSWORD = 'test-pass-4821'

# Uploads in tests stay in memory and never reach Cloudinary
IN_MEMORY_STORAGE = {
    'default': {'BACKEND': 'django.core.files.storage.InMemoryStorage'},
    'staticfiles': {
        'BACKEND': 'django.contrib.staticfiles.storage.StaticFilesStorage',
    },
}


def make_image(name='artwork.png', image_format='PNG', padding=0):
    """Return a small, real image file, optionally padded to a larger size."""
    buffer = io.BytesIO()
    Image.new('RGB', (10, 10), 'white').save(buffer, image_format)
    content = buffer.getvalue() + b'\0' * padding
    return SimpleUploadedFile(
        name, content, content_type=f'image/{image_format.lower()}'
    )


def make_artist(username='artist'):
    """Return a user with an artist profile."""
    user = User.objects.create_user(username=username, password=PASSWORD)
    ArtistProfile.objects.create(user=user, display_name=username.title())
    return user


def valid_details(**changes):
    """Return the form details of a valid artwork, with optional changes."""
    details = {
        'title': 'Low Tide',
        'medium': 'Oil on canvas',
        'height_cm': 60,
        'width_cm': 80,
        'depth_cm': 3,
        'signed': True,
        'year': 2026,
        'description': 'A grey morning on the estuary.',
        'alt_text': 'Grey water meeting a pale sky over mudflats.',
        'shipping_price': '25.00',
        'ships_from': 'Portugal',
        'dispatch_days': 5,
        'framing_price': '',
        'framing_days': '',
    }
    details.update(changes)
    return details


@override_settings(STORAGES=IN_MEMORY_STORAGE)
class ArtworkModelTests(TestCase):
    """The artwork model keeps its own data valid."""

    def setUp(self):
        self.profile = make_artist().artist_profile

    def build(self, **changes):
        details = valid_details(**changes)
        details['framing_price'] = details['framing_price'] or None
        details['framing_days'] = details['framing_days'] or None
        return Artwork(artist=self.profile, image=make_image(), **details)

    def test_new_artwork_waits_for_review(self):
        artwork = self.build()
        artwork.save()
        self.assertEqual(artwork.status, Artwork.Status.PENDING)
        self.assertEqual(str(artwork), 'Low Tide')

    def test_image_is_stored_in_the_project_folder(self):
        artwork = self.build()
        artwork.save()
        self.assertTrue(
            artwork.image.name.startswith('ghost-art-house/artworks/')
        )

    def test_valid_artwork_passes_validation(self):
        self.build().full_clean()

    def test_year_cannot_be_in_the_future(self):
        artwork = self.build(year=timezone.now().year + 1)
        with self.assertRaises(ValidationError) as error:
            artwork.full_clean()
        self.assertIn('year', error.exception.message_dict)

    def test_year_cannot_be_before_1900(self):
        with self.assertRaises(ValidationError) as error:
            self.build(year=1899).full_clean()
        self.assertIn('year', error.exception.message_dict)

    def test_dispatch_days_must_be_at_least_one(self):
        with self.assertRaises(ValidationError) as error:
            self.build(dispatch_days=0).full_clean()
        self.assertIn('dispatch_days', error.exception.message_dict)

    def test_framing_price_needs_framing_days(self):
        with self.assertRaises(ValidationError) as error:
            self.build(framing_price=Decimal('80.00')).full_clean()
        self.assertIn('framing_days', error.exception.message_dict)

    def test_framing_days_need_framing_price(self):
        with self.assertRaises(ValidationError) as error:
            self.build(framing_days=7).full_clean()
        self.assertIn('framing_price', error.exception.message_dict)

    def test_framing_with_price_and_days_is_valid(self):
        self.build(framing_price=Decimal('80.00'), framing_days=7).full_clean()

    def test_size_reads_height_by_width_by_depth(self):
        self.assertEqual(self.build().size_label, '60 × 80 × 3 cm')

    def test_size_without_depth_reads_height_by_width(self):
        self.assertEqual(self.build(depth_cm=None).size_label, '60 × 80 cm')

    def test_height_and_width_must_be_at_least_one_cm(self):
        with self.assertRaises(ValidationError) as error:
            self.build(height_cm=0, width_cm=0).full_clean()
        self.assertIn('height_cm', error.exception.message_dict)
        self.assertIn('width_cm', error.exception.message_dict)

    def test_shipping_can_be_free_but_not_negative(self):
        self.build(shipping_price=Decimal('0.00')).full_clean()
        with self.assertRaises(ValidationError) as error:
            self.build(shipping_price=Decimal('-1.00')).full_clean()
        self.assertIn('shipping_price', error.exception.message_dict)

    def test_artist_with_artworks_cannot_be_deleted(self):
        self.build().save()
        with self.assertRaises(ProtectedError):
            self.profile.delete()


@override_settings(STORAGES=IN_MEMORY_STORAGE)
class SubmitArtworkTests(TestCase):
    """Only artists submit artworks, which then wait for review."""

    def setUp(self):
        self.url = reverse('artworks:submit')
        self.artist = make_artist()

    def submit(self, image=None, **changes):
        data = valid_details(**changes)
        data['image'] = image or make_image()
        return self.client.post(self.url, data, follow=True)

    def test_visitor_is_sent_to_login(self):
        response = self.client.get(self.url)
        self.assertRedirects(
            response, f'{reverse("accounts:login")}?next={self.url}'
        )

    def test_user_without_artist_profile_is_sent_to_activate_one(self):
        User.objects.create_user(username='buyer', password=PASSWORD)
        self.client.login(username='buyer', password=PASSWORD)
        response = self.client.get(self.url, follow=True)
        self.assertRedirects(response, reverse('accounts:become_artist'))
        self.assertContains(
            response, 'Activate your artist profile to sell your work.'
        )

    def test_artist_sees_the_form(self):
        self.client.login(username='artist', password=PASSWORD)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'artworks/artwork_form.html')

    def test_valid_submission_is_saved_as_pending_for_this_artist(self):
        self.client.login(username='artist', password=PASSWORD)
        response = self.submit()
        artwork = Artwork.objects.get()
        self.assertEqual(artwork.artist, self.artist.artist_profile)
        self.assertEqual(artwork.status, Artwork.Status.PENDING)
        self.assertRedirects(response, reverse('artworks:mine'))
        self.assertContains(response, 'Your artwork was submitted for review.')

    def test_status_sent_by_the_browser_is_ignored(self):
        self.client.login(username='artist', password=PASSWORD)
        self.submit(status='approved')
        self.assertEqual(Artwork.objects.get().status, Artwork.Status.PENDING)

    def test_missing_alt_text_shows_error(self):
        self.client.login(username='artist', password=PASSWORD)
        response = self.submit(alt_text='')
        self.assertFormError(
            response.context['form'], 'alt_text', 'This field is required.'
        )
        self.assertFalse(Artwork.objects.exists())

    def test_missing_shipping_details_show_errors(self):
        self.client.login(username='artist', password=PASSWORD)
        response = self.submit(shipping_price='', ships_from='')
        form = response.context['form']
        self.assertIn('shipping_price', form.errors)
        self.assertIn('ships_from', form.errors)
        self.assertFalse(Artwork.objects.exists())

    def test_image_over_10_mb_is_refused(self):
        self.client.login(username='artist', password=PASSWORD)
        response = self.submit(image=make_image(padding=10 * 1024 * 1024))
        self.assertFormError(
            response.context['form'], 'image',
            'The image must be 10 MB or smaller.',
        )
        self.assertFalse(Artwork.objects.exists())

    def test_image_in_other_format_is_refused(self):
        self.client.login(username='artist', password=PASSWORD)
        response = self.submit(image=make_image('artwork.gif', 'GIF'))
        self.assertTrue(response.context['form'].errors['image'])
        self.assertFalse(Artwork.objects.exists())

    def test_form_shows_progress_text_while_uploading(self):
        self.client.login(username='artist', password=PASSWORD)
        response = self.client.get(self.url)
        self.assertContains(response, 'data-processing-text="Uploading…"')

    def test_artist_sees_sell_link_in_menu(self):
        self.client.login(username='artist', password=PASSWORD)
        response = self.client.get(reverse('home:index'))
        self.assertContains(
            response,
            f'<a class="nav-link" href="{self.url}">Sell</a>',
            html=True,
        )


def make_artwork(artist, **changes):
    """Save and return an artwork for the given artist user."""
    details = valid_details(**changes)
    details['framing_price'] = details['framing_price'] or None
    details['framing_days'] = details['framing_days'] or None
    return Artwork.objects.create(
        artist=artist.artist_profile, image=make_image(), **details
    )


@override_settings(STORAGES=IN_MEMORY_STORAGE)
class MyArtworksTests(TestCase):
    """Artists see their own artworks and the review status of each."""

    def setUp(self):
        self.url = reverse('artworks:mine')
        self.artist = make_artist()

    def test_visitor_is_sent_to_login(self):
        response = self.client.get(self.url)
        self.assertRedirects(
            response, f'{reverse("accounts:login")}?next={self.url}'
        )

    def test_user_without_artist_profile_is_sent_to_activate_one(self):
        User.objects.create_user(username='buyer', password=PASSWORD)
        self.client.login(username='buyer', password=PASSWORD)
        response = self.client.get(self.url)
        self.assertRedirects(response, reverse('accounts:become_artist'))

    def test_artist_sees_only_their_own_artworks(self):
        make_artwork(self.artist, title='Low Tide')
        make_artwork(make_artist('other'), title='Not Mine')
        self.client.login(username='artist', password=PASSWORD)
        response = self.client.get(self.url)
        self.assertTemplateUsed(response, 'artworks/my_artworks.html')
        self.assertContains(response, 'Low Tide')
        self.assertNotContains(response, 'Not Mine')

    def test_each_artwork_shows_its_status(self):
        make_artwork(self.artist, title='Waiting')
        make_artwork(self.artist, title='Chosen', status='approved')
        self.client.login(username='artist', password=PASSWORD)
        response = self.client.get(self.url)
        self.assertContains(response, 'Pending review')
        self.assertContains(response, 'Approved')

    def test_rejected_artwork_shows_the_reason(self):
        make_artwork(
            self.artist, title='Blurry', status='rejected',
            rejection_reason='The photo is out of focus.',
        )
        self.client.login(username='artist', password=PASSWORD)
        response = self.client.get(self.url)
        self.assertContains(response, 'Rejected')
        self.assertContains(response, 'The photo is out of focus.')

    def test_image_has_its_description_as_alt_text(self):
        make_artwork(self.artist, alt_text='Grey water under a pale sky.')
        self.client.login(username='artist', password=PASSWORD)
        response = self.client.get(self.url)
        self.assertContains(response, 'alt="Grey water under a pale sky."')

    def test_empty_list_invites_a_first_submission(self):
        self.client.login(username='artist', password=PASSWORD)
        response = self.client.get(self.url)
        self.assertContains(
            response, 'You have not submitted any artworks yet.'
        )
        self.assertContains(response, f'href="{reverse("artworks:submit")}"')

    def test_artist_sees_my_artworks_link_in_menu(self):
        self.client.login(username='artist', password=PASSWORD)
        response = self.client.get(reverse('home:index'))
        self.assertContains(
            response,
            f'<a class="nav-link" href="{self.url}">My artworks</a>',
            html=True,
        )
