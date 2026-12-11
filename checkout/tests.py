"""Tests for the checkout app: closing auctions, orders and deadlines,
and the account page that follows bids and sales."""

from datetime import timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.db import connection
from django.test import TestCase, override_settings
from django.test.utils import CaptureQueriesContext
from django.urls import reverse
from django.utils import timezone

from artworks.models import Artwork
from artworks.tests import (
    IN_MEMORY_STORAGE, PASSWORD, make_artist, make_artwork,
)
from auctions.models import Auction
from auctions.tests import make_auction, make_buyer

from .models import Order

User = get_user_model()


def end_now(auction):
    """Move the auction's end into the past, as if time had passed."""
    Auction.objects.filter(pk=auction.pk).update(
        ends_at=timezone.now() - timedelta(minutes=1)
    )
    auction.refresh_from_db()


@override_settings(STORAGES=IN_MEMORY_STORAGE)
class CloseAuctionTests(TestCase):
    """An auction past its end closes and its winner gets an order (#29)."""

    def setUp(self):
        self.artist = make_artist()
        self.artwork = make_artwork(
            self.artist, status=Artwork.Status.APPROVED,
            shipping_price='25.00',
        )
        self.auction = make_auction(
            self.artwork, starting_price=Decimal('100.00')
        )
        self.buyer = make_buyer()

    def test_ended_auction_with_bids_closes_with_an_order_for_the_winner(self):
        self.auction.place_bid(make_buyer('rival'), Decimal('100.00'))
        self.auction.place_bid(self.buyer, Decimal('130.00'))
        end_now(self.auction)
        Auction.objects.close_ended()
        self.auction.refresh_from_db()
        self.assertEqual(self.auction.status, Auction.Status.ENDED)
        order = Order.objects.get()
        self.assertEqual(order.buyer, self.buyer)
        self.assertEqual(order.amount, Decimal('130.00'))
        self.assertEqual(order.shipping_price, Decimal('25.00'))
        self.assertEqual(order.status, Order.Status.AWAITING_PAYMENT)
        self.assertEqual(
            order.payment_due_at, self.auction.ends_at + timedelta(hours=48)
        )

    def test_ended_auction_without_bids_closes_without_an_order(self):
        end_now(self.auction)
        Auction.objects.close_ended()
        self.auction.refresh_from_db()
        self.assertEqual(self.auction.status, Auction.Status.ENDED)
        self.assertFalse(Order.objects.exists())

    def test_auction_before_its_end_stays_live(self):
        Auction.objects.close_ended()
        self.auction.refresh_from_db()
        self.assertEqual(self.auction.status, Auction.Status.LIVE)

    def test_closing_twice_creates_only_one_order(self):
        self.auction.place_bid(self.buyer, Decimal('130.00'))
        end_now(self.auction)
        self.auction.close_if_ended()
        self.auction.close_if_ended()
        self.assertEqual(Order.objects.count(), 1)

    def test_closing_locks_the_auction_row(self):
        end_now(self.auction)
        with CaptureQueriesContext(connection) as queries:
            self.auction.close_if_ended()
        self.assertTrue(
            any('FOR UPDATE' in query['sql'] for query in queries)
        )

    def test_any_page_request_closes_ended_auctions(self):
        self.auction.place_bid(self.buyer, Decimal('130.00'))
        end_now(self.auction)
        self.client.get(reverse('home:index'))
        self.auction.refresh_from_db()
        self.assertEqual(self.auction.status, Auction.Status.ENDED)
        self.assertTrue(Order.objects.filter(buyer=self.buyer).exists())


@override_settings(STORAGES=IN_MEMORY_STORAGE)
class PaymentDeadlineTests(TestCase):
    """The winner has 48 hours to pay; then the sale lapses (#29, #23)."""

    def setUp(self):
        self.artist = make_artist()
        self.artwork = make_artwork(
            self.artist, status=Artwork.Status.APPROVED
        )
        self.auction = make_auction(self.artwork)
        self.buyer = make_buyer()
        self.auction.place_bid(self.buyer, Decimal('130.00'))
        end_now(self.auction)
        self.auction.close_if_ended()
        self.order = Order.objects.get()

    def overdue(self):
        Order.objects.filter(pk=self.order.pk).update(
            payment_due_at=timezone.now() - timedelta(minutes=1)
        )

    def test_order_reads_as_its_artwork(self):
        self.assertEqual(str(self.order), 'Order for Low Tide')

    def test_overdue_order_expires(self):
        self.overdue()
        Order.objects.expire_overdue()
        self.order.refresh_from_db()
        self.assertEqual(self.order.status, Order.Status.EXPIRED)

    def test_order_within_its_deadline_stays_open(self):
        Order.objects.expire_overdue()
        self.order.refresh_from_db()
        self.assertEqual(self.order.status, Order.Status.AWAITING_PAYMENT)

    def test_paid_order_never_expires(self):
        Order.objects.filter(pk=self.order.pk).update(
            status=Order.Status.PAID
        )
        self.overdue()
        Order.objects.expire_overdue()
        self.order.refresh_from_db()
        self.assertEqual(self.order.status, Order.Status.PAID)

    def test_any_page_request_expires_overdue_orders(self):
        self.overdue()
        self.client.get(reverse('home:index'))
        self.order.refresh_from_db()
        self.assertEqual(self.order.status, Order.Status.EXPIRED)

    def test_artwork_awaiting_payment_cannot_be_relisted(self):
        self.assertFalse(self.artwork.can_be_auctioned())

    def test_artwork_can_be_relisted_after_the_order_expires(self):
        self.overdue()
        Order.objects.expire_overdue()
        self.assertTrue(self.artwork.can_be_auctioned())

    def test_sold_artwork_cannot_be_relisted(self):
        Order.objects.filter(pk=self.order.pk).update(
            status=Order.Status.PAID
        )
        self.assertFalse(self.artwork.can_be_auctioned())

    def test_artwork_can_be_relisted_after_an_auction_without_bids(self):
        other = make_artwork(
            self.artist, title='Quiet', status=Artwork.Status.APPROVED
        )
        auction = make_auction(other)
        end_now(auction)
        auction.close_if_ended()
        self.assertTrue(other.can_be_auctioned())


