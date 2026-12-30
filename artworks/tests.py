"""Tests for the artworks app: submission, artist pages and curation."""

import io
from datetime import timedelta
from decimal import Decimal
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.core.files.storage import default_storage
from django.core.files.uploadedfile import SimpleUploadedFile
from django.db.models import ProtectedError
from django.test import SimpleTestCase, TestCase, override_settings
from django.urls import reverse
from django.utils import timezone
from PIL import Image

from accounts.models import ArtistProfile
from auctions.models import Auction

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
        'style': 'abstract',
        'colour': 'cool',
        'mood': 'calm',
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

    def test_wider_than_tall_is_landscape(self):
        self.assertTrue(self.build(height_cm=70, width_cm=100).is_landscape())

    def test_taller_or_square_is_not_landscape(self):
        self.assertFalse(self.build(height_cm=100, width_cm=70).is_landscape())
        self.assertFalse(self.build(height_cm=50, width_cm=50).is_landscape())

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

    def test_form_lies_on_a_paper_sheet(self):
        self.client.login(username='artist', password=PASSWORD)
        response = self.client.get(self.url)
        self.assertContains(response, 'class="door sheet"')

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

    def test_page_uses_the_shared_head_and_grid(self):
        make_artwork(self.artist, title='Low Tide')
        make_artwork(self.artist, title='Arch')
        self.client.login(username='artist', password=PASSWORD)
        response = self.client.get(self.url)
        self.assertContains(response, 'class="section-head')
        self.assertContains(response, '2 works')
        self.assertContains(response, 'class="auction-grid my-artworks"')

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


@override_settings(STORAGES=IN_MEMORY_STORAGE)
class ArtworkReviewRulesTests(TestCase):
    """The model decides when an artwork may change and when it is reviewed."""

    def setUp(self):
        self.artwork = make_artwork(
            make_artist(), status='rejected', rejection_reason='Too dark.'
        )

    def test_artwork_without_bids_can_be_changed(self):
        self.assertTrue(self.artwork.can_be_changed())

    def test_marking_for_review_resets_status_and_reason(self):
        self.artwork.mark_for_review()
        self.artwork.save()
        self.artwork.refresh_from_db()
        self.assertEqual(self.artwork.status, Artwork.Status.PENDING)
        self.assertEqual(self.artwork.rejection_reason, '')


def edit_details(**changes):
    """Form details for editing: no new image unless one is given."""
    details = valid_details(**changes)
    return {key: value for key, value in details.items() if value is not None}


