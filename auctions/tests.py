"""Tests for the auctions app: starting, browsing, viewing and bidding,
and how editing or deleting an artwork affects its auctions."""

from datetime import timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.db import IntegrityError, connection, transaction
from django.db.models import ProtectedError
from django.test import TestCase, override_settings
from django.test.utils import CaptureQueriesContext
from django.urls import reverse
from django.utils import dateformat, timezone

from artworks.models import Artwork
from artworks.tests import (
    IN_MEMORY_STORAGE, PASSWORD, edit_details, make_artist, make_artwork,
)

from .models import Auction, Bid
from .templatetags.auction_tags import time_left, time_left_short

User = get_user_model()


def make_auction(artwork, **changes):
    """Save and return a live auction for the artwork, ending in a week."""
    details = {
        'starting_price': Decimal('100.00'),
        'ends_at': timezone.now() + timedelta(days=7),
    }
    details.update(changes)
    return Auction.objects.create(artwork=artwork, **details)


@override_settings(STORAGES=IN_MEMORY_STORAGE)
class AuctionModelTests(TestCase):
    """The auction model keeps its own data valid (#20)."""

    def setUp(self):
        self.artist = make_artist()
        self.artwork = make_artwork(
            self.artist, status=Artwork.Status.APPROVED
        )

    def test_new_auction_is_live_and_starts_now(self):
        before = timezone.now()
        auction = make_auction(self.artwork)
        self.assertEqual(auction.status, Auction.Status.LIVE)
        self.assertGreaterEqual(auction.starts_at, before)

    def test_auction_reads_as_its_artwork(self):
        auction = make_auction(self.artwork)
        self.assertEqual(str(auction), 'Auction of Low Tide')

    def test_starting_price_below_one_euro_is_refused(self):
        auction = Auction(
            artwork=self.artwork,
            starting_price=Decimal('0.50'),
            ends_at=timezone.now() + timedelta(days=7),
        )
        with self.assertRaises(ValidationError) as error:
            auction.full_clean()
        self.assertIn('starting_price', error.exception.message_dict)

    def test_artwork_not_approved_cannot_be_auctioned(self):
        pending = make_artwork(self.artist, title='Unseen')
        auction = Auction(
            artwork=pending,
            starting_price=Decimal('100.00'),
            ends_at=timezone.now() + timedelta(days=7),
        )
        with self.assertRaises(ValidationError):
            auction.full_clean()

    def test_end_must_be_after_the_start(self):
        auction = Auction(
            artwork=self.artwork,
            starting_price=Decimal('100.00'),
            ends_at=timezone.now() - timedelta(minutes=1),
        )
        with self.assertRaises(ValidationError) as error:
            auction.full_clean()
        self.assertIn('ends_at', error.exception.message_dict)

    def test_second_live_auction_is_refused_by_validation(self):
        make_auction(self.artwork)
        second = Auction(
            artwork=self.artwork,
            starting_price=Decimal('100.00'),
            ends_at=timezone.now() + timedelta(days=7),
        )
        with self.assertRaises(ValidationError):
            second.full_clean()

    def test_second_live_auction_is_refused_by_the_database(self):
        make_auction(self.artwork)
        with self.assertRaises(IntegrityError), transaction.atomic():
            make_auction(self.artwork)

    def test_ended_auction_allows_a_new_one(self):
        make_auction(self.artwork, status=Auction.Status.ENDED)
        second = Auction(
            artwork=self.artwork,
            starting_price=Decimal('100.00'),
            ends_at=timezone.now() + timedelta(days=7),
        )
        second.full_clean()

    def test_artwork_with_an_auction_cannot_be_deleted(self):
        make_auction(self.artwork)
        with self.assertRaises(ProtectedError):
            self.artwork.delete()

    def test_only_approved_artwork_without_live_auction_can_be_auctioned(self):
        self.assertTrue(self.artwork.can_be_auctioned())
        make_auction(self.artwork)
        self.assertFalse(self.artwork.can_be_auctioned())
        pending = make_artwork(self.artist, title='Unseen')
        self.assertFalse(pending.can_be_auctioned())


