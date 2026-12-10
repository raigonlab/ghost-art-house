"""Tests for the auctions app: starting an auction."""

from datetime import timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.db.models import ProtectedError
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from artworks.models import Artwork
from artworks.tests import (
    IN_MEMORY_STORAGE, PASSWORD, make_artist, make_artwork,
)

from .models import Auction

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