@override_settings(STORAGES=IN_MEMORY_STORAGE)
class EditArtworkTests(TestCase):
    """Artists edit their own artworks, which then go back to review."""

    def setUp(self):
        self.artist = make_artist()
        self.artwork = make_artwork(self.artist, status='approved')
        self.url = reverse('artworks:edit', args=[self.artwork.pk])

    def test_visitor_is_sent_to_login(self):
        response = self.client.get(self.url)
        self.assertRedirects(
            response, f'{reverse("accounts:login")}?next={self.url}'
        )

    def test_another_artist_gets_not_found(self):
        make_artist('other')
        self.client.login(username='other', password=PASSWORD)
        self.assertEqual(self.client.get(self.url).status_code, 404)
        response = self.client.post(self.url, edit_details(title='Taken'))
        self.assertEqual(response.status_code, 404)
        self.artwork.refresh_from_db()
        self.assertEqual(self.artwork.title, 'Low Tide')

    def test_owner_sees_form_with_current_details(self):
        self.client.login(username='artist', password=PASSWORD)
        response = self.client.get(self.url)
        self.assertTemplateUsed(response, 'artworks/artwork_form.html')
        self.assertContains(response, 'value="Low Tide"')
        self.assertContains(response, 'Edit artwork')

    def test_owner_saves_changes_and_returns_to_list(self):
        self.client.login(username='artist', password=PASSWORD)
        response = self.client.post(
            self.url, edit_details(title='High Tide'), follow=True
        )
        self.assertRedirects(response, reverse('artworks:mine'))
        self.artwork.refresh_from_db()
        self.assertEqual(self.artwork.title, 'High Tide')
        self.assertContains(response, 'Your changes were saved.')

    def test_edited_approved_artwork_goes_back_to_review(self):
        self.client.login(username='artist', password=PASSWORD)
        self.client.post(self.url, edit_details(title='High Tide'))
        self.artwork.refresh_from_db()
        self.assertEqual(self.artwork.status, Artwork.Status.PENDING)

    def test_status_sent_by_the_browser_is_ignored(self):
        self.client.login(username='artist', password=PASSWORD)
        self.client.post(self.url, edit_details(status='approved'))
        self.artwork.refresh_from_db()
        self.assertEqual(self.artwork.status, Artwork.Status.PENDING)

    def test_image_is_kept_when_no_new_one_is_chosen(self):
        old_name = self.artwork.image.name
        self.client.login(username='artist', password=PASSWORD)
        self.client.post(self.url, edit_details())
        self.artwork.refresh_from_db()
        self.assertEqual(self.artwork.image.name, old_name)

    def test_edit_without_a_new_image_keeps_one_stored_without_extension(self):
        # Cloudinary stores the image under a name with no extension; an
        # edit that keeps it must not check that name as a new upload
        stored = default_storage.save(
            'ghost-art-house/artworks/rai-05_flqgbi',
            make_image('ignored.png'),
        )
        Artwork.objects.filter(pk=self.artwork.pk).update(image=stored)
        self.client.login(username='artist', password=PASSWORD)
        response = self.client.post(self.url, edit_details(title='Kept'))
        self.assertRedirects(response, reverse('artworks:mine'))
        self.artwork.refresh_from_db()
        self.assertEqual(self.artwork.title, 'Kept')
        self.assertEqual(self.artwork.image.name, stored)

    def test_new_image_replaces_and_removes_the_old_one(self):
        old_name = self.artwork.image.name
        self.client.login(username='artist', password=PASSWORD)
        data = edit_details()
        data['image'] = make_image('new.png')
        self.client.post(self.url, data)
        self.artwork.refresh_from_db()
        self.assertNotEqual(self.artwork.image.name, old_name)
        self.assertFalse(default_storage.exists(old_name))

    def test_locked_artwork_cannot_be_edited(self):
        self.client.login(username='artist', password=PASSWORD)
        with patch.object(Artwork, 'can_be_changed', return_value=False):
            response = self.client.post(
                self.url, edit_details(title='Changed'), follow=True
            )
        self.assertRedirects(response, reverse('artworks:mine'))
        self.assertContains(
            response, 'This artwork has bids and can no longer be changed.'
        )
        self.artwork.refresh_from_db()
        self.assertEqual(self.artwork.title, 'Low Tide')


@override_settings(STORAGES=IN_MEMORY_STORAGE)
class DeleteArtworkTests(TestCase):
    """Artists delete their own artworks after confirming."""

    def setUp(self):
        self.artist = make_artist()
        self.artwork = make_artwork(self.artist)
        self.url = reverse('artworks:delete', args=[self.artwork.pk])

    def test_visitor_is_sent_to_login(self):
        response = self.client.get(self.url)
        self.assertRedirects(
            response, f'{reverse("accounts:login")}?next={self.url}'
        )

    def test_confirmation_is_a_card_with_the_work(self):
        self.client.login(username='artist', password=PASSWORD)
        response = self.client.get(self.url)
        self.assertContains(response, 'class="door receipt"')

    def test_owner_is_asked_to_confirm_first(self):
        self.client.login(username='artist', password=PASSWORD)
        response = self.client.get(self.url)
        self.assertTemplateUsed(
            response, 'artworks/artwork_confirm_delete.html'
        )
        self.assertContains(response, 'Delete “Low Tide”?')
        self.assertContains(response, 'This cannot be undone.')
        self.assertTrue(Artwork.objects.filter(pk=self.artwork.pk).exists())

    def test_confirming_deletes_artwork_and_its_image(self):
        image_name = self.artwork.image.name
        self.client.login(username='artist', password=PASSWORD)
        response = self.client.post(self.url, follow=True)
        self.assertRedirects(response, reverse('artworks:mine'))
        self.assertFalse(Artwork.objects.filter(pk=self.artwork.pk).exists())
        self.assertFalse(default_storage.exists(image_name))
        self.assertContains(response, '“Low Tide” was deleted.')

    def test_another_artist_gets_not_found(self):
        make_artist('other')
        self.client.login(username='other', password=PASSWORD)
        self.assertEqual(self.client.post(self.url).status_code, 404)
        self.assertTrue(Artwork.objects.filter(pk=self.artwork.pk).exists())

    def test_locked_artwork_cannot_be_deleted(self):
        self.client.login(username='artist', password=PASSWORD)
        with patch.object(Artwork, 'can_be_changed', return_value=False):
            response = self.client.post(self.url, follow=True)
        self.assertRedirects(response, reverse('artworks:mine'))
        self.assertTrue(Artwork.objects.filter(pk=self.artwork.pk).exists())

    def test_list_offers_edit_and_delete_for_each_artwork(self):
        self.client.login(username='artist', password=PASSWORD)
        response = self.client.get(reverse('artworks:mine'))
        edit_url = reverse('artworks:edit', args=[self.artwork.pk])
        self.assertContains(response, f'href="{edit_url}"')
        self.assertContains(response, f'href="{self.url}"')