@override_settings(STORAGES=IN_MEMORY_STORAGE)
class StartAuctionTests(TestCase):
    """An artist starts an auction for their own approved artwork (#20)."""

    def setUp(self):
        self.artist = make_artist()
        self.artwork = make_artwork(
            self.artist, status=Artwork.Status.APPROVED
        )
        self.url = reverse('auctions:start', args=[self.artwork.pk])

    def test_visitor_is_sent_to_log_in(self):
        response = self.client.get(self.url)
        self.assertRedirects(
            response, f'{reverse("accounts:login")}?next={self.url}'
        )

    def test_page_is_a_card_with_the_work(self):
        self.client.login(username='artist', password=PASSWORD)
        response = self.client.get(self.url)
        self.assertContains(response, 'class="door receipt"')

    def test_user_without_profile_is_sent_to_become_an_artist(self):
        User.objects.create_user(username='buyer', password=PASSWORD)
        self.client.login(username='buyer', password=PASSWORD)
        response = self.client.get(self.url)
        self.assertRedirects(response, reverse('accounts:become_artist'))

    def test_another_artists_artwork_is_not_found(self):
        make_artist('other')
        self.client.login(username='other', password=PASSWORD)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 404)

    def test_form_offers_fixed_durations(self):
        self.client.login(username='artist', password=PASSWORD)
        response = self.client.get(self.url)
        self.assertContains(response, 'Low Tide')
        for days in (3, 5, 7, 10, 14):
            self.assertContains(response, f'<option value="{days}"')

    def test_valid_auction_starts_and_ends_after_the_chosen_days(self):
        self.client.login(username='artist', password=PASSWORD)
        before = timezone.now()
        response = self.client.post(
            self.url, {'starting_price': '120.00', 'duration_days': '7'},
            follow=True,
        )
        auction = Auction.objects.get(artwork=self.artwork)
        self.assertEqual(auction.status, Auction.Status.LIVE)
        self.assertEqual(auction.starting_price, Decimal('120.00'))
        self.assertGreaterEqual(auction.ends_at, before + timedelta(days=7))
        self.assertLess(
            auction.ends_at, timezone.now() + timedelta(days=7, minutes=1)
        )
        self.assertRedirects(
            response, reverse('artworks:detail', args=[self.artwork.pk])
        )
        self.assertContains(response, 'Your auction is live.')

    def test_starting_price_of_zero_shows_an_error(self):
        self.client.login(username='artist', password=PASSWORD)
        response = self.client.post(
            self.url, {'starting_price': '0', 'duration_days': '7'}
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Auction.objects.exists())

    def test_duration_outside_the_list_is_refused(self):
        self.client.login(username='artist', password=PASSWORD)
        response = self.client.post(
            self.url, {'starting_price': '120.00', 'duration_days': '2'}
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Auction.objects.exists())

    def test_pending_artwork_is_refused_with_a_message(self):
        pending = make_artwork(self.artist, title='Unseen')
        self.client.login(username='artist', password=PASSWORD)
        response = self.client.get(
            reverse('auctions:start', args=[pending.pk]), follow=True
        )
        self.assertRedirects(response, reverse('artworks:mine'))
        self.assertContains(response, 'cannot be auctioned right now')
        # An error stays until the artist closes it
        self.assertNotContains(response, 'data-dismiss-after')

    def test_artwork_already_live_is_refused(self):
        make_auction(self.artwork)
        self.client.login(username='artist', password=PASSWORD)
        response = self.client.post(
            self.url, {'starting_price': '120.00', 'duration_days': '7'},
            follow=True,
        )
        self.assertRedirects(response, reverse('artworks:mine'))
        self.assertEqual(Auction.objects.count(), 1)

    def test_my_artworks_offers_start_auction_only_when_possible(self):
        pending = make_artwork(self.artist, title='Unseen')
        self.client.login(username='artist', password=PASSWORD)
        response = self.client.get(reverse('artworks:mine'))
        self.assertContains(response, f'href="{self.url}"')
        self.assertNotContains(
            response, reverse('auctions:start', args=[pending.pk])
        )
        make_auction(self.artwork)
        response = self.client.get(reverse('artworks:mine'))
        self.assertNotContains(response, f'href="{self.url}"')


