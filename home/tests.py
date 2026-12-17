"""Tests for the home app."""

from decimal import Decimal

from django.template.loader import render_to_string
from django.test import TestCase, override_settings
from django.urls import reverse

from artworks.models import Artwork
from artworks.tests import IN_MEMORY_STORAGE, make_artist, make_artwork
from checkout.tests import make_paid_order, make_won_order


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



@override_settings(STORAGES=IN_MEMORY_STORAGE)
class GhostTests(TestCase):
    """A sold artwork becomes a ghost on the home page: an empty outline
    in its real proportions, with its title, "Sold" and final price."""

    def setUp(self):
        self.buyer = make_artist('buyer')

    def test_sold_price_is_only_given_for_paid_orders(self):
        paid = make_paid_order(self.buyer).auction.artwork
        waiting = make_won_order(self.buyer).auction.artwork
        prices = {
            artwork.pk: artwork.sold_price
            for artwork in Artwork.objects.with_sold_price()
        }
        self.assertEqual(prices[paid.pk], Decimal('130.00'))
        self.assertIsNone(prices[waiting.pk])

    def test_sold_artwork_shows_sold_and_its_final_price(self):
        make_paid_order(self.buyer)
        response = self.client.get('/')
        self.assertContains(response, 'Sold · €130')

    def test_sold_artwork_shows_an_outline_not_its_image(self):
        artwork = make_paid_order(self.buyer).auction.artwork
        response = self.client.get('/')
        self.assertNotContains(response, artwork.image.url)
        # The outline is drawn in the artwork's own proportions
        self.assertContains(response, 'class="drift-ghost"')
        self.assertContains(response, 'viewBox="0 0 80 60"')

    def test_ghost_still_links_to_the_artwork_page(self):
        artwork = make_paid_order(self.buyer).auction.artwork
        response = self.client.get('/')
        self.assertContains(
            response, f'href="{reverse("artworks:detail", args=[artwork.pk])}"'
        )

    def test_artwork_page_still_shows_the_image_once_sold(self):
        artwork = make_paid_order(self.buyer).auction.artwork
        response = self.client.get(
            reverse('artworks:detail', args=[artwork.pk])
        )
        self.assertContains(response, artwork.image.url)

    def test_artwork_awaiting_payment_is_not_a_ghost(self):
        artwork = make_won_order(self.buyer).auction.artwork
        response = self.client.get('/')
        self.assertContains(response, artwork.image.url)
        self.assertNotContains(response, 'drift-ghost')
        self.assertNotContains(response, 'Sold ·')

    def test_artwork_without_a_sale_shows_its_image(self):
        artwork = make_artwork(
            make_artist(), status=Artwork.Status.APPROVED
        )
        response = self.client.get('/')
        self.assertContains(response, artwork.image.url)
        self.assertNotContains(response, 'drift-ghost')


class ErrorPageTests(TestCase):
    """Custom error pages explain what happened and lead back home."""

    def test_unknown_address_shows_the_custom_404_page(self):
        response = self.client.get('/no-such-page/')
        self.assertEqual(response.status_code, 404)
        self.assertTemplateUsed(response, '404.html')
        self.assertContains(
            response, 'This page does not exist.', status_code=404
        )
        self.assertContains(
            response, '<a href="/">Back to the home page</a>',
            html=True, status_code=404,
        )

    def test_404_page_keeps_the_main_navigation(self):
        response = self.client.get('/no-such-page/')
        self.assertContains(
            response, '<nav aria-label="Main"', status_code=404
        )

    def test_500_page_leads_back_home_without_a_request(self):
        # Django renders 500.html without a request or context, so the
        # page must stand on its own
        html = render_to_string('500.html')
        self.assertIn('Something went wrong on our side.', html)
        self.assertInHTML('<a href="/">Back to the home page</a>', html)