@override_settings(STORAGES=IN_MEMORY_STORAGE)
class CurationRulesTests(TestCase):
    """The model keeps curation decisions consistent."""

    def setUp(self):
        self.artwork = make_artwork(make_artist())

    def test_rejecting_without_a_reason_is_invalid(self):
        self.artwork.status = Artwork.Status.REJECTED
        with self.assertRaises(ValidationError) as error:
            self.artwork.full_clean()
        self.assertIn('rejection_reason', error.exception.message_dict)

    def test_rejecting_with_a_reason_is_valid(self):
        self.artwork.status = Artwork.Status.REJECTED
        self.artwork.rejection_reason = 'The photo is out of focus.'
        self.artwork.full_clean()

    def test_saving_any_other_status_clears_the_reason(self):
        self.artwork.status = Artwork.Status.REJECTED
        self.artwork.rejection_reason = 'The photo is out of focus.'
        self.artwork.save()
        for status in (Artwork.Status.APPROVED, Artwork.Status.PENDING):
            self.artwork.status = status
            self.artwork.rejection_reason = 'Left over from before.'
            self.artwork.save()
            self.artwork.refresh_from_db()
            self.assertEqual(self.artwork.rejection_reason, '')

    def test_approving_clears_an_old_rejection_reason(self):
        self.artwork.status = Artwork.Status.REJECTED
        self.artwork.rejection_reason = 'The photo is out of focus.'
        self.artwork.save()
        self.artwork.approve()
        self.artwork.save()
        self.artwork.refresh_from_db()
        self.assertEqual(self.artwork.status, Artwork.Status.APPROVED)
        self.assertEqual(self.artwork.rejection_reason, '')


@override_settings(STORAGES=IN_MEMORY_STORAGE)
class ArtworkTagsTests(TestCase):
    """
    The artist describes each artwork with a style, a colour and a mood,
    from fixed lists, so buyers can filter the auctions; the curator can
    correct them.
    """

    def setUp(self):
        make_artist()
        self.client.login(username='artist', password=PASSWORD)

    def submit(self, **changes):
        data = valid_details(**changes)
        data['image'] = make_image()
        return self.client.post(reverse('artworks:submit'), data)

    def test_artist_chooses_style_colour_and_mood(self):
        self.submit(style='line', colour='mono', mood='contemplative')
        artwork = Artwork.objects.get()
        self.assertEqual(artwork.style, Artwork.Style.LINE)
        self.assertEqual(artwork.colour, Artwork.Colour.MONO)
        self.assertEqual(artwork.mood, Artwork.Mood.CONTEMPLATIVE)

    def test_each_one_is_required(self):
        response = self.submit(style='', colour='', mood='')
        self.assertFalse(Artwork.objects.exists())
        for field in ('style', 'colour', 'mood'):
            self.assertIn(field, response.context['form'].errors)

    def test_a_choice_outside_the_list_is_refused(self):
        response = self.submit(style='baroque')
        self.assertFalse(Artwork.objects.exists())
        self.assertIn('style', response.context['form'].errors)

    def test_the_lists_read_in_plain_words(self):
        self.assertEqual(Artwork.Style.LINE.label, 'Line drawing')
        self.assertEqual(Artwork.Colour.MONO.label, 'Black & white')
        self.assertEqual(Artwork.Colour.EARTH.label, 'Earth & neutral')
        self.assertEqual(len(Artwork.Mood.choices), 5)