@override_settings(STORAGES=IN_MEMORY_STORAGE)
class AuctionListTests(TestCase):
    """Visitors browse the live auctions in a Grid (#8)."""

    def setUp(self):
        self.url = reverse('auctions:list')
        self.artist = make_artist()
        self.artwork = make_artwork(
            self.artist, status=Artwork.Status.APPROVED
        )

    def test_list_is_public(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'auctions/auction_list.html')

    def test_works_hang_on_the_drift(self):
        # The auctions hang like Live auctions on the home page (#59)
        make_auction(self.artwork, starting_price=Decimal('120.00'))
        response = self.client.get(self.url)
        self.assertTemplateUsed(response, 'includes/drift_item.html')
        self.assertContains(response, '<ul class="drift"')
        self.assertNotContains(response, 'class="auction-grid"')

    def test_drift_pictures_keep_their_place_and_size(self):
        # The work's own size in cm reserves its shape before the image
        # arrives, and a phone loads the smaller of two files
        make_auction(self.artwork)
        response = self.client.get(self.url)
        content = response.content.decode()
        self.assertIn(
            f'width="{self.artwork.width_cm}" '
            f'height="{self.artwork.height_cm}"', content
        )
        self.assertIn(' 400w, ', content)
        self.assertIn(' 800w"', content)
        self.assertIn('sizes="(max-width: 767.98px) 45vw, 15rem"', content)

    def test_grid_is_one_choice_away(self):
        # The visitor may switch to the Grid (#60, V7), kept in a cookie
        make_auction(self.artwork)
        response = self.client.get(self.url, {'view': 'grid'})
        self.assertContains(response, 'class="auction-grid"')
        self.assertNotContains(response, '<ul class="drift"')
        self.assertEqual(response.cookies['view'].value, 'grid')

    def test_the_choice_is_remembered(self):
        make_auction(self.artwork)
        self.client.cookies['view'] = 'grid'
        response = self.client.get(self.url)
        self.assertContains(response, 'class="auction-grid"')

    def test_an_unknown_view_keeps_the_drift(self):
        make_auction(self.artwork)
        response = self.client.get(self.url, {'view': 'carousel'})
        self.assertContains(response, '<ul class="drift"')
        self.assertNotIn('view', response.cookies)

    def test_switch_marks_the_current_view_and_keeps_the_filters(self):
        make_auction(self.artwork)
        response = self.client.get(self.url, {'q': 'tide'})
        self.assertContains(
            response,
            '<a class="view-option" href="?q=tide&amp;view=drift" '
            'aria-current="true">',
        )
        self.assertContains(
            response,
            '<a class="view-option" href="?q=tide&amp;view=grid">',
        )

    def test_search_from_the_menu_opens_the_search(self):
        # The menu's magnifier opens the panel, the cursor in the words
        response = self.client.get(self.url, {'search': '1'})
        self.assertContains(
            response, '<details class="section-more auction-more" open>'
        )
        self.assertContains(response, 'autofocus')

    def test_list_alone_keeps_the_search_folded(self):
        response = self.client.get(self.url)
        self.assertNotContains(response, 'auction-more" open')
        self.assertNotContains(response, 'autofocus')

    def test_live_auction_shows_title_price_and_time_left(self):
        make_auction(self.artwork, starting_price=Decimal('120.00'))
        response = self.client.get(self.url)
        self.assertContains(response, 'Low Tide')
        self.assertContains(response, '€120')
        self.assertContains(response, 'days left')

    def test_caption_reads_in_two_lines(self):
        make_auction(
            self.artwork, starting_price=Decimal('120.00'),
            ends_at=timezone.now() + timedelta(days=7, hours=1),
        )
        response = self.client.get(self.url)
        self.assertContains(response, '>Artist</a>')
        self.assertContains(
            response,
            '<span class="drift-data"><span class="drift-keep">€120</span>'
            ' · <span class="drift-keep">7 days left</span></span>',
            html=True,
        )

    def test_each_auction_links_to_its_artwork(self):
        make_auction(self.artwork)
        response = self.client.get(self.url)
        self.assertContains(
            response,
            f'href="{reverse("artworks:detail", args=[self.artwork.pk])}"',
        )

    def test_ended_and_cancelled_auctions_are_not_listed(self):
        make_auction(self.artwork, status=Auction.Status.ENDED)
        make_auction(self.artwork, status=Auction.Status.CANCELLED)
        response = self.client.get(self.url)
        self.assertNotContains(response, 'Low Tide')

    def test_auction_past_its_end_is_not_listed(self):
        auction = make_auction(self.artwork)
        Auction.objects.filter(pk=auction.pk).update(
            ends_at=timezone.now() - timedelta(minutes=1)
        )
        response = self.client.get(self.url)
        self.assertNotContains(response, 'Low Tide')

    def test_deactivated_artists_auction_is_not_listed(self):
        make_auction(self.artwork)
        self.artist.is_active = False
        self.artist.save()
        response = self.client.get(self.url)
        self.assertNotContains(response, 'Low Tide')

    def test_list_hangs_in_the_soft_room(self):
        # The same room as the home page, its light kept low, so many
        # works side by side stay the brightest thing on the page
        response = self.client.get(self.url)
        self.assertContains(response, 'class="page-wall page-soft"')
        self.assertContains(response, 'class="wall-leaves"')
        self.assertContains(response, 'js/wall-light.js')

    def test_black_and_white_works_are_marked_to_soften(self):
        self.artwork.colour = Artwork.Colour.MONO
        self.artwork.save()
        make_auction(self.artwork)
        response = self.client.get(self.url)
        self.assertContains(response, 'class="work-mono"', count=1)

    def test_empty_list_shows_a_clear_message(self):
        response = self.client.get(self.url)
        self.assertContains(response, 'No live auctions right now.')

    def test_menu_links_to_auctions_and_marks_it(self):
        response = self.client.get(self.url)
        self.assertContains(
            response,
            f'<a class="nav-link" href="{self.url}" aria-current="page">'
            'Auctions</a>',
            html=True,
        )


