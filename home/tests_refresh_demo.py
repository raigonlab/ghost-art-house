"""Tests for the refresh_demo command: before the assessment, the demo
auctions get new end dates, so the site is never found with every
auction over. Paid sales, payments still in their deadline and other
users' auctions are left as they are."""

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
from home.tests_seed_demo import DEMO_ENV, IMAGE_NAMES

User = get_user_model()


class DemoTestCase(TestCase):
    """Seeds the demo before each test; the helpers both classes share."""

    # The demo as seed_demo leaves it; a subclass may seed an older one
    artworks = seed_demo.ARTWORKS

    def setUp(self):
        # Small stand-in images, so the tests never need the real photos
        images = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, images)
        for name in IMAGE_NAMES:
            Image.new('RGB', (20, 30), 'white').save(images / name)
        # The class decorator covers only the tests, not setUp
        with patch.dict(os.environ, DEMO_ENV), \
                patch.object(seed_demo, 'ARTWORKS', self.artworks):
            call_command(
                'seed_demo', images=str(images), stdout=StringIO()
            )

    def refresh(self):
        out = StringIO()
        call_command('refresh_demo', stdout=out)
        return out.getvalue()

    def auctions_of(self, title):
        return Auction.objects.filter(artwork__title=title)

    def live_auction_of(self, title):
        return self.auctions_of(title).get(status=Auction.Status.LIVE)

    def end_in_the_past(self, title, days=3):
        """Time passes: the auction's end is now behind us."""
        self.auctions_of(title).update(
            ends_at=timezone.now() - timedelta(days=days)
        )


@override_settings(STORAGES=IN_MEMORY_STORAGE)
@patch.dict(os.environ, DEMO_ENV)
class RefreshDemoTests(DemoTestCase):
    """refresh_demo keeps the demo auctions open for the assessor."""

    def test_without_the_demo_it_stops_with_an_error(self):
        User.objects.filter(username='rai').update(username='not-rai')
        with self.assertRaises(CommandError):
            self.refresh()

    def test_open_auction_gets_a_later_end(self):
        self.auctions_of('Blue Portrait').update(
            ends_at=timezone.now() + timedelta(hours=1)
        )
        self.refresh()
        auction = self.live_auction_of('Blue Portrait')
        self.assertGreater(
            auction.ends_at, timezone.now() + timedelta(days=2)
        )
        self.assertEqual(self.auctions_of('Blue Portrait').count(), 1)

    def test_open_auction_keeps_its_bids(self):
        self.refresh()
        self.assertEqual(self.live_auction_of('Crossing').bids.count(), 4)

    def test_ending_soon_still_ends_within_a_day(self):
        self.refresh()
        ends_at = self.live_auction_of('Cairn').ends_at
        self.assertLess(ends_at, timezone.now() + timedelta(days=1))
        self.assertGreater(ends_at, timezone.now())

    def test_ended_auction_without_bids_is_relisted(self):
        self.end_in_the_past('Blue Portrait')
        self.refresh()
        self.assertEqual(self.auctions_of('Blue Portrait').count(), 2)
        self.assertTrue(self.live_auction_of('Blue Portrait').is_open())

    def test_unpaid_win_past_its_deadline_is_relisted_with_bids(self):
        self.end_in_the_past('Crossing')
        self.refresh()
        old = self.auctions_of('Crossing').get(status=Auction.Status.ENDED)
        self.assertEqual(old.order.status, Order.Status.EXPIRED)
        new = self.live_auction_of('Crossing')
        self.assertTrue(new.is_open())
        self.assertEqual(new.bids.count(), 4)

    def test_unpaid_win_within_its_deadline_is_kept(self):
        self.refresh()
        order = Order.objects.get(auction__artwork__title='Heat')
        self.assertEqual(order.status, Order.Status.AWAITING_PAYMENT)
        self.assertEqual(self.auctions_of('Heat').count(), 1)

    def test_paid_sale_is_left_as_it_is(self):
        self.refresh()
        self.assertEqual(self.auctions_of('Pillar').count(), 1)
        order = Order.objects.get(auction__artwork__title='Pillar')
        self.assertEqual(order.status, Order.Status.PAID)

    def test_pending_artwork_gets_no_auction(self):
        self.refresh()
        self.assertFalse(self.auctions_of('Bust').exists())

    def test_other_artists_auctions_are_left_as_they_are(self):
        user = User.objects.create_user(username='other', password='x')
        artist = ArtistProfile.objects.create(
            user=user, display_name='Other'
        )
        artwork = Artwork.objects.create(
            artist=artist, title='Not demo', medium='Ink',
            height_cm=10, width_cm=10, year=2025, description='x',
            alt_text='x',
            shipping_price=0, ships_from='Spain', dispatch_days=3,
            status=Artwork.Status.APPROVED,
        )
        ends_at = timezone.now() + timedelta(hours=2)
        auction = Auction.objects.create(
            artwork=artwork, starting_price=50,
            starts_at=timezone.now() - timedelta(days=1), ends_at=ends_at,
        )
        self.refresh()
        auction.refresh_from_db()
        self.assertEqual(auction.ends_at, ends_at)

    def test_running_twice_relists_only_once(self):
        self.end_in_the_past('Blue Portrait')
        self.refresh()
        self.refresh()
        self.assertEqual(self.auctions_of('Blue Portrait').count(), 2)

    def test_reports_what_it_did(self):
        self.end_in_the_past('Blue Portrait')
        output = self.refresh()
        self.assertIn('Relisted: Blue Portrait', output)
        self.assertIn('Left as they are:', output)