@override_settings(STORAGES=IN_MEMORY_STORAGE)
class PendingPaymentNoticeTests(TestCase):
    """While a payment is pending, every page says so (#29)."""

    def setUp(self):
        artist = make_artist()
        artwork = make_artwork(artist, status=Artwork.Status.APPROVED)
        auction = make_auction(artwork)
        self.buyer = make_buyer()
        auction.place_bid(self.buyer, Decimal('130.00'))
        end_now(auction)
        auction.close_if_ended()
        self.order = Order.objects.get()

    def test_winner_sees_the_notice_with_the_deadline_on_every_page(self):
        self.client.login(username='buyer', password=PASSWORD)
        for url in (reverse('home:index'), reverse('auctions:list')):
            response = self.client.get(url)
            self.assertContains(response, 'You won Low Tide.')
            self.assertContains(response, 'Pay by')
            self.assertContains(response, 'role="status"')

    def test_other_users_and_visitors_see_no_notice(self):
        response = self.client.get(reverse('home:index'))
        self.assertNotContains(response, 'You won')
        make_buyer('rival')
        self.client.login(username='rival', password=PASSWORD)
        response = self.client.get(reverse('home:index'))
        self.assertNotContains(response, 'You won')

    def test_notice_disappears_when_the_order_expires(self):
        Order.objects.filter(pk=self.order.pk).update(
            payment_due_at=timezone.now() - timedelta(minutes=1)
        )
        self.client.login(username='buyer', password=PASSWORD)
        response = self.client.get(reverse('home:index'))
        self.assertNotContains(response, 'You won')


@override_settings(STORAGES=IN_MEMORY_STORAGE)
class BidStatusTests(TestCase):
    """Each auction tells a bidder where they stand, in words (#28)."""

    def setUp(self):
        self.artist = make_artist()
        self.artwork = make_artwork(
            self.artist, status=Artwork.Status.APPROVED
        )
        self.auction = make_auction(
            self.artwork, starting_price=Decimal('100.00')
        )
        self.buyer = make_buyer()
        self.rival = make_buyer('rival')

    def win(self, order_status=None):
        self.auction.place_bid(self.buyer, Decimal('130.00'))
        end_now(self.auction)
        self.auction.close_if_ended()
        if order_status:
            Order.objects.update(status=order_status)

    def test_highest_bidder_in_an_open_auction_is_winning(self):
        self.auction.place_bid(self.buyer, Decimal('100.00'))
        self.assertEqual(self.auction.bid_status_for(self.buyer), 'Winning')

    def test_overtaken_bidder_is_outbid(self):
        self.auction.place_bid(self.buyer, Decimal('100.00'))
        self.auction.place_bid(self.rival, Decimal('120.00'))
        self.assertEqual(self.auction.bid_status_for(self.buyer), 'Outbid')

    def test_winner_waiting_to_pay(self):
        self.win()
        self.assertEqual(
            self.auction.bid_status_for(self.buyer), 'Won · Payment pending'
        )

    def test_winner_who_paid(self):
        self.win(Order.Status.PAID)
        self.assertEqual(
            self.auction.bid_status_for(self.buyer), 'Won · Paid'
        )

    def test_winner_who_did_not_pay_in_time(self):
        self.win(Order.Status.EXPIRED)
        self.assertEqual(
            self.auction.bid_status_for(self.buyer), 'Won · Payment expired'
        )

    def test_bidder_who_did_not_win_lost(self):
        self.auction.place_bid(self.rival, Decimal('100.00'))
        self.win()
        self.assertEqual(self.auction.bid_status_for(self.rival), 'Lost')

    def test_auctions_bid_on_are_listed_once_each(self):
        self.auction.place_bid(self.buyer, Decimal('100.00'))
        self.auction.place_bid(self.rival, Decimal('110.00'))
        self.auction.place_bid(self.buyer, Decimal('120.00'))
        other = make_auction(
            make_artwork(
                self.artist, title='Quiet', status=Artwork.Status.APPROVED
            )
        )
        self.assertEqual(
            list(Auction.objects.bid_on_by(self.buyer)), [self.auction]
        )
        self.assertNotIn(other, Auction.objects.bid_on_by(self.buyer))