@override_settings(STORAGES=IN_MEMORY_STORAGE)
class AuctionSearchTests(TestCase):
    """
    Buyers search the live auctions by keyword and filter them by style,
    colour and mood. The rule lives in the model's queryset; the view
    only reads and checks the request.
    """

    def setUp(self):
        self.url = reverse('auctions:list')
        tide = make_artwork(
            make_artist('marta'), status=Artwork.Status.APPROVED,
            title='Low Tide', medium='Oil on canvas',
            style='abstract', colour='cool', mood='calm',
        )
        heron = make_artwork(
            make_artist('rai'), status=Artwork.Status.APPROVED,
            title='Grey Bird', medium='Ink on paper',
            description='A heron drawn in quick, broken lines.',
            style='line', colour='mono', mood='contemplative',
        )
        self.tide = make_auction(tide)
        self.heron = make_auction(heron)

    def titles(self, **query):
        response = self.client.get(self.url, query)
        return {a.artwork.title for a in response.context['auctions']}

    def test_queryset_searches_title_artist_medium_and_description(self):
        live = Auction.objects.live()
        self.assertEqual(list(live.search('tide')), [self.tide])
        self.assertEqual(list(live.search('Rai')), [self.heron])
        self.assertEqual(list(live.search('ink')), [self.heron])
        self.assertEqual(list(live.search('HERON')), [self.heron])

    def test_search_matches_the_start_of_words(self):
        # "rai" finds the artist Rai, never the inside of "portrait"
        make_auction(make_artwork(
            make_artist('edna'), status=Artwork.Status.APPROVED,
            title='Blue Portrait',
        ))
        self.assertEqual(self.titles(q='rai'), {'Grey Bird'})
        self.assertEqual(self.titles(q='port'), {'Blue Portrait'})

    def test_search_by_keyword(self):
        self.assertEqual(self.titles(q='heron'), {'Grey Bird'})

    def test_empty_search_shows_every_auction(self):
        self.assertEqual(self.titles(q='  '), {'Low Tide', 'Grey Bird'})

    def test_filter_by_style_colour_or_mood(self):
        self.assertEqual(self.titles(style='line'), {'Grey Bird'})
        self.assertEqual(self.titles(colour='cool'), {'Low Tide'})
        self.assertEqual(self.titles(mood='contemplative'), {'Grey Bird'})

    def test_filters_and_search_combine(self):
        self.assertEqual(self.titles(q='rai', colour='cool'), set())
        self.assertEqual(
            self.titles(q='rai', colour='mono', mood='contemplative'),
            {'Grey Bird'},
        )

    def test_a_value_outside_the_lists_is_ignored(self):
        response = self.client.get(self.url, {'style': 'baroque'})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.context['auctions']), 2)

    def test_no_match_says_so_and_offers_to_clear(self):
        response = self.client.get(self.url, {'q': 'volcano'})
        self.assertContains(response, 'No live auctions match your search.')
        self.assertContains(response, f'href="{self.url}"')

    def test_filter_form_keeps_the_choices(self):
        response = self.client.get(self.url, {'q': 'bird', 'mood': 'calm'})
        self.assertContains(response, 'value="bird"')
        self.assertContains(
            response, '<option value="calm" selected>Calm</option>',
            html=True,
        )

    def test_queryset_filters_by_shape(self):
        # Low Tide and Grey Bird are 60 high and 80 wide: horizontal
        tall = make_auction(make_artwork(
            make_artist('edna'), status=Artwork.Status.APPROVED,
            title='Tall Door', height_cm=120, width_cm=40,
        ))
        even = make_auction(make_artwork(
            make_artist('ines'), status=Artwork.Status.APPROVED,
            title='Even Square', height_cm=50, width_cm=50,
        ))
        live = Auction.objects.live()
        self.assertEqual(list(live.shaped('vertical')), [tall])
        self.assertEqual(list(live.shaped('square')), [even])
        self.assertEqual(
            set(live.shaped('horizontal')), {self.tide, self.heron}
        )
        self.assertEqual(live.shaped('').count(), 4)

    def test_filter_by_shape(self):
        make_auction(make_artwork(
            make_artist('edna'), status=Artwork.Status.APPROVED,
            title='Tall Door', height_cm=120, width_cm=40,
        ))
        self.assertEqual(self.titles(shape='vertical'), {'Tall Door'})
        self.assertEqual(
            self.titles(shape='horizontal'), {'Low Tide', 'Grey Bird'}
        )

    def test_filters_fold_behind_one_button(self):
        # Closed until asked for, so the works come first
        response = self.client.get(self.url)
        self.assertContains(
            response, '<details class="section-more auction-more">'
        )
        self.assertContains(response, 'Filter')

    def test_filters_stay_open_while_they_narrow_the_list(self):
        # Open, so the visitor sees what narrows the list and can change it
        response = self.client.get(self.url, {'shape': 'horizontal'})
        self.assertContains(
            response, '<details class="section-more auction-more" open>'
        )

    def test_count_says_how_many_are_live_or_match(self):
        response = self.client.get(self.url)
        self.assertContains(
            response, '<p class="section-count">2 live auctions</p>',
            html=True,
        )
        response = self.client.get(self.url, {'q': 'heron'})
        self.assertContains(
            response, '<p class="section-count">1 matches your search</p>',
            html=True,
        )

    def test_search_lives_on_the_auctions_page_only(self):
        # The header stays quiet: searching is done where the results are
        home = self.client.get(reverse('home:index'))
        self.assertNotContains(home, 'role="search"')
        auctions = self.client.get(self.url)
        self.assertContains(auctions, 'role="search"', count=1)
        self.assertContains(auctions, 'name="q"', count=1)


class TimeLeftTests(TestCase):
    """Time left reads as calm text, never a raw date (#8)."""

    def setUp(self):
        # A fixed moment: Thursday 10 December 2026, 12:00 UTC
        self.now = timezone.make_aware(timezone.datetime(2026, 12, 10, 12))

    def read(self, **delta):
        return time_left(self.now + timedelta(**delta), now=self.now)

    def test_days_left_with_the_end(self):
        self.assertEqual(
            self.read(days=4, hours=8, minutes=1),
            '4 days left · ends Mon 14 Dec, 20:01',
        )

    def test_one_day_is_singular(self):
        self.assertEqual(
            self.read(days=1, hours=2), '1 day left · ends Fri 11 Dec, 14:00'
        )

    def test_hours_left_on_the_last_day(self):
        self.assertEqual(
            self.read(hours=5, minutes=30), '5 hours left · ends 17:30'
        )

    def test_minutes_left_in_the_last_hour(self):
        self.assertEqual(
            self.read(minutes=12), '12 minutes left · ends 12:12'
        )

    def test_ended(self):
        self.assertEqual(self.read(minutes=-1), 'Ended')


