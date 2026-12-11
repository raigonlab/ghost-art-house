"""Tests for the auctions app: starting, browsing and viewing auctions."""

from datetime import timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.db.models import ProtectedError
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import dateformat, timezone

from artworks.models import Artwork
from artworks.tests import (
    IN_MEMORY_STORAGE, PASSWORD, make_artist, make_artwork,
)

from .models import Auction
from .templatetags.auction_tags import time_left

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

    def test_live_auction_shows_title_price_and_time_left(self):
        make_auction(self.artwork, starting_price=Decimal('120.00'))
        response = self.client.get(self.url)
        self.assertContains(response, 'Low Tide')
        self.assertContains(response, '€120')
        self.assertContains(response, 'days left')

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
        self.assertEqual(self.read(minutes=12), '12 minutes left · ends 12:12')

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
        self.assertContains(
            response, f'datetime="{dateformat.format(auction.ends_at, "c")}"'
        )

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
