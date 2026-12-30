"""Tests for the seed_demo command: a full, real-looking site for the
assessor, with auctions in every state, created through the models."""

import os
import shutil
import tempfile
from datetime import timedelta
from io import StringIO
from pathlib import Path
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.core.management import CommandError, call_command
from django.test import TestCase, override_settings
from django.utils import timezone
from PIL import Image

from accounts.models import ArtistProfile
from artworks.models import Artwork
from artworks.tests import IN_MEMORY_STORAGE
from auctions.models import Auction
from checkout.models import Order
from home.management.commands import seed_demo

User = get_user_model()

DEMO_ENV = {
    'DEMO_PASSWORD': 'demo-pass-for-tests',
    'DEMO_ADMIN_PASSWORD': 'admin-pass-for-tests',
}

# Every image the demo needs, taken from the command's own list
IMAGE_NAMES = [entry['image'] for entry in seed_demo.ARTWORKS] + [
    entry['room_image'] for entry in seed_demo.ARTWORKS
    if 'room_image' in entry
] + [
    profile['portrait'] for profile in seed_demo.ARTISTS.values()
    if 'portrait' in profile
]


@override_settings(STORAGES=IN_MEMORY_STORAGE)
@patch.dict(os.environ, DEMO_ENV)
class SeedDemoTests(TestCase):
    """seed_demo creates the demo accounts, artworks and auctions."""

    def setUp(self):
        # Small stand-in images, so the tests never need the real photos
        self.images = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.images)
        for name in IMAGE_NAMES:
            Image.new('RGB', (20, 30), 'white').save(self.images / name)

    def seed(self):
        out = StringIO()
        call_command('seed_demo', images=str(self.images), stdout=out)
        return out.getvalue()

    def auction_of(self, title):
        return Auction.objects.get(artwork__title=title)

    def test_demo_accounts_log_in_with_the_demo_password(self):
        self.seed()
        for username in ('rai', 'edna-lima', 'collector-a', 'collector-b'):
            self.assertTrue(
                self.client.login(
                    username=username, password='demo-pass-for-tests'
                ),
                username,
            )

    def test_artists_have_their_display_names(self):
        self.seed()
        self.assertEqual(
            User.objects.get(username='rai').artist_profile.display_name,
            'Rai',
        )
        self.assertEqual(
            User.objects.get(
                username='edna-lima'
            ).artist_profile.display_name,
            'Edna Lima',
        )

    def test_curator_is_staff_with_its_own_password(self):
        self.seed()
        curator = User.objects.get(username='curator')
        self.assertTrue(curator.is_staff)
        self.assertTrue(curator.check_password('admin-pass-for-tests'))
        self.assertFalse(curator.check_password('demo-pass-for-tests'))

    def test_an_existing_curator_keeps_its_password(self):
        User.objects.create_user(
            username='curator', password='my-own-password', is_staff=True
        )
        self.seed()
        curator = User.objects.get(username='curator')
        self.assertTrue(curator.check_password('my-own-password'))

    def test_twenty_five_artworks_with_images_and_alt_text(self):
        self.seed()
        self.assertEqual(Artwork.objects.count(), 25)
        for artwork in Artwork.objects.all():
            self.assertTrue(artwork.image, artwork.title)
            self.assertTrue(artwork.alt_text, artwork.title)

    def test_coil_delta_and_shield_are_prints_by_rai(self):
        # Three later works: the same medium and size as Rai's others
        self.seed()
        for title in ('Coil', 'Delta', 'Shield'):
            artwork = Artwork.objects.get(title=title)
            self.assertEqual(artwork.artist.user.username, 'rai', title)
            self.assertEqual(
                artwork.medium, seed_demo.RAI_PRINT['medium'], title
            )
            self.assertEqual(
                (artwork.height_cm, artwork.width_cm), (59, 42), title
            )
            self.assertEqual(
                self.auction_of(title).status, Auction.Status.LIVE, title
            )

    def test_bust_waits_for_curation(self):
        self.seed()
        bust = Artwork.objects.get(title='Bust')
        self.assertEqual(bust.status, Artwork.Status.PENDING)
        self.assertFalse(bust.auctions.exists())

    def test_pillar_is_sold_and_paid(self):
        self.seed()
        auction = self.auction_of('Pillar')
        self.assertEqual(auction.status, Auction.Status.ENDED)
        self.assertEqual(auction.order.status, Order.Status.PAID)
        self.assertEqual(auction.order.buyer.username, 'collector-b')
        self.assertIsNotNone(auction.order.paid_at)

    def test_knot_is_on_sale_without_bids(self):
        self.seed()
        auction = self.auction_of('Knot')
        self.assertEqual(auction.status, Auction.Status.LIVE)
        self.assertFalse(auction.bids.exists())

    def test_heat_awaits_payment_and_offers_a_frame(self):
        self.seed()
        order = self.auction_of('Heat').order
        self.assertEqual(order.buyer.username, 'collector-a')
        self.assertTrue(order.can_be_paid())
        self.assertTrue(order.offers_framing())

    def test_three_live_auctions_have_bids_from_collectors(self):
        self.seed()
        for title in ('Crossing', 'Green Eye', 'Violin in Blue'):
            auction = self.auction_of(title)
            self.assertEqual(auction.status, Auction.Status.LIVE, title)
            highest = auction.highest_bid()
            self.assertIsNotNone(highest, title)
            self.assertGreater(highest.amount, auction.starting_price)
            self.assertTrue(
                highest.bidder.username.startswith('collector-'), title
            )

    def test_cairn_ends_within_a_day(self):
        self.seed()
        auction = self.auction_of('Cairn')
        self.assertEqual(auction.status, Auction.Status.LIVE)
        self.assertLess(auction.ends_at, timezone.now() + timedelta(days=1))
        self.assertGreater(auction.ends_at, timezone.now())

    def test_three_live_auctions_have_no_bids_yet(self):
        self.seed()
        for title in ('Hook', 'Blue Portrait', 'Calla Lilies'):
            auction = self.auction_of(title)
            self.assertEqual(auction.status, Auction.Status.LIVE, title)
            self.assertFalse(auction.bids.exists(), title)

    def test_running_it_again_changes_nothing(self):
        self.seed()
        out = self.seed()
        self.assertEqual(Artwork.objects.count(), 25)
        self.assertEqual(User.objects.filter(username='rai').count(), 1)
        self.assertIn('already', out)

    def test_new_artworks_are_added_to_an_existing_demo(self):
        # The live site was seeded with the first ten artworks only
        with patch.object(seed_demo, 'ARTWORKS', seed_demo.ARTWORKS[:10]):
            self.seed()
        out = self.seed()
        self.assertEqual(Artwork.objects.count(), 25)
        self.assertIn('added 15 new artworks', out)
        self.assertEqual(User.objects.filter(username='rai').count(), 1)

    @patch.dict(os.environ, {'DEMO_PASSWORD': ''})
    def test_without_a_demo_password_nothing_is_created(self):
        with self.assertRaises(CommandError):
            self.seed()
        self.assertFalse(Artwork.objects.exists())
        self.assertFalse(User.objects.exists())

    def test_three_artworks_have_a_photo_in_a_room(self):
        self.seed()
        with_room = Artwork.objects.exclude(room_image='')
        self.assertEqual(
            sorted(with_room.values_list('title', flat=True)),
            ['Arch', 'Eclipse', 'Ring'],
        )

    def test_a_missing_room_photo_is_added_to_an_existing_artwork(self):
        # The live site had Arch before its room photo was in the list
        self.seed()
        Artwork.objects.filter(title='Arch').update(room_image='')
        out = self.seed()
        self.assertTrue(Artwork.objects.get(title='Arch').room_image)
        self.assertIn('added 1 room photo', out)

    def test_both_artists_have_their_portrait(self):
        self.seed()
        for profile in ArtistProfile.objects.all():
            self.assertTrue(profile.portrait, profile.display_name)

    def test_missing_portraits_are_added_to_an_existing_demo(self):
        # The live site was seeded before the portraits were in the list
        self.seed()
        ArtistProfile.objects.update(portrait='')
        out = self.seed()
        self.assertTrue(all(p.portrait for p in ArtistProfile.objects.all()))
        self.assertIn('added 2 portraits', out)

    def test_a_portrait_already_chosen_is_kept(self):
        self.seed()
        ArtistProfile.objects.filter(user__username='rai').update(
            portrait='ghost-art-house/artists/chosen.jpg'
        )
        self.seed()
        self.assertEqual(
            ArtistProfile.objects.get(user__username='rai').portrait.name,
            'ghost-art-house/artists/chosen.jpg',
        )

    def test_every_artwork_has_a_style_colour_and_mood(self):
        self.seed()
        for artwork in Artwork.objects.all():
            self.assertTrue(artwork.style, artwork.title)
            self.assertTrue(artwork.colour, artwork.title)
            self.assertTrue(artwork.mood, artwork.title)
        heron = Artwork.objects.get(title='Heron')
        self.assertEqual(
            (heron.style, heron.colour, heron.mood), ('line', 'mono', 'calm')
        )

    def test_existing_artworks_get_their_missing_tags(self):
        # The live site had its artworks before the tags were in the list
        self.seed()
        Artwork.objects.update(style='', colour='', mood='')
        out = self.seed()
        self.assertFalse(Artwork.objects.filter(style='').exists())
        self.assertIn('added tags to 25 artworks', out)

    def test_tags_already_chosen_are_kept(self):
        self.seed()
        Artwork.objects.filter(title='Heron').update(style='abstract')
        Artwork.objects.filter(title='Knot').update(mood='')
        self.seed()
        heron = Artwork.objects.get(title='Heron')
        self.assertEqual(heron.style, 'abstract')
        self.assertEqual(Artwork.objects.get(title='Knot').mood, 'intense')
