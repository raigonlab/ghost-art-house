"""Tests for the home app."""

from datetime import timedelta
from decimal import Decimal

from django.contrib.staticfiles import finders
from django.db import connection
from django.template.loader import render_to_string
from django.test import TestCase, override_settings
from django.test.utils import CaptureQueriesContext
from django.urls import reverse
from django.utils import timezone

from artworks.models import Artwork
from artworks.tests import (
    IN_MEMORY_STORAGE, PASSWORD, make_artist, make_artwork, make_image,
)
from auctions.tests import make_auction, make_buyer
from checkout.tests import make_paid_order, make_won_order


@override_settings(STORAGES=IN_MEMORY_STORAGE)
class StoryHeroTests(TestCase):
    """
    The page opens on a story in three full-screen steps, the studio's own
    photos: made (the artist at work), finished (the hand with the brush)
    and on your wall (a large work in a calm, sunlit living room). The bar
    under it names the work on sale whose auction ends first.
    """

    def setUp(self):
        self.artist = make_artist()

    def on_sale(self, title, days=7, room=True):
        artwork = make_artwork(
            self.artist, title=title, status=Artwork.Status.APPROVED
        )
        if room:
            artwork.room_image = make_image('room.png')
            artwork.save()
        make_auction(artwork, ends_at=timezone.now() + timedelta(days=days))
        return artwork

    def test_bar_names_the_work_that_ends_first(self):
        self.on_sale('Later', days=5)
        first = self.on_sale('Sooner', days=2, room=False)
        response = self.client.get('/')
        self.assertEqual(response.context['ending_first'], first)
        self.assertContains(response, 'Ending first:')

    def test_a_phone_gets_two_ways_in(self):
        # On a phone the bar keeps only two buttons: Live auctions first,
        # then Sell your work, which leads visitors to the For artists page
        self.on_sale('Ring')
        response = self.client.get('/')
        self.assertContains(
            response,
            '<a class="btn btn-light d-md-none" href="#explore">'
            'Live auctions</a>',
            html=True,
        )
        self.assertContains(
            response,
            '<a class="story-link d-md-none" href="/for-artists/">'
            'Sell your work</a>',
            html=True,
        )

    def test_a_phone_caption_keeps_to_title_and_data(self):
        # On a phone the artist's name steps out of the Drift's caption,
        # so it keeps to two lines; the work's own page names the artist
        self.on_sale('Ring')
        response = self.client.get('/')
        self.assertContains(
            response, '<span class="drift-artist d-none d-md-inline">'
        )

    def test_ending_first_and_artists_wait_for_a_wider_screen(self):
        self.on_sale('Ring')
        response = self.client.get('/')
        self.assertContains(response, 'class="story-shown d-none d-md-block"')
        self.assertContains(
            response, 'class="story-artists d-none d-md-block"'
        )

    def test_three_steps_each_with_its_picture(self):
        artwork = self.on_sale('Ring')
        response = self.client.get('/')
        self.assertContains(response, 'class="story-panel story-', count=3)
        for step in ('01 · Made', '02 · Finished', '03 · On your wall'):
            self.assertContains(response, step)
        # The studio's own photos: the artist at work, the hand finishing,
        # and a large work in a calm, sunlit living room
        self.assertContains(response, 'images/story-studio.jpg')
        self.assertContains(response, 'An artist at work at a long table')
        self.assertContains(response, 'images/story-hand.jpg')
        self.assertContains(response, 'A hand sweeps a broad brush')
        self.assertContains(response, 'images/story-room.jpg')
        self.assertContains(response, 'A large charcoal work of stacked')
        self.assertNotContains(response, artwork.room_image.url)
        # The room in two sizes: a phone loads the small one (#64)
        self.assertContains(response, 'images/story-room-1280.jpg 1280w')
        self.assertContains(response, 'images/story-room.jpg 2560w')

    def test_story_photos_come_as_webp_with_a_jpeg_fallback(self):
        # Browsers that read WebP take the lighter file; the rest keep
        # the JPEG in the img
        self.on_sale('Ring')
        response = self.client.get('/')
        self.assertContains(response, '<source type="image/webp"', count=3)
        for name in ('studio', 'hand'):
            self.assertContains(response, f'images/story-{name}.webp')
        self.assertContains(response, 'images/story-room-1280.webp 1280w')
        self.assertContains(response, 'images/story-room.webp 2560w')

    def test_headline_stays_one_main_heading(self):
        self.on_sale('Ring')
        response = self.client.get('/')
        self.assertContains(
            response,
            '<h1 id="story-heading">From the artist to your wall.</h1>',
            html=True,
        )
        self.assertContains(response, 'Finished by hand. Priced by you.')
        self.assertContains(response, 'Bid. Win. The artist ships it.')

    def test_says_plainly_what_the_site_is(self):
        # With or without a story, the first screen says what this is
        expected = 'Original art, sold at auction.'
        self.assertContains(self.client.get('/'), expected)
        self.on_sale('Ring')
        self.assertContains(self.client.get('/'), expected)

    def test_ways_in_are_always_there(self):
        response = self.client.get('/')
        self.assertContains(response, 'href="#explore"')
        self.assertContains(response, 'href="#how-it-works"')
        self.assertContains(response, f'href="{reverse("artworks:submit")}"')

    def test_story_is_told_even_with_nothing_on_sale(self):
        response = self.client.get('/')
        self.assertIsNone(response.context['ending_first'])
        self.assertContains(response, 'class="story-panel story-', count=3)
        self.assertNotContains(response, 'Ending first:')

    def test_header_lies_over_the_story_only_on_the_home_page(self):
        self.on_sale('Ring')
        self.assertContains(self.client.get('/'), 'site-header-over')
        self.assertNotContains(
            self.client.get(reverse('auctions:list')), 'site-header-over'
        )

    def test_header_lies_over_the_story_with_nothing_on_sale(self):
        self.assertContains(self.client.get('/'), 'site-header-over')

    def test_how_it_works_gives_the_facts(self):
        response = self.client.get('/')
        self.assertContains(response, 'id="how-it-works"')
        self.assertContains(response, '48 hours')
        self.assertContains(response, 'No buyer’s fee')

    def test_artworks_on_sale_stay_on_the_drift(self):
        self.on_sale('Ring')
        drift = [a.title for a in self.client.get('/').context['artworks']]
        self.assertEqual(drift, ['Ring'])


