"""Tests for the home app."""

from django.test import TestCase, override_settings
from django.urls import reverse

from artworks.models import Artwork
from artworks.tests import IN_MEMORY_STORAGE, make_artist, make_artwork


class HomePageTests(TestCase):
    """The home page is public and introduces the site."""

    def test_home_page_loads_without_login(self):
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'home/index.html')

    def test_home_page_explains_the_site(self):
        response = self.client.get('/')
        self.assertContains(response, 'Ghost Art House')
        # The one-sentence purpose is the page's main heading
        self.assertContains(
            response,
            '<h1>Original art by emerging artists, sold at auction.</h1>',
            html=True,
        )


class NavigationTests(TestCase):
    """The main navigation lives in the base template, on every page."""

    def test_page_has_labelled_main_navigation(self):
        response = self.client.get('/')
        self.assertContains(response, '<nav aria-label="Main"')

    def test_site_name_links_home_and_marks_current_page(self):
        response = self.client.get('/')
        self.assertContains(
            response,
            '<a class="site-name" href="/" aria-current="page">'
            'Ghost Art House</a>',
            html=True,
        )

    def test_skip_link_jumps_to_main_content(self):
        response = self.client.get('/')
        self.assertContains(
            response,
            '<a class="skip-link" href="#main-content">'
            'Skip to main content</a>',
            html=True,
        )
        self.assertContains(response, '<main id="main-content"')


@override_settings(STORAGES=IN_MEMORY_STORAGE)
class HomeGalleryTests(TestCase):
    """Visitors see artworks on the home page, in the Drift layout,
    without logging in."""

    def setUp(self):
        self.artist = make_artist()

    def add(self, title, status=Artwork.Status.APPROVED):
        artwork = make_artwork(self.artist, title=title)
        artwork.status = status
        artwork.save()
        return artwork

    def test_approved_artwork_is_shown_with_title_and_artist(self):
        artwork = self.add('Low Tide')
        response = self.client.get('/')
        self.assertContains(
            response, f'href="{reverse("artworks:detail", args=[artwork.pk])}"'
        )
        self.assertContains(response, 'Low Tide')
        self.assertContains(response, 'Artist')
        self.assertContains(response, artwork.alt_text)

    def test_artworks_not_public_are_left_out(self):
        self.add('Waiting', Artwork.Status.PENDING)
        self.add('Refused', Artwork.Status.REJECTED)
        response = self.client.get('/')
        self.assertNotContains(response, 'Waiting')
        self.assertNotContains(response, 'Refused')

    def test_shows_the_eight_newest_artworks(self):
        titles = [f'Work {number}' for number in range(1, 10)]
        for title in titles:
            self.add(title)
        response = self.client.get('/')
        shown = [artwork.title for artwork in response.context['artworks']]
        # Newest first, and the oldest of the nine is left out
        self.assertEqual(shown, list(reversed(titles[1:])))

    def test_artworks_sit_in_the_drift_layout(self):
        self.add('Low Tide')
        response = self.client.get('/')
        self.assertContains(response, '<ul class="drift"')

    def test_empty_gallery_says_artworks_are_coming(self):
        response = self.client.get('/')
        self.assertContains(response, 'The first artworks arrive soon.')
        self.assertNotContains(response, 'class="drift"')