@override_settings(STORAGES=IN_MEMORY_STORAGE)
class AuctionResultTests(TestCase):
    """Each auction tells its artist how it ended, in words (#28, #21)."""

    def setUp(self):
        self.artist = make_artist()
        self.artwork = make_artwork(
            self.artist, status=Artwork.Status.APPROVED
        )
        self.auction = make_auction(self.artwork)

    def close_with_a_bid(self, order_status=None):
        self.auction.place_bid(make_buyer(), Decimal('130.00'))
        end_now(self.auction)
        self.auction.close_if_ended()
        if order_status:
            Order.objects.update(status=order_status)

    def test_live(self):
        self.assertEqual(self.auction.result_label, 'Live')

    def test_ended_without_bids_is_unsold(self):
        end_now(self.auction)
        self.auction.close_if_ended()
        self.assertEqual(self.auction.result_label, 'Unsold')

    def test_ended_with_a_winner_awaits_payment(self):
        self.close_with_a_bid()
        self.assertEqual(self.auction.result_label, 'Awaiting payment')

    def test_paid_is_sold(self):
        self.close_with_a_bid(Order.Status.PAID)
        self.assertEqual(self.auction.result_label, 'Sold')

    def test_unpaid_in_time_is_payment_expired(self):
        self.close_with_a_bid(Order.Status.EXPIRED)
        self.assertEqual(self.auction.result_label, 'Payment expired')

    def test_cancelled(self):
        self.auction.status = Auction.Status.CANCELLED
        self.auction.save()
        self.assertEqual(self.auction.result_label, 'Cancelled')


@override_settings(STORAGES=IN_MEMORY_STORAGE)
class AccountBidsAndSalesTests(TestCase):
    """The account page lists the user's own bids and sales (#28, #21)."""

    def setUp(self):
        self.artist = make_artist()
        self.artwork = make_artwork(
            self.artist, status=Artwork.Status.APPROVED
        )
        self.auction = make_auction(self.artwork)
        self.buyer = make_buyer()
        self.url = reverse('accounts:account')

    def test_buyer_sees_their_bids_with_price_and_status(self):
        self.auction.place_bid(self.buyer, Decimal('130.00'))
        self.client.login(username='buyer', password=PASSWORD)
        response = self.client.get(self.url)
        self.assertContains(
            response, '<h2 id="account-bids-heading">Bids</h2>', html=True
        )
        self.assertContains(response, 'Low Tide')
        self.assertContains(response, '€130')
        self.assertContains(response, 'Winning')

    def test_buyer_without_bids_is_told_so(self):
        self.client.login(username='buyer', password=PASSWORD)
        response = self.client.get(self.url)
        self.assertContains(response, 'You have not placed any bids yet.')

    def test_buyer_never_sees_other_peoples_bids(self):
        self.auction.place_bid(make_buyer('rival'), Decimal('130.00'))
        self.client.login(username='buyer', password=PASSWORD)
        response = self.client.get(self.url)
        self.assertNotContains(response, 'Low Tide')

    def test_buyer_without_artist_profile_has_no_sales_section(self):
        self.client.login(username='buyer', password=PASSWORD)
        response = self.client.get(self.url)
        self.assertNotContains(response, 'account-sales-heading')

    def test_artist_sees_their_sales_with_final_price_and_result(self):
        self.auction.place_bid(self.buyer, Decimal('130.00'))
        end_now(self.auction)
        self.client.login(username='artist', password=PASSWORD)
        response = self.client.get(self.url)
        self.assertContains(
            response, '<h2 id="account-sales-heading">Sales</h2>',
            html=True,
        )
        self.assertContains(response, 'Low Tide')
        self.assertContains(response, '€130')
        self.assertContains(response, 'Awaiting payment')

    def test_artist_never_sees_other_artists_sales(self):
        other = make_artist('other')
        make_auction(
            make_artwork(
                other, title='Elsewhere', status=Artwork.Status.APPROVED
            )
        )
        self.client.login(username='artist', password=PASSWORD)
        response = self.client.get(self.url)
        self.assertNotContains(response, 'Elsewhere')

    def test_auction_past_its_end_is_shown_as_closed(self):
        self.auction.place_bid(self.buyer, Decimal('130.00'))
        end_now(self.auction)
        self.client.login(username='buyer', password=PASSWORD)
        response = self.client.get(self.url)
        self.assertContains(response, 'Won · Payment pending')
        self.assertNotContains(response, 'Winning')