class HomePageTests(TestCase):
    """The home page is public and introduces the site."""

    def test_home_page_loads_without_login(self):
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'home/index.html')

    def test_home_page_has_one_main_heading(self):
        # The hero's sentence is the page's only main heading
        response = self.client.get('/')
        self.assertEqual(response.content.decode().count('<h1'), 1)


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

    def test_menu_button_is_two_lines_named_for_screen_readers(self):
        # Two fine lines that turn into a cross while the menu is open
        response = self.client.get('/')
        self.assertContains(
            response, '<span class="menu-icon" aria-hidden="true"></span>'
        )
        self.assertNotContains(response, 'navbar-toggler-icon')
        self.assertContains(response, 'aria-label="Menu"')

    def test_menu_offers_search_on_every_page(self):
        # A magnifier leads to the auctions search (#58), named for
        # screen readers; the word shows on a phone
        response = self.client.get('/')
        self.assertContains(
            response,
            'class="nav-link nav-search" href="/auctions/?search=1" '
            'aria-label="Search auctions"',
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
        # An approved work goes to auction: the wall shows only works in
        # a live auction
        artwork = make_artwork(self.artist, title=title)
        artwork.status = status
        artwork.save()
        if status == Artwork.Status.APPROVED:
            make_auction(artwork, ends_at=timezone.now() + timedelta(days=3))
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

    def test_landscape_artwork_takes_a_wider_place(self):
        for title, height, width in (('Wide', 70, 100), ('Tall', 100, 70)):
            artwork = make_artwork(
                self.artist, title=title, height_cm=height, width_cm=width,
                status=Artwork.Status.APPROVED,
            )
            make_auction(artwork, ends_at=timezone.now() + timedelta(days=3))
        response = self.client.get('/')
        # Only the wide one, and the tall one keeps the usual place
        self.assertContains(response, 'class="drift-item drift-wide"', 1)
        self.assertContains(response, 'class="drift-item"', 1)

    def test_artworks_not_public_are_left_out(self):
        self.add('Waiting', Artwork.Status.PENDING)
        self.add('Refused', Artwork.Status.REJECTED)
        response = self.client.get('/')
        self.assertNotContains(response, 'Waiting')
        self.assertNotContains(response, 'Refused')

    def test_shows_the_twenty_four_newest_artworks(self):
        titles = [f'Work {number}' for number in range(1, 26)]
        for title in titles:
            self.add(title)
        response = self.client.get('/')
        shown = [artwork.title for artwork in response.context['artworks']]
        # Newest first, and the oldest of the twenty-five is left out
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

    def test_sold_artwork_shows_its_own_image_as_decoration(self):
        artwork = make_paid_order(self.buyer).auction.artwork
        response = self.client.get('/')
        # The image stays whole; it is decorative, since the caption
        # already says "Sold" and names the link
        self.assertContains(
            response,
            '<a class="sold-picture" href="'
            f'{reverse("artworks:detail", args=[artwork.pk])}"'
            ' tabindex="-1" aria-hidden="true">'
            f'<img src="{artwork.image.url}" alt="" loading="lazy"></a>',
            html=True,
        )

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

    def test_artwork_page_says_sold_for_the_final_price(self):
        artwork = make_paid_order(self.buyer).auction.artwork
        response = self.client.get(
            reverse('artworks:detail', args=[artwork.pk])
        )
        self.assertContains(response, 'Sold for €130')
        self.assertNotContains(response, 'Not at auction right now.')

    def test_artwork_page_awaiting_payment_is_not_sold(self):
        artwork = make_won_order(self.buyer).auction.artwork
        response = self.client.get(
            reverse('artworks:detail', args=[artwork.pk])
        )
        self.assertNotContains(response, 'Sold for')

    def test_artwork_awaiting_payment_is_not_a_ghost(self):
        # Won but not yet paid: no longer for sale, not yet sold, so it
        # is neither on the wall nor under Recently sold
        artwork = make_won_order(self.buyer).auction.artwork
        response = self.client.get('/')
        self.assertNotIn(artwork, response.context['artworks'])
        self.assertNotContains(response, 'sold-picture')
        self.assertNotContains(response, 'Sold ·')

    def test_artwork_without_a_sale_shows_its_image(self):
        artwork = make_artwork(
            make_artist(), status=Artwork.Status.APPROVED
        )
        make_auction(artwork, ends_at=timezone.now() + timedelta(days=3))
        response = self.client.get('/')
        self.assertContains(response, artwork.image.url)
        self.assertNotContains(response, 'sold-picture')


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

    def test_error_pages_are_door_cards(self):
        response = self.client.get('/no-such-page/')
        self.assertContains(
            response, 'class="door error-page"', status_code=404
        )
        self.assertIn('class="door error-page"', render_to_string('500.html'))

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


@override_settings(STORAGES=IN_MEMORY_STORAGE)
class HomeAuctionCaptionTests(TestCase):
    """On the home page, an artwork at auction shows its current price and
    time left, always visible like its title."""

    def setUp(self):
        self.artist = make_artist()

    def at_auction(self, title='Low Tide'):
        artwork = make_artwork(
            self.artist, title=title, status=Artwork.Status.APPROVED
        )
        # An hour more than a week, so the page reliably reads '7 days'
        return make_auction(
            artwork, starting_price=Decimal('100.00'),
            ends_at=timezone.now() + timedelta(days=7, hours=1),
        )

    def test_shows_the_starting_price_and_time_left(self):
        self.at_auction()
        response = self.client.get('/')
        self.assertContains(response, '€100 · 7 days left')

    def test_caption_reads_in_two_lines(self):
        self.at_auction()
        response = self.client.get('/')
        self.assertContains(response, 'Artist</a></span>')
        self.assertContains(
            response,
            '<span class="drift-data"><span class="drift-keep">€100</span>'
            ' · <span class="drift-keep">7 days left</span></span>',
            html=True,
        )

    def test_shows_the_highest_bid_once_there_are_bids(self):
        auction = self.at_auction()
        auction.place_bid(make_buyer(), Decimal('180.00'))
        response = self.client.get('/')
        self.assertContains(response, '€180 · 7 days left')

    def test_artwork_not_at_auction_shows_no_price(self):
        make_artwork(self.artist, status=Artwork.Status.APPROVED)
        response = self.client.get('/')
        self.assertNotContains(response, 'days left')

    def test_queries_do_not_grow_with_the_number_of_artworks(self):
        # Prices come with the artworks, never one query per artwork
        for number in range(2):
            self.at_auction(f'Work {number}')
        with CaptureQueriesContext(connection) as few:
            self.client.get('/')
        for number in range(2, 6):
            self.at_auction(f'Work {number}')
        with CaptureQueriesContext(connection) as many:
            self.client.get('/')
        self.assertEqual(len(few), len(many))


class WayOnTests(TestCase):
    """Every page ends with a way on: the home page leads to all
    auctions, and a footer closes each page."""

    def test_home_page_leads_to_all_auctions(self):
        # The way on wears the shared pill, on the left edge (#56)
        response = self.client.get('/')
        self.assertContains(
            response,
            '<a class="section-button" href="/auctions/">See all auctions '
            '<span aria-hidden="true">→</span></a>',
            html=True,
        )

    def test_footer_closes_every_page_quietly(self):
        response = self.client.get('/auctions/')
        self.assertContains(response, '<footer class="site-footer">')
        self.assertNotContains(response, 'A student project')

    def test_footer_says_the_house_ships_worldwide(self):
        # A fact for collectors and artists alike (#61); Stripe is named
        # on the payment page, where it matters
        response = self.client.get('/auctions/')
        self.assertContains(response, "No buyer's fee · Shipped worldwide")
        self.assertNotContains(response, 'Payments by Stripe')

    def test_footer_offers_the_ways_in_by_group(self):
        response = self.client.get('/auctions/')
        self.assertContains(response, '<nav class="footer-links"')
        for heading in ('Explore', 'Account', 'House'):
            self.assertContains(response, f'<h2>{heading}</h2>', html=True)
        self.assertContains(response, f'href="{reverse("home:privacy")}"')

    def test_footer_offers_the_house_email(self):
        # One way to reach the house, on every page (#57)
        response = self.client.get('/auctions/')
        # The arrow and the hidden note say it opens the email app (#62).
        # The arrow is drawn, not the character, which an iPhone turns
        # into a coloured emoji
        self.assertContains(
            response,
            '<a class="footer-contact" href="mailto:create@raigonlab.com" '
            'title="create@raigonlab.com">Contact',
        )
        self.assertContains(response, 'class="contact-arrow"')
        self.assertContains(
            response,
            '<span class="visually-hidden"> (opens your email app)</span>',
        )
        self.assertNotContains(response, '↗')

    def test_footer_offers_one_way_to_sell(self):
        response = self.client.get('/auctions/')
        self.assertContains(response, 'class="footer-cta"', count=1)
        self.assertContains(
            response,
            f'<a class="footer-cta" href="{reverse("home:for_artists")}">'
            'Sell your work</a>',
            html=True,
        )

    def test_footer_offers_account_ways_by_state(self):
        anonymous = self.client.get('/auctions/')
        # Only the footer links to Create an account: the menu has one
        # Log in for both doors (#65)
        self.assertContains(
            anonymous, f'href="{reverse("accounts:register")}"', count=1
        )
        self.client.force_login(make_buyer())
        signed_in = self.client.get('/auctions/')
        self.assertNotContains(
            signed_in, f'href="{reverse("accounts:register")}"'
        )


class FooterSocialTests(TestCase):
    """The footer links to the house on Instagram and YouTube, each in a
    new tab and named for screen readers."""

    def test_social_links_open_in_a_new_tab_with_a_name(self):
        response = self.client.get('/auctions/')
        for name, url in (('Instagram', 'https://www.instagram.com/'),
                          ('YouTube', 'https://www.youtube.com/')):
            self.assertContains(response, f'href="{url}" target="_blank"')
            self.assertContains(
                response, f'aria-label="{name} (opens in a new tab)"'
            )


class PrivacyPageTests(TestCase):
    """The privacy page says plainly what the house keeps and which
    cookies it sets: only those the site needs, so no banner."""

    def test_privacy_page_is_public(self):
        response = self.client.get(reverse('home:privacy'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'home/privacy.html')

    def test_says_whom_to_write_to(self):
        response = self.client.get(reverse('home:privacy'))
        self.assertContains(
            response,
            '<a href="mailto:create@raigonlab.com">create@raigonlab.com</a>',
            html=True,
        )

    def test_names_each_cookie_and_why(self):
        response = self.client.get(reverse('home:privacy'))
        for name in ('sessionid', 'csrftoken', 'theme', 'view'):
            self.assertContains(response, f'<code>{name}</code>')
        self.assertContains(response, 'Four small cookies')
        self.assertContains(response, 'No tracking')

    def test_says_card_details_never_reach_the_house(self):
        response = self.client.get(reverse('home:privacy'))
        self.assertContains(response, 'Stripe')
        self.assertContains(response, 'never reach')


@override_settings(STORAGES=IN_MEMORY_STORAGE)
class GalleryWallTests(TestCase):
    """
    After the story, the collection hangs on a dark wall: a short title
    and count, How it works on request, the works in thin frames, a sold
    work as its own image, faded, and a light that crosses the room as
    the visitor scrolls.
    """

    def setUp(self):
        self.artist = make_artist()

    def on_sale(self, title):
        artwork = make_artwork(
            self.artist, title=title, status=Artwork.Status.APPROVED
        )
        make_auction(artwork, ends_at=timezone.now() + timedelta(days=3))
        return artwork

    def test_the_home_page_hangs_the_full_wall(self):
        # The full light here; the auctions list keeps it soft
        self.assertContains(self.client.get('/'), 'class="page-wall"')
        self.assertNotContains(self.client.get('/'), 'page-soft')

    def test_black_and_white_works_are_marked_to_soften(self):
        # Charcoal on white paper glares on the wall; the stylesheet
        # softens only these, never a work in colour
        ring = self.on_sale('Ring')
        ring.colour = Artwork.Colour.MONO
        ring.save()
        self.on_sale('Arch')
        response = self.client.get('/')
        self.assertContains(response, 'class="work-mono"', count=1)

    def test_collection_has_a_title_and_counts_the_works_on_auction(self):
        self.on_sale('Ring')
        self.on_sale('Arch')
        make_paid_order(make_buyer())
        response = self.client.get('/')
        self.assertContains(
            response,
            '<h2 id="collection-heading">Live auctions</h2>',
            html=True,
        )
        self.assertContains(response, '2 works open for bids')

    def test_sold_titles_are_never_in_italics(self):
        # One rule for every caption: titles in the plain content voice
        make_paid_order(make_buyer())
        self.assertNotContains(self.client.get('/'), '<em>')

    def test_one_work_on_auction_reads_in_the_singular(self):
        self.on_sale('Ring')
        self.assertContains(self.client.get('/'), '1 work open for bids')

    def test_how_it_works_opens_on_request(self):
        response = self.client.get('/')
        self.assertContains(
            response, '<details class="section-more" id="how-it-works">'
        )
        self.assertContains(
            response,
            '<summary>How it works <span class="section-toggle" '
            'aria-hidden="true">+</span></summary>',
            html=True,
        )

    def test_how_it_works_reads_as_three_numbered_steps(self):
        response = self.client.get('/')
        for number, title in (
            ('01', 'Curated originals'),
            ('02', 'Highest bid wins'),
            ('03', 'From the studio to you'),
        ):
            self.assertContains(
                response,
                f'<span class="step-number">{number}</span>'
                f'<strong>{title}</strong>',
            )

    def test_the_wall_shows_only_works_still_to_buy(self):
        ring = self.on_sale('Ring')
        sold = make_paid_order(make_buyer()).auction.artwork
        response = self.client.get('/')
        self.assertIn(ring, response.context['artworks'])
        self.assertNotIn(sold, response.context['artworks'])
        self.assertNotContains(response, 'drift-ghost')

    def test_the_wall_leaves_out_works_with_no_live_auction(self):
        # An auction that ended with no bids, or a work never auctioned,
        # has nothing to bid on: it waits off the wall until relisted
        ring = self.on_sale('Ring')
        ended = make_artwork(
            self.artist, title='Bloom', status=Artwork.Status.APPROVED
        )
        make_auction(ended, ends_at=timezone.now() - timedelta(days=1))
        waiting = make_artwork(
            self.artist, title='Arch', status=Artwork.Status.APPROVED
        )
        wall = self.client.get('/').context['artworks']
        self.assertIn(ring, wall)
        self.assertNotIn(ended, wall)
        self.assertNotIn(waiting, wall)

    def test_sold_works_gather_under_recently_sold(self):
        sold = make_paid_order(make_buyer()).auction.artwork
        response = self.client.get('/')
        self.assertEqual(list(response.context['recently_sold']), [sold])
        self.assertContains(
            response,
            '<h2 id="sold-heading">Recently sold</h2>',
            html=True,
        )
        self.assertContains(response, 'Sold · €130')

    def test_recently_sold_shows_four_at_most(self):
        buyer = make_buyer()
        for _ in range(5):
            make_paid_order(buyer)
        response = self.client.get('/')
        self.assertEqual(len(response.context['recently_sold']), 4)

    def test_no_sales_means_no_recently_sold(self):
        self.on_sale('Ring')
        self.assertNotContains(self.client.get('/'), 'Recently sold')

    def test_light_crosses_the_room_by_script(self):
        self.assertContains(self.client.get('/'), 'js/wall-light.js')

    def test_sun_through_leaves_lies_on_the_wall(self):
        # A layer of sunlight through leaves, behind the works; the
        # stylesheet shows it in White, where the sun is the room's light
        self.assertContains(
            self.client.get('/'), '<div class="wall-leaves"></div>'
        )
        self.assertIsNotNone(finders.find('images/wall-leaves.jpg'))

    def test_moonlight_through_leaves_has_its_own_image(self):
        # In Black the same layer shows light through leaves at night
        self.assertIsNotNone(finders.find('images/wall-leaves-night.jpg'))


@override_settings(STORAGES=IN_MEMORY_STORAGE)
class ArtistLinkTests(TestCase):
    """The artist's name in a caption leads to the artist's portfolio."""

    def test_caption_links_the_artist_to_their_portfolio(self):
        artist = make_artist().artist_profile
        artwork = make_artwork(artist.user, status=Artwork.Status.APPROVED)
        make_auction(artwork, ends_at=timezone.now() + timedelta(days=3))
        response = self.client.get('/')
        portfolio = reverse('accounts:artist', args=[artist.pk])
        self.assertContains(
            response, f'by <a href="{portfolio}">{artist.display_name}</a>'
        )

    def test_story_links_the_artist_to_their_portfolio(self):
        artist = make_artist().artist_profile
        artwork = make_artwork(artist.user, status=Artwork.Status.APPROVED)
        artwork.room_image = make_image('room.png')
        artwork.save()
        make_auction(artwork, ends_at=timezone.now() + timedelta(days=3))
        response = self.client.get('/')
        portfolio = reverse('accounts:artist', args=[artist.pk])
        self.assertContains(
            response, f'by <a href="{portfolio}">{artist.display_name}</a>',
            count=2,
        )


class ThemeTests(TestCase):
    """
    The visitor chooses Black or White for the whole site. Black is the
    default. The choice is kept in a cookie, so the server draws every
    page in the right colours from the start, with or without JavaScript.
    """

    def test_site_opens_in_black(self):
        response = self.client.get(reverse('auctions:list'))
        self.assertContains(response, 'data-theme="black"')
        self.assertContains(response, 'data-bs-theme="dark"')

    def test_chosen_theme_is_remembered(self):
        self.client.cookies['theme'] = 'white'
        response = self.client.get(reverse('auctions:list'))
        self.assertContains(response, 'data-theme="white"')
        self.assertContains(response, 'data-bs-theme="light"')

    def test_unknown_theme_in_the_cookie_falls_back_to_black(self):
        self.client.cookies['theme'] = 'pink'
        response = self.client.get('/')
        self.assertContains(response, 'data-theme="black"')

    def test_choosing_a_theme_keeps_it_and_returns_to_the_page(self):
        response = self.client.post(
            reverse('home:theme'), {'theme': 'white', 'next': '/auctions/'}
        )
        self.assertRedirects(
            response, '/auctions/', fetch_redirect_response=False
        )
        self.assertEqual(response.cookies['theme'].value, 'white')

    def test_theme_changes_only_by_post(self):
        response = self.client.get(reverse('home:theme'))
        self.assertEqual(response.status_code, 405)

    def test_unknown_choice_changes_nothing(self):
        response = self.client.post(reverse('home:theme'), {'theme': 'pink'})
        self.assertNotIn('theme', response.cookies)

    def test_never_returns_to_another_site(self):
        response = self.client.post(
            reverse('home:theme'),
            {'theme': 'white', 'next': 'https://example.com/'},
        )
        self.assertRedirects(response, '/', fetch_redirect_response=False)

    def test_switch_marks_the_theme_in_use(self):
        response = self.client.get('/')
        self.assertContains(
            response,
            '<button type="submit" name="theme" value="black" '
            'aria-pressed="true">Dark</button>',
            html=True,
        )
        self.assertContains(
            response,
            '<button type="submit" name="theme" value="white" '
            'aria-pressed="false">Light</button>',
            html=True,
        )

    def test_theme_is_chosen_in_the_menu_not_the_footer(self):
        # A small half-filled circle in the menu opens Theme: Dark, Light
        response = self.client.get('/')
        content = response.content.decode()
        menu = content[content.index('id="main-menu"'):content.index('</nav>')]
        footer = content[content.index('<footer'):]
        self.assertIn('<summary class="nav-link nav-theme"', menu)
        self.assertIn('aria-label="Theme"', menu)
        self.assertIn('class="theme-switch"', menu)
        self.assertNotIn('theme-switch', footer)


@override_settings(STORAGES=IN_MEMORY_STORAGE)
class ForArtistsTests(TestCase):
    """
    A page that speaks to artists: why sell here, how a sale works from
    their side, and proof that works sell, drawn from the real data.
    """

    def setUp(self):
        self.url = reverse('home:for_artists')

    def test_page_speaks_to_artists(self):
        response = self.client.get(self.url)
        self.assertTemplateUsed(response, 'home/for_artists.html')
        self.assertContains(
            response,
            '<h1>Sell your work at auction. No gallery in between.</h1>',
            html=True,
        )

    def test_states_the_terms_honestly(self):
        response = self.client.get(self.url)
        self.assertContains(response, '5% of the final price, never more.')
        self.assertNotContains(response, 'None. The full price is yours.')
        self.assertContains(response, 'within 48 hours')

    def test_shows_works_already_sold_as_ghosts(self):
        make_paid_order(make_buyer())
        response = self.client.get(self.url)
        self.assertContains(response, 'Already sold here')
        self.assertContains(response, 'Low Tide')
        self.assertContains(response, 'Sold · €130')
        self.assertContains(response, 'class="sold-picture"')
        self.assertNotContains(response, 'particles')

    def test_no_sales_means_no_sold_section(self):
        response = self.client.get(self.url)
        self.assertNotContains(response, 'Already sold here')

    def test_lists_artists_with_their_public_works(self):
        rai = make_artist('rai')
        make_artwork(rai, title='Ring', status=Artwork.Status.APPROVED)
        make_artwork(rai, title='Arch', status=Artwork.Status.APPROVED)
        make_artwork(rai, title='Bust')
        make_artwork(make_artist('edna'), title='Heat')
        rai.artist_profile.bio = 'Charcoal drawings on cotton paper.'
        rai.artist_profile.save()
        response = self.client.get(self.url)
        portfolio = reverse('accounts:artist', args=[rai.artist_profile.pk])
        self.assertContains(response, f'href="{portfolio}"')
        self.assertContains(response, 'class="artist-tile"')
        self.assertContains(response, 'Ships from Portugal')
        self.assertContains(response, '2 works')
        self.assertContains(response, 'Charcoal drawings on cotton paper.')
        self.assertNotContains(response, 'Edna')

    def test_artist_tile_shows_the_portrait_when_there_is_one(self):
        # The circle stands for the artist: their portrait if they added
        # one, otherwise one of their works
        rai = make_artist('rai')
        work = make_artwork(rai, title='Ring', status=Artwork.Status.APPROVED)
        response = self.client.get(self.url)
        self.assertContains(response, work.image.url)
        rai.artist_profile.portrait = make_image('rai.jpg')
        rai.artist_profile.save()
        response = self.client.get(self.url)
        self.assertContains(response, rai.artist_profile.portrait.url)

    def test_the_hero_waits_for_a_work_on_a_plinth(self):
        response = self.client.get(self.url)
        self.assertContains(response, 'images/plinth.jpg')
        self.assertContains(
            response, 'This place is waiting for your work.'
        )
        self.assertNotContains(response, 'charcoal')

    def test_a_sale_reads_as_four_numbered_steps(self):
        # The same numbered steps as the home page, with no icons
        response = self.client.get(self.url)
        for number, title in (
            ('01', 'Hang it'),
            ('02', 'The curator looks'),
            ('03', 'Collectors bid'),
            ('04', 'It leaves the studio'),
        ):
            self.assertContains(
                response,
                f'<span class="step-number">{number}</span>'
                f'<strong>{title}</strong>',
            )
        self.assertNotContains(response, 'step-icon')

    def test_faq_opens_under_the_steps(self):
        # The steps come first and always show; under them a FAQ button
        # opens the questions, each a line of its own that opens its
        # answer, with no numbers, so they never read as more steps (#70)
        response = self.client.get(self.url)
        content = response.content.decode()
        self.assertLess(
            content.index('class="steps steps-four artists-steps"'),
            content.index('<details class="faq">'),
        )
        self.assertContains(
            response,
            '<summary>FAQ <span class="section-toggle" '
            'aria-hidden="true">+</span></summary>',
            html=True,
        )
        self.assertContains(
            response, '<summary>What does it cost?</summary>', html=True
        )
        self.assertContains(response, '<details class="faq-item">', count=4)
        self.assertNotContains(response, 'Questions <span')

    def test_the_room_lies_behind_the_page(self):
        # The same light and leaves as the home page
        response = self.client.get(self.url)
        self.assertContains(response, '<div class="wall-light"')
        self.assertContains(response, 'js/wall-light.js')

    def test_start_selling_leads_to_submitting_a_work(self):
        response = self.client.get(self.url)
        self.assertContains(
            response, f'href="{reverse("artworks:submit")}"', count=2
        )

    def test_sell_in_the_menu_leads_here_for_visitors_and_buyers(self):
        sell = f'<a class="nav-link" href="{self.url}">Sell</a>'
        self.assertContains(self.client.get('/'), sell, html=True)
        self.client.force_login(make_buyer())
        self.assertContains(self.client.get('/'), sell, html=True)

    def test_sell_marks_this_page_as_current(self):
        response = self.client.get(self.url)
        self.assertContains(
            response,
            f'<a class="nav-link" href="{self.url}" aria-current="page">'
            'Sell</a>',
            html=True,
        )


class QuietMessagesTests(TestCase):
    """Messages float under the menu; good news leaves after ten seconds,
    while errors stay until the visitor closes them."""

    def test_good_news_leaves_after_ten_seconds(self):
        make_buyer()
        response = self.client.post(
            reverse('accounts:login'),
            {'username': 'buyer', 'password': PASSWORD},
            follow=True,
        )
        self.assertContains(response, 'You are logged in.')
        self.assertContains(response, 'data-dismiss-after="10"')

    def test_messages_script_is_loaded(self):
        response = self.client.get(reverse('home:index'))
        self.assertContains(response, 'js/messages.js')