class TimeLeftShortTests(TestCase):
    """In captions, time left is only the count, so a caption keeps to two
    lines; the artwork page still states the end."""

    def setUp(self):
        self.now = timezone.make_aware(timezone.datetime(2026, 12, 10, 12))

    def read(self, **delta):
        return time_left_short(self.now + timedelta(**delta), now=self.now)

    def test_days_left(self):
        self.assertEqual(self.read(days=4, hours=8), '4 days left')

    def test_hours_left(self):
        self.assertEqual(self.read(hours=5, minutes=30), '5 hours left')

    def test_minutes_left(self):
        self.assertEqual(self.read(minutes=12), '12 minutes left')

    def test_ended(self):
        self.assertEqual(self.read(minutes=-1), 'Ended')


@override_settings(STORAGES=IN_MEMORY_STORAGE)
class ArtworkAuctionPanelTests(TestCase):
    """The artwork page shows the price, bids and time left (#9)."""

    def setUp(self):
        self.artist = make_artist()
        self.artwork = make_artwork(
            self.artist, status=Artwork.Status.APPROVED
        )
        self.url = reverse('artworks:detail', args=[self.artwork.pk])

    def test_live_auction_shows_price_bids_and_time_left(self):
        make_auction(self.artwork, starting_price=Decimal('120.00'))
        response = self.client.get(self.url)
        self.assertContains(response, 'Starting price')
        self.assertContains(response, '€120')
        self.assertContains(response, 'No bids yet')
        self.assertContains(response, 'days left')

    def test_time_left_carries_the_end_time_held_on_the_server(self):
        auction = make_auction(self.artwork)
        response = self.client.get(self.url)
        ends_at = dateformat.format(auction.ends_at, r'Y-m-d\TH:i:sO')
        self.assertContains(response, f'datetime="{ends_at}"')

    def test_visitor_is_asked_to_log_in_to_bid(self):
        make_auction(self.artwork)
        response = self.client.get(self.url)
        self.assertContains(
            response,
            f'href="{reverse("accounts:login")}?next={self.url}"',
        )
        self.assertContains(response, 'Log in to bid')

    def test_logged_in_user_is_not_asked_to_log_in(self):
        make_auction(self.artwork)
        User.objects.create_user(username='buyer', password=PASSWORD)
        self.client.login(username='buyer', password=PASSWORD)
        response = self.client.get(self.url)
        self.assertNotContains(response, 'Log in to bid')

    def test_artwork_without_live_auction_says_so(self):
        response = self.client.get(self.url)
        self.assertContains(response, 'Not at auction right now.')
        self.assertNotContains(response, 'Starting price')

    def test_ended_or_expired_auction_is_not_shown_as_live(self):
        auction = make_auction(self.artwork)
        Auction.objects.filter(pk=auction.pk).update(
            ends_at=timezone.now() - timedelta(minutes=1)
        )
        response = self.client.get(self.url)
        self.assertContains(response, 'Not at auction right now.')
        self.assertNotContains(response, 'Log in to bid')


def make_buyer(username='buyer'):
    """Return a user without an artist profile, who can bid."""
    return User.objects.create_user(username=username, password=PASSWORD)


@override_settings(STORAGES=IN_MEMORY_STORAGE)
class BidRulesTests(TestCase):
    """The auction model accepts only valid bids, one at a time (#26)."""

    def setUp(self):
        self.artist = make_artist()
        self.artwork = make_artwork(
            self.artist, status=Artwork.Status.APPROVED
        )
        self.auction = make_auction(
            self.artwork, starting_price=Decimal('100.00')
        )
        self.buyer = make_buyer()

    def test_first_bid_at_the_starting_price_is_accepted(self):
        self.auction.place_bid(self.buyer, Decimal('100.00'))
        self.assertEqual(self.auction.current_price, Decimal('100.00'))
        self.assertEqual(self.auction.bid_count, 1)

    def test_first_bid_below_the_starting_price_is_refused(self):
        with self.assertRaisesMessage(ValidationError, 'at least €100'):
            self.auction.place_bid(self.buyer, Decimal('99.00'))
        self.assertFalse(Bid.objects.exists())

    def test_next_bid_must_beat_the_current_bid_by_one_euro(self):
        self.auction.place_bid(self.buyer, Decimal('100.00'))
        rival = make_buyer('rival')
        with self.assertRaisesMessage(ValidationError, 'at least €101'):
            self.auction.place_bid(rival, Decimal('100.50'))
        self.auction.place_bid(rival, Decimal('101.00'))
        self.assertEqual(self.auction.current_price, Decimal('101.00'))

    def test_minimum_bid_follows_the_bids(self):
        self.assertEqual(self.auction.minimum_bid, Decimal('100.00'))
        self.auction.place_bid(self.buyer, Decimal('130.00'))
        self.assertEqual(self.auction.minimum_bid, Decimal('131.00'))

    def test_artist_cannot_bid_on_their_own_artwork(self):
        with self.assertRaisesMessage(ValidationError, 'your own artwork'):
            self.auction.place_bid(self.artist, Decimal('100.00'))

    def test_highest_bidder_cannot_outbid_themselves(self):
        self.auction.place_bid(self.buyer, Decimal('100.00'))
        with self.assertRaisesMessage(
            ValidationError, 'You already have the highest bid.'
        ):
            self.auction.place_bid(self.buyer, Decimal('150.00'))

    def test_bid_after_the_end_is_refused(self):
        Auction.objects.filter(pk=self.auction.pk).update(
            ends_at=timezone.now() - timedelta(minutes=1)
        )
        self.auction.refresh_from_db()
        with self.assertRaisesMessage(ValidationError, 'has ended'):
            self.auction.place_bid(self.buyer, Decimal('100.00'))

    def test_bid_on_a_cancelled_auction_is_refused(self):
        Auction.objects.filter(pk=self.auction.pk).update(
            status=Auction.Status.CANCELLED
        )
        self.auction.refresh_from_db()
        with self.assertRaisesMessage(ValidationError, 'has ended'):
            self.auction.place_bid(self.buyer, Decimal('100.00'))

    def test_placing_a_bid_locks_the_auction_row(self):
        with CaptureQueriesContext(connection) as queries:
            self.auction.place_bid(self.buyer, Decimal('100.00'))
        self.assertTrue(
            any('FOR UPDATE' in query['sql'] for query in queries)
        )

    def test_rules_are_checked_again_after_the_lock(self):
        # Another request bids €150 while this copy of the auction,
        # loaded earlier, still believes there are no bids
        stale_copy = Auction.objects.get(pk=self.auction.pk)
        self.auction.place_bid(make_buyer('rival'), Decimal('150.00'))
        with self.assertRaisesMessage(ValidationError, 'at least €151'):
            stale_copy.place_bid(self.buyer, Decimal('120.00'))
        self.assertEqual(Bid.objects.count(), 1)

    def test_the_database_refuses_two_bids_of_the_same_amount(self):
        Bid.objects.create(
            auction=self.auction, bidder=self.buyer, amount=Decimal('100')
        )
        with self.assertRaises(IntegrityError), transaction.atomic():
            Bid.objects.create(
                auction=self.auction, bidder=make_buyer('rival'),
                amount=Decimal('100'),
            )

    def test_auction_with_bids_cannot_be_deleted(self):
        self.auction.place_bid(self.buyer, Decimal('100.00'))
        with self.assertRaises(ProtectedError):
            self.auction.delete()