@override_settings(STORAGES=IN_MEMORY_STORAGE)
class CurationAdminTests(TestCase):
    """The administrator approves or rejects artworks in the admin panel."""

    def setUp(self):
        User.objects.create_superuser(username='curator', password=PASSWORD)
        self.client.login(username='curator', password=PASSWORD)
        self.artwork = make_artwork(make_artist())
        self.change_url = reverse(
            'admin:artworks_artwork_change', args=[self.artwork.pk]
        )

    def test_curator_can_correct_style_colour_and_mood(self):
        response = self.client.get(self.change_url)
        for field in ('style', 'colour', 'mood'):
            self.assertContains(response, f'name="{field}"')

    def decide(self, status, reason=''):
        return self.client.post(
            self.change_url, {'status': status, 'rejection_reason': reason}
        )

    def test_curator_sees_the_artwork_image(self):
        response = self.client.get(self.change_url)
        self.assertContains(response, f'src="{self.artwork.image.url}"')

    def test_curator_approves_an_artwork(self):
        self.decide('approved')
        self.artwork.refresh_from_db()
        self.assertEqual(self.artwork.status, Artwork.Status.APPROVED)

    def test_rejecting_without_a_reason_shows_an_error(self):
        response = self.decide('rejected')
        self.assertContains(response, 'Give a reason when rejecting')
        self.artwork.refresh_from_db()
        self.assertEqual(self.artwork.status, Artwork.Status.PENDING)

    def test_approving_a_rejected_artwork_clears_its_reason(self):
        self.decide('rejected', 'The photo is out of focus.')
        self.decide('approved', 'The photo is out of focus.')
        self.artwork.refresh_from_db()
        self.assertEqual(self.artwork.rejection_reason, '')

    def test_curator_rejects_with_a_reason(self):
        self.decide('rejected', 'The photo is out of focus.')
        self.artwork.refresh_from_db()
        self.assertEqual(self.artwork.status, Artwork.Status.REJECTED)
        self.assertEqual(
            self.artwork.rejection_reason, 'The photo is out of focus.'
        )

    def test_curator_cannot_change_the_artists_details(self):
        self.client.post(
            self.change_url,
            {'status': 'approved', 'rejection_reason': '', 'title': 'Other'},
        )
        self.artwork.refresh_from_db()
        self.assertEqual(self.artwork.title, 'Low Tide')

    def test_artworks_cannot_be_added_in_the_admin(self):
        response = self.client.get(reverse('admin:artworks_artwork_add'))
        self.assertEqual(response.status_code, 403)

    def test_bulk_action_approves_selected_artworks(self):
        second = make_artwork(make_artist('second'), title='Second')
        self.client.post(
            reverse('admin:artworks_artwork_changelist'),
            {
                'action': 'approve_selected',
                '_selected_action': [self.artwork.pk, second.pk],
            },
        )
        statuses = set(Artwork.objects.values_list('status', flat=True))
        self.assertEqual(statuses, {Artwork.Status.APPROVED})

    def test_artworks_waiting_for_review_are_listed_first(self):
        # Newer than the pending artwork, but already decided
        make_artwork(
            make_artist('newer'), title='Rejected', status='rejected',
            rejection_reason='Too dark.',
        )
        response = self.client.get(
            reverse('admin:artworks_artwork_changelist')
        )
        listed = response.context['cl'].result_list
        titles = [artwork.title for artwork in listed]
        self.assertEqual(titles[0], 'Low Tide')