@override_settings(STORAGES=IN_MEMORY_STORAGE)
@patch.dict(os.environ, DEMO_ENV)
class RefreshDemoPayNowTests(DemoTestCase):
    """refresh_demo always leaves Hook waiting for collector-a's payment,
    so the assessor can try the "Pay now" notice and the checkout."""

    def hook_order(self):
        return Order.objects.get(
            auction__artwork__title='Hook',
            status=Order.Status.AWAITING_PAYMENT,
        )

    def test_hook_waits_for_collector_a_to_pay(self):
        self.refresh()
        order = self.hook_order()
        self.assertEqual(order.buyer.username, 'collector-a')
        self.assertGreater(
            order.payment_due_at, timezone.now() + timedelta(hours=40)
        )

    def test_hook_old_auction_is_cancelled(self):
        self.refresh()
        statuses = set(Auction.objects.filter(
            artwork__title='Hook'
        ).values_list('status', flat=True))
        self.assertEqual(
            statuses, {Auction.Status.CANCELLED, Auction.Status.ENDED}
        )

    def test_running_again_renews_the_deadline_only(self):
        self.refresh()
        Order.objects.filter(auction__artwork__title='Hook').update(
            payment_due_at=timezone.now() + timedelta(hours=1)
        )
        self.refresh()
        self.assertGreater(
            self.hook_order().payment_due_at,
            timezone.now() + timedelta(hours=40),
        )
        self.assertEqual(
            Order.objects.filter(auction__artwork__title='Hook').count(), 1
        )

    def test_hook_with_a_real_bid_stays_live(self):
        bidder = User.objects.create_user(username='assessor', password='x')
        auction = Auction.objects.get(artwork__title='Hook')
        auction.place_bid(bidder, auction.minimum_bid)
        self.refresh()
        auction.refresh_from_db()
        self.assertEqual(auction.status, Auction.Status.LIVE)
        self.assertFalse(
            Order.objects.filter(auction__artwork__title='Hook').exists()
        )

    def pay_for_hook(self, buyer=None):
        """Hook's order is paid, by collector-a unless a buyer is given."""
        orders = Order.objects.filter(auction__artwork__title='Hook')
        if buyer:
            orders.update(buyer=buyer)
        orders.update(status=Order.Status.PAID, paid_at=timezone.now())

    def test_hook_paid_by_collector_a_waits_for_payment_again(self):
        # Anyone may try the payment: the next assessor still finds it
        self.refresh()
        self.pay_for_hook()
        self.refresh()
        order = self.hook_order()
        self.assertEqual(order.buyer.username, 'collector-a')
        self.assertGreater(
            order.payment_due_at, timezone.now() + timedelta(hours=40)
        )
        self.assertFalse(Order.objects.filter(
            auction__artwork__title='Hook', status=Order.Status.PAID
        ).exists())

    def test_hook_bought_by_a_real_user_is_left_as_it_is(self):
        self.refresh()
        buyer = User.objects.create_user(username='assessor', password='x')
        self.pay_for_hook(buyer)
        self.refresh()
        order = Order.objects.get(auction__artwork__title='Hook')
        self.assertEqual(order.status, Order.Status.PAID)
        self.assertEqual(order.buyer, buyer)

    def test_other_paid_sales_by_collector_a_are_left_as_they_are(self):
        self.refresh()
        self.pay_for_hook()
        heat = Order.objects.get(auction__artwork__title='Heat')
        Order.objects.filter(pk=heat.pk).update(
            status=Order.Status.PAID, paid_at=timezone.now()
        )
        self.refresh()
        heat.refresh_from_db()
        self.assertEqual(heat.status, Order.Status.PAID)

    def test_reports_the_payment_waiting(self):
        self.assertIn('Waiting for payment: Hook', self.refresh())