@override_settings(STORAGES=IN_MEMORY_STORAGE)
class PlaceBidTests(TestCase):
    """A buyer places a bid and confirms it before it counts (#26, #27)."""

    def setUp(self):
        self.artist = make_artist()
        self.artwork = make_artwork(
            self.artist, status=Artwork.Status.APPROVED
        )
        self.auction = make_auction(
            self.artwork, starting_price=Decimal('100.00')
        )
        self.url = reverse('auctions:bid', args=[self.auction.pk])
        self.artwork_url = reverse('artworks:detail', args=[self.artwork.pk])
        make_buyer()

    def log_in(self):
        self.client.login(username='buyer', password=PASSWORD)

    def test_visitor_is_sent_to_log_in(self):
        response = self.client.post(self.url, {'amount': '130'})
        self.assertRedirects(
            response, f'{reverse("accounts:login")}?next={self.url}'
        )

    def test_bid_page_only_accepts_posts(self):
        self.log_in()
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 405)

    def test_confirmation_is_a_card_with_the_work(self):
        self.log_in()
        response = self.client.post(self.url, {'amount': '130'})
        self.assertContains(response, 'class="door receipt"')

    def test_first_step_asks_for_confirmation_and_saves_nothing(self):
        self.log_in()
        response = self.client.post(self.url, {'amount': '130'})
        self.assertContains(response, 'Confirm your bid')
        self.assertContains(response, '€130')
        self.assertContains(response, 'name="confirm"')
        self.assertFalse(Bid.objects.exists())

    def test_confirmed_bid_counts_and_says_so(self):
        self.log_in()
        response = self.client.post(
            self.url, {'amount': '130', 'confirm': 'yes'}, follow=True
        )
        self.assertRedirects(response, self.artwork_url)
        self.assertEqual(Bid.objects.get().amount, Decimal('130'))
        self.assertContains(response, 'Your bid of €130 is the highest bid.')

    def test_too_low_bid_is_refused_with_the_reason_before_confirming(self):
        self.log_in()
        response = self.client.post(
            self.url, {'amount': '50'}, follow=True
        )
        self.assertRedirects(response, self.artwork_url)
        self.assertContains(response, 'at least €100')
        self.assertNotContains(response, 'Confirm your bid')

    def test_too_low_bid_is_refused_even_when_confirmed(self):
        self.log_in()
        response = self.client.post(
            self.url, {'amount': '50', 'confirm': 'yes'}, follow=True
        )
        self.assertContains(response, 'at least €100')
        self.assertFalse(Bid.objects.exists())

    def test_amount_that_is_not_a_number_shows_an_error(self):
        self.log_in()
        response = self.client.post(
            self.url, {'amount': 'abc'}, follow=True
        )
        self.assertContains(response, 'Enter a valid amount')
        self.assertFalse(Bid.objects.exists())

    def test_artwork_page_offers_a_bid_form_with_the_minimum(self):
        self.log_in()
        response = self.client.get(self.artwork_url)
        self.assertContains(response, f'action="{self.url}"')
        self.assertContains(response, 'Next minimum bid €100')

    def test_artwork_page_shows_the_current_bid_and_count(self):
        self.auction.place_bid(make_buyer('rival'), Decimal('130.00'))
        response = self.client.get(self.artwork_url)
        self.assertContains(response, 'Current bid')
        self.assertContains(response, '€130')
        self.assertContains(response, '1 bid')

    def test_artist_sees_no_bid_form_on_their_own_artwork(self):
        self.client.login(username='artist', password=PASSWORD)
        response = self.client.get(self.artwork_url)
        self.assertContains(response, 'This is your auction.')
        self.assertNotContains(response, f'action="{self.url}"')