@override_settings(STORAGES=IN_MEMORY_STORAGE)
class ArtworkPageTests(TestCase):
    """The public artwork page shows approved artworks, with what a buyer
    needs to decide always visible and the rest on request."""

    def setUp(self):
        self.artist = make_artist()
        self.artwork = make_artwork(self.artist)
        self.artwork.approve()
        self.artwork.save()
        self.url = reverse('artworks:detail', args=[self.artwork.pk])

    def hide(self, status, reason=''):
        """Puts the artwork back out of public view."""
        self.artwork.status = status
        self.artwork.rejection_reason = reason
        self.artwork.save()

    def test_approved_artwork_is_public(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'artworks/artwork_detail.html')
        self.assertContains(response, '<h1>Low Tide</h1>', html=True)
        self.assertContains(response, 'Artist')

    def test_pending_artwork_is_hidden_from_others(self):
        self.hide(Artwork.Status.PENDING)
        make_artist('visitor')
        self.client.login(username='visitor', password=PASSWORD)
        self.assertEqual(self.client.get(self.url).status_code, 404)

    def test_rejected_artwork_is_hidden_from_visitors(self):
        self.hide(Artwork.Status.REJECTED, 'Image too dark.')
        self.assertEqual(self.client.get(self.url).status_code, 404)

    def test_missing_artwork_returns_404(self):
        url = reverse('artworks:detail', args=[self.artwork.pk + 1])
        self.assertEqual(self.client.get(url).status_code, 404)

    def test_artist_previews_own_pending_artwork(self):
        self.hide(Artwork.Status.PENDING)
        self.client.login(username='artist', password=PASSWORD)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(
            response, 'Pending review — only you can see this page.'
        )

    def test_approved_artwork_shows_no_preview_notice(self):
        self.client.login(username='artist', password=PASSWORD)
        response = self.client.get(self.url)
        self.assertNotContains(response, 'only you can see this page')

    def test_buyer_essentials_are_always_visible(self):
        response = self.client.get(self.url)
        self.assertContains(response, '60 × 80 × 3 cm')
        self.assertContains(response, 'Signed')
        # Prices read the same on every page: €25, not €25.00. Each
        # fact is a label and a value
        self.assertContains(
            response, '<dt>Shipping</dt><dd>€25 from Portugal</dd>',
            html=True,
        )
        self.assertContains(response, "No buyer's fee")

    def test_free_shipping_is_stated(self):
        self.artwork.shipping_price = Decimal('0')
        self.artwork.save()
        response = self.client.get(self.url)
        self.assertContains(
            response, '<dt>Shipping</dt><dd>Free, from Portugal</dd>',
            html=True,
        )

    def test_unsigned_artwork_says_so(self):
        self.artwork.signed = False
        self.artwork.save()
        self.assertContains(self.client.get(self.url), 'Unsigned')

    def test_page_hangs_in_the_soft_room(self):
        # The same room as the lists of works, its light kept low
        response = self.client.get(self.url)
        self.assertContains(
            response, 'class="page-wall page-soft page-artwork"'
        )
        self.assertContains(response, 'class="wall-leaves"')
        self.assertContains(response, 'js/wall-light.js')

    def test_details_open_on_request(self):
        response = self.client.get(self.url)
        self.assertContains(
            response, '<summary>About the work</summary>', html=True
        )
        self.assertContains(response, 'A grey morning on the estuary.')
        # Medium and year as labelled pairs, like the facts above
        self.assertContains(
            response, '<dt>Medium</dt><dd>Oil on canvas</dd>', html=True
        )

    def test_dispatch_time_is_shown(self):
        response = self.client.get(self.url)
        self.assertContains(
            response,
            '<dt>Dispatch</dt><dd>Within 5 days of payment</dd>',
            html=True,
        )

    def test_framing_is_shown_when_available(self):
        self.artwork.framing_price = Decimal('60.00')
        self.artwork.framing_days = 7
        self.artwork.save()
        response = self.client.get(self.url)
        self.assertContains(
            response,
            '<dt>Framing</dt><dd>Optional, €60 · adds 7 days</dd>',
            html=True,
        )
        self.assertContains(
            response, 'Chosen at checkout. Bids are for the unframed work.'
        )

    def test_framing_says_when_it_is_not_offered(self):
        response = self.client.get(self.url)
        self.assertContains(
            response, '<dt>Framing</dt><dd>Not offered</dd>', html=True
        )

    def test_image_opens_in_a_larger_view(self):
        response = self.client.get(self.url)
        # The button names its purpose and the artwork for screen readers
        self.assertContains(response, 'data-bs-target="#artwork-enlarged"')
        self.assertContains(response, 'Enlarge')
        self.assertContains(response, 'id="artwork-enlarged"')
        # The larger view has a close button and the same description
        self.assertContains(response, 'aria-label="Close"')
        self.assertContains(response, self.artwork.alt_text, count=2)

    def test_main_image_keeps_its_shape_before_it_loads(self):
        # The work's size in cm reserves its place, so the price and the
        # bid below never jump when the image arrives (Lighthouse CLS)
        response = self.client.get(self.url)
        w, h = self.artwork.width_cm, self.artwork.height_cm
        self.assertContains(
            response, f'width="{w}" height="{h}" style="--ratio: {w} / {h}"'
        )

    def test_artwork_page_links_to_the_artist(self):
        profile = self.artist.artist_profile
        response = self.client.get(self.url)
        self.assertContains(
            response, f'href="{reverse("accounts:artist", args=[profile.pk])}"'
        )

    def test_artwork_of_deactivated_artist_is_hidden(self):
        self.artist.is_active = False
        self.artist.save()
        self.assertEqual(self.client.get(self.url).status_code, 404)

    def test_my_artworks_links_each_title_to_its_page(self):
        self.client.login(username='artist', password=PASSWORD)
        response = self.client.get(reverse('artworks:mine'))
        self.assertContains(response, f'href="{self.url}"')