# The demo as first published: Knot sold, Pillar on sale
OLD_DEMO = [
    dict(entry, state={'Knot': 'paid', 'Pillar': 'live'}[entry['title']])
    if entry['title'] in ('Knot', 'Pillar') else entry
    for entry in seed_demo.ARTWORKS
]


@override_settings(STORAGES=IN_MEMORY_STORAGE)
@patch.dict(os.environ, DEMO_ENV)
class RefreshDemoSaleMoveTests(DemoTestCase):
    """A site seeded when Knot was the demo sale is brought in line with
    today's demo: Knot goes back on sale and Pillar is the one sold."""

    artworks = OLD_DEMO

    def test_knot_goes_back_on_sale_with_no_trace_of_the_sale(self):
        self.refresh()
        self.assertEqual(self.auctions_of('Knot').count(), 1)
        auction = self.live_auction_of('Knot')
        self.assertFalse(auction.bids.exists())
        self.assertFalse(
            Order.objects.filter(auction__artwork__title='Knot').exists()
        )

    def test_pillar_is_sold_and_paid_by_collector_b(self):
        self.refresh()
        order = Order.objects.get(
            auction__artwork__title='Pillar', status=Order.Status.PAID
        )
        self.assertEqual(order.buyer.username, 'collector-b')

    def test_running_twice_moves_the_sale_once(self):
        self.refresh()
        self.refresh()
        self.assertEqual(self.auctions_of('Knot').count(), 1)
        self.assertEqual(
            Order.objects.filter(auction__artwork__title='Pillar').count(), 1
        )

    def test_knot_bought_by_a_real_user_is_left_as_it_is(self):
        buyer = User.objects.create_user(username='assessor', password='x')
        Order.objects.filter(auction__artwork__title='Knot').update(
            buyer=buyer
        )
        self.refresh()
        order = Order.objects.get(auction__artwork__title='Knot')
        self.assertEqual(order.status, Order.Status.PAID)
        self.assertTrue(self.live_auction_of('Pillar').is_open())

    def test_pillar_with_a_real_bid_is_left_on_sale(self):
        bidder = User.objects.create_user(username='assessor', password='x')
        auction = self.live_auction_of('Pillar')
        auction.place_bid(bidder, auction.minimum_bid)
        self.refresh()
        self.assertTrue(self.live_auction_of('Pillar').bids.exists())
        order = Order.objects.get(auction__artwork__title='Knot')
        self.assertEqual(order.status, Order.Status.PAID)

    def test_reports_the_sale_moved(self):
        self.assertIn('Sale moved: Knot to Pillar', self.refresh())