@override_settings(STORAGES=IN_MEMORY_STORAGE)
class ArtworkLockTests(TestCase):
    """An artwork stops changing once it has a real bid (#43)."""

    def setUp(self):
        self.artist = make_artist()
        self.artwork = make_artwork(
            self.artist, status=Artwork.Status.APPROVED
        )
        self.auction = make_auction(self.artwork)
        self.client.login(username='artist', password=PASSWORD)

    def test_artwork_without_bids_can_still_change(self):
        self.assertTrue(self.artwork.can_be_changed())

    def test_artwork_with_a_bid_is_locked(self):
        self.auction.place_bid(make_buyer(), Decimal('100.00'))
        self.assertFalse(self.artwork.can_be_changed())

    def test_edit_and_delete_are_refused_after_a_bid(self):
        self.auction.place_bid(make_buyer(), Decimal('100.00'))
        for name in ('artworks:edit', 'artworks:delete'):
            response = self.client.get(
                reverse(name, args=[self.artwork.pk]), follow=True
            )
            self.assertRedirects(response, reverse('artworks:mine'))
            self.assertContains(response, 'can no longer be changed')

    def test_edit_and_delete_links_are_hidden_after_a_bid(self):
        self.auction.place_bid(make_buyer(), Decimal('100.00'))
        response = self.client.get(reverse('artworks:mine'))
        self.assertNotContains(
            response, reverse('artworks:edit', args=[self.artwork.pk])
        )
        self.assertNotContains(
            response, reverse('artworks:delete', args=[self.artwork.pk])
        )