@override_settings(STORAGES=IN_MEMORY_STORAGE)
class PublicArtworksTests(TestCase):
    """The model decides, in one place, which artworks anyone may see."""

    def setUp(self):
        self.artist = make_artist()

    def add(self, title, status):
        artwork = make_artwork(self.artist, title=title)
        artwork.status = status
        artwork.save()
        return artwork

    def test_only_approved_artworks_are_public(self):
        approved = self.add('Shown', Artwork.Status.APPROVED)
        self.add('Waiting', Artwork.Status.PENDING)
        self.add('Refused', Artwork.Status.REJECTED)
        self.assertQuerySetEqual(Artwork.objects.public(), [approved])

    def test_deactivated_artists_artworks_are_not_public(self):
        self.add('Shown', Artwork.Status.APPROVED)
        self.artist.is_active = False
        self.artist.save()
        self.assertFalse(Artwork.objects.public().exists())


@override_settings(STORAGES=IN_MEMORY_STORAGE)
class RoomImageTests(TestCase):
    """An optional photo of the artwork in a room shows buyers its scale
    and presence; it is checked like the main image."""

    def setUp(self):
        self.artist = make_artist()
        self.client.login(username='artist', password=PASSWORD)

    def submit(self, **files):
        data = valid_details()
        data['image'] = make_image()
        data.update(files)
        return self.client.post(reverse('artworks:submit'), data)

    def test_room_image_is_optional(self):
        self.submit()
        self.assertFalse(Artwork.objects.get().room_image)

    def test_room_image_is_saved_with_the_artwork(self):
        self.submit(room_image=make_image('room.png'))
        self.assertTrue(Artwork.objects.get().room_image)

    def test_room_image_in_another_format_is_refused(self):
        response = self.submit(room_image=make_image('room.gif', 'GIF'))
        self.assertFalse(Artwork.objects.exists())
        self.assertContains(response, 'room_image')

    def test_artwork_page_shows_the_room_image(self):
        artwork = make_artwork(self.artist, status=Artwork.Status.APPROVED)
        artwork.room_image = make_image('room.png')
        artwork.save()
        response = self.client.get(
            reverse('artworks:detail', args=[artwork.pk])
        )
        self.assertContains(response, artwork.room_image.url)
        self.assertContains(response, f'{artwork.alt_text} Shown in a room.')

    def test_artwork_page_without_a_room_image_shows_none(self):
        artwork = make_artwork(self.artist, status=Artwork.Status.APPROVED)
        response = self.client.get(
            reverse('artworks:detail', args=[artwork.pk])
        )
        self.assertNotContains(response, 'Shown in a room.')


@override_settings(STORAGES=IN_MEMORY_STORAGE)
class UploadFolderTests(TestCase):
    """
    Submitting a work is as simple as dropping a file in a folder: a
    light paper area for the image, with a preview, and the rest of the
    form in short groups, the optional ones folded away.
    """

    def setUp(self):
        self.url = reverse('artworks:submit')
        self.client.force_login(make_artist())

    def test_image_is_dropped_in_a_paper_folder(self):
        response = self.client.get(self.url)
        self.assertContains(response, 'class="drop-zone"')
        self.assertContains(response, 'Drag your work here, or choose a file')
        self.assertContains(response, 'data-drop-preview')
        self.assertContains(response, 'js/drop-zone.js')

    def test_the_file_input_stays_a_real_input(self):
        # Keyboard and screen readers keep the browser's own file picker
        response = self.client.get(self.url)
        self.assertContains(response, 'type="file" name="image"')
        self.assertContains(response, 'for="id_image"')

    def test_details_come_in_short_groups(self):
        response = self.client.get(self.url)
        for legend in ('The work', 'Shipping'):
            self.assertContains(response, f'<legend>{legend}</legend>')
        for summary in ('Framing, optional', 'A photo in a room, optional'):
            self.assertContains(response, f'<summary>{summary}</summary>')

    def test_says_what_happens_next(self):
        response = self.client.get(self.url)
        self.assertContains(response, 'What happens next')
        self.assertContains(response, 'A curator looks at your work')

    def test_a_submission_still_works(self):
        data = valid_details()
        data['image'] = make_image()
        self.client.post(self.url, data)
        self.assertEqual(Artwork.objects.count(), 1)

    def test_errors_open_the_group_they_belong_to(self):
        data = valid_details(framing_price='-5')
        data['image'] = make_image()
        response = self.client.post(self.url, data)
        self.assertContains(
            response, '<details class="form-more" open>', count=1
        )


@override_settings(STORAGES=IN_MEMORY_STORAGE)
class ApprovalNoticeTests(TestCase):
    """
    Once the curator approves a work, its artist sees it at the top of
    every page, with a way to start its auction, until they do.
    """

    def setUp(self):
        self.artist = make_artist()
        self.artwork = make_artwork(
            self.artist, title='Knot', status=Artwork.Status.APPROVED
        )
        self.start = reverse('auctions:start', args=[self.artwork.pk])

    def test_queryset_finds_approved_works_never_auctioned(self):
        make_artwork(self.artist, title='Bust')
        self.assertEqual(
            list(Artwork.objects.awaiting_first_auction()), [self.artwork]
        )

    def test_artist_is_told_and_can_start_the_auction(self):
        self.client.force_login(self.artist)
        response = self.client.get('/')
        self.assertContains(response, 'Knot was approved.')
        self.assertContains(response, f'href="{self.start}"')

    def test_no_notice_once_the_auction_has_started(self):
        Auction.objects.create(
            artwork=self.artwork, starting_price=100,
            starts_at=timezone.now(),
            ends_at=timezone.now() + timedelta(days=7),
        )
        self.client.force_login(self.artist)
        self.assertNotContains(self.client.get('/'), 'was approved.')

    def test_no_notice_for_a_work_still_waiting(self):
        Artwork.objects.filter(pk=self.artwork.pk).update(
            status=Artwork.Status.PENDING
        )
        self.client.force_login(self.artist)
        self.assertNotContains(self.client.get('/'), 'was approved.')

    def test_nobody_else_sees_it(self):
        self.assertNotContains(self.client.get('/'), 'was approved.')
        self.client.force_login(make_artist('other'))
        self.assertNotContains(self.client.get('/'), 'was approved.')


class PictureFilterTests(SimpleTestCase):
    """
    The picture filter asks Cloudinary for a copy sized for its place,
    laid on white, in the lightest format; other storage is left as is.
    """

    class FakeImage:
        def __init__(self, url):
            self.url = url

    def test_cloudinary_image_is_sized_and_laid_on_white(self):
        from artworks.templatetags.artwork_tags import picture
        image = self.FakeImage(
            'https://res.cloudinary.com/demo/image/upload/v1/media/work'
        )
        self.assertEqual(
            picture(image, 800),
            'https://res.cloudinary.com/demo/image/upload/'
            'c_limit,w_800,b_white,f_auto,q_auto/v1/media/work',
        )

    def test_other_storage_keeps_its_url(self):
        from artworks.templatetags.artwork_tags import picture
        image = self.FakeImage('/media/artworks/work.jpg')
        self.assertEqual(picture(image, 800), '/media/artworks/work.jpg')

    def test_no_image_gives_an_empty_url(self):
        from artworks.templatetags.artwork_tags import picture
        self.assertEqual(picture(None, 800), '')