@override_settings(STORAGES=IN_MEMORY_STORAGE)
class EditArtworkInLiveAuctionTests(TestCase):
    """Editing an artwork at auction warns, then cancels the auction."""

    def setUp(self):
        self.artist = make_artist()
        self.artwork = make_artwork(
            self.artist, status=Artwork.Status.APPROVED
        )
        self.auction = make_auction(self.artwork)
        self.url = reverse('artworks:edit', args=[self.artwork.pk])
        self.client.login(username='artist', password=PASSWORD)

    def test_edit_page_warns_that_saving_cancels_the_auction(self):
        response = self.client.get(self.url)
        self.assertContains(response, 'This artwork is at auction.')
        self.assertContains(response, 'name="confirm_cancel_auction"')

    def test_no_warning_without_a_live_auction(self):
        self.auction.status = Auction.Status.ENDED
        self.auction.save()
        response = self.client.get(self.url)
        self.assertNotContains(response, 'This artwork is at auction.')
        self.assertNotContains(response, 'name="confirm_cancel_auction"')

    def test_saving_without_confirming_changes_nothing(self):
        response = self.client.post(self.url, edit_details(title='High Tide'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'confirm that saving cancels')
        self.auction.refresh_from_db()
        self.artwork.refresh_from_db()
        self.assertEqual(self.auction.status, Auction.Status.LIVE)
        self.assertEqual(self.artwork.title, 'Low Tide')

    def test_confirmed_edit_cancels_the_auction_and_says_so(self):
        response = self.client.post(
            self.url,
            edit_details(title='High Tide', confirm_cancel_auction='on'),
            follow=True,
        )
        self.auction.refresh_from_db()
        self.artwork.refresh_from_db()
        self.assertEqual(self.auction.status, Auction.Status.CANCELLED)
        self.assertEqual(self.artwork.status, Artwork.Status.PENDING)
        self.assertContains(response, 'The auction was cancelled')

    def test_review_cancels_only_the_live_auction(self):
        ended = make_artwork(
            self.artist, title='Quiet', status=Artwork.Status.APPROVED
        )
        old = make_auction(ended, status=Auction.Status.ENDED)
        ended.mark_for_review()
        old.refresh_from_db()
        self.assertEqual(old.status, Auction.Status.ENDED)


@override_settings(STORAGES=IN_MEMORY_STORAGE)
class DeleteArtworkWithEmptyAuctionsTests(TestCase):
    """An artwork that never received a bid can still be deleted."""

    def setUp(self):
        self.artist = make_artist()
        self.artwork = make_artwork(
            self.artist, status=Artwork.Status.APPROVED
        )
        self.url = reverse('artworks:delete', args=[self.artwork.pk])
        self.client.login(username='artist', password=PASSWORD)

    def test_artwork_whose_auction_ended_without_bids_can_be_deleted(self):
        make_auction(self.artwork, status=Auction.Status.ENDED)
        response = self.client.post(self.url, follow=True)
        self.assertRedirects(response, reverse('artworks:mine'))
        self.assertFalse(Artwork.objects.filter(pk=self.artwork.pk).exists())
        self.assertFalse(Auction.objects.exists())

    def test_delete_page_warns_that_a_live_auction_ends_too(self):
        make_auction(self.artwork)
        response = self.client.get(self.url)
        self.assertContains(response, 'Its live auction will end too.')

    def test_artwork_in_a_live_auction_without_bids_can_be_deleted(self):
        make_auction(self.artwork)
        self.client.post(self.url)
        self.assertFalse(Artwork.objects.filter(pk=self.artwork.pk).exists())

    def test_artwork_with_bids_is_never_deleted_with_its_auctions(self):
        auction = make_auction(self.artwork)
        auction.place_bid(make_buyer(), Decimal('100.00'))
        with self.assertRaises(ProtectedError):
            self.artwork.delete_with_empty_auctions()
        self.assertTrue(Artwork.objects.filter(pk=self.artwork.pk).exists())


@override_settings(STORAGES=IN_MEMORY_STORAGE)
class ValidEndTimeTests(TestCase):
    """The end time in the artwork page's <time> is a valid HTML date:
    whole seconds and a time zone, never microseconds (W3C checker)."""

    def test_end_time_is_a_valid_html_date_time(self):
        artwork = make_artwork(
            make_artist(), status=Artwork.Status.APPROVED
        )
        make_auction(artwork)
        response = self.client.get(
            reverse('artworks:detail', args=[artwork.pk])
        )
        self.assertRegex(
            response.content.decode(),
            r'<time datetime="\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d[+-]\d{4}">',
        )


@override_settings(STORAGES=IN_MEMORY_STORAGE)
class ArtworkBuyBlockTests(TestCase):
    """
    On the artwork page, what a buyer needs to bid stands in one block:
    the price, the time left and one large button. The artist's name
    opens a short card about them.
    """

    def setUp(self):
        self.artist = make_artist('rai')
        profile = self.artist.artist_profile
        profile.bio = 'Digital charcoal drawings.'
        profile.save()
        self.artwork = make_artwork(
            self.artist, title='Cairn', status=Artwork.Status.APPROVED
        )
        self.auction = make_auction(self.artwork)
        self.url = reverse('artworks:detail', args=[self.artwork.pk])
        self.client.force_login(make_buyer())

    def test_price_time_and_bid_stand_in_one_block(self):
        page = self.client.get(self.url).content.decode()
        block = page[page.index('class="buy-block"'):]
        block = block[:block.index('</section>')]
        for words in ('Starting price', '€100', 'days left',
                      'Your bid', 'Place a bid',
                      'You confirm it before it counts'):
            self.assertIn(words, block)

    def test_the_name_opens_a_card_about_the_artist(self):
        response = self.client.get(self.url)
        portfolio = reverse(
            'accounts:artist', args=[self.artist.artist_profile.pk]
        )
        self.assertContains(response, '<details class="artist-card">')
        self.assertContains(response, 'Digital charcoal drawings.')
        self.assertContains(
            response, 'Every work is approved by our team of curators'
        )
        self.assertContains(response, f'href="{portfolio}"')

    def test_the_card_counts_public_works_and_sales(self):
        make_artwork(self.artist, status=Artwork.Status.APPROVED)
        make_artwork(self.artist, status=Artwork.Status.PENDING)
        response = self.client.get(self.url)
        self.assertContains(response, '2 works · 0 sold')


@override_settings(STORAGES=IN_MEMORY_STORAGE)
class MoreAndSimilarWorksTests(TestCase):
    """
    Under the artwork, more works on sale by the same artist, then works
    on sale by other artists that share its style or its mood.
    """

    def setUp(self):
        self.artist = make_artist('rai')
        self.artwork = make_artwork(
            self.artist, title='Cairn', status=Artwork.Status.APPROVED,
            style='abstract', mood='contemplative',
        )
        make_auction(self.artwork)
        self.other = make_artist('edna')
        self.url = reverse('artworks:detail', args=[self.artwork.pk])

    def on_sale(self, artist, title, **tags):
        artwork = make_artwork(
            artist, title=title, status=Artwork.Status.APPROVED, **tags
        )
        make_auction(artwork)
        return artwork

    def test_more_by_the_artist_lists_their_other_works_on_sale(self):
        self.on_sale(self.artist, 'Ring')
        make_artwork(
            self.artist, title='Unsold', status=Artwork.Status.APPROVED
        )
        response = self.client.get(self.url)
        self.assertContains(response, 'More by Rai')
        self.assertContains(response, 'Ring')
        self.assertNotContains(response, 'Unsold')

    def test_similar_works_share_a_style_or_a_mood(self):
        self.on_sale(self.other, 'Same Style', style='abstract', mood='joyful')
        self.on_sale(self.other, 'Same Mood', style='line',
                     mood='contemplative')
        self.on_sale(self.other, 'Unlike', style='line', mood='joyful')
        response = self.client.get(self.url)
        self.assertContains(response, 'Similar works')
        self.assertContains(response, 'Same Style')
        self.assertContains(response, 'Same Mood')
        self.assertNotContains(response, 'Unlike')

    def test_similar_works_leave_out_the_same_artist(self):
        self.on_sale(self.artist, 'Ring')
        selection = Auction.objects.similar_to(self.artwork)
        self.assertEqual(list(selection), [])

    def test_four_at_most_in_each_section(self):
        for number in range(5):
            self.on_sale(self.artist, f'Mine {number}')
            self.on_sale(self.other, f'Theirs {number}')
        self.assertEqual(Auction.objects.more_by(self.artwork).count(), 4)
        self.assertEqual(Auction.objects.similar_to(self.artwork).count(), 4)

    def test_no_sections_without_matches(self):
        response = self.client.get(self.url)
        self.assertNotContains(response, 'More by')
        self.assertNotContains(response, 'Similar works')
