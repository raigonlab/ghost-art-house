"""Tests for the checkout app: closing auctions, orders and deadlines,
the account page that follows bids and sales, and paying with Stripe."""

import hashlib
import hmac
import json
import time
from datetime import timedelta
from decimal import Decimal
from types import SimpleNamespace
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.contrib.messages import get_messages
from django.db import connection
from django.test import TestCase, override_settings
from django.test.utils import CaptureQueriesContext
from django.urls import reverse
from django.utils import timezone

from artworks.models import Artwork
from artworks.tests import (
    IN_MEMORY_STORAGE, PASSWORD, make_artist, make_artwork,
)
from auctions.models import Auction, format_euros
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


# Stripe is never called in tests: its answers are imitated here
FAKE_INTENT = SimpleNamespace(
    id='pi_test_123', client_secret='pi_test_123_secret_abc',
    status='requires_payment_method', amount=15500,
)
STRIPE_TEST_KEYS = {
    'STRIPE_PUBLIC_KEY': 'pk_test_dummy',
    'STRIPE_SECRET_KEY': 'sk_test_dummy',
}
SHIPPING = {
    'full_name': 'Ana Buyer',
    'address_line1': '1 Harbour Street',
    'address_line2': '',
    'city': 'Porto',
    'postcode': '4000-001',
    'country': 'Portugal',
}


def make_won_order(buyer, shipping_price='25.00', **artwork_changes):
    """Return the awaiting order of an auction the buyer won with €130."""
    artist = make_artist(f'artist-{Artwork.objects.count()}')
    artwork = make_artwork(
        artist, status=Artwork.Status.APPROVED,
        shipping_price=shipping_price, **artwork_changes
    )
    auction = make_auction(artwork, starting_price=Decimal('100.00'))
    auction.place_bid(buyer, Decimal('130.00'))
    end_now(auction)
    auction.close_if_ended()
    return auction.order


@override_settings(STORAGES=IN_MEMORY_STORAGE, **STRIPE_TEST_KEYS)
class CheckoutAccessTests(TestCase):
    """Only the winner can pay, and only within 48 hours (#30)."""

    def setUp(self):
        self.buyer = make_buyer()
        self.order = make_won_order(self.buyer)
        self.url = reverse('checkout:shipping', args=[self.order.pk])

    def test_visitor_is_sent_to_log_in(self):
        response = self.client.get(self.url)
        self.assertRedirects(
            response, f'{reverse("accounts:login")}?next={self.url}'
        )

    def test_another_user_cannot_find_the_order(self):
        make_buyer('rival')
        self.client.login(username='rival', password=PASSWORD)
        self.assertEqual(self.client.get(self.url).status_code, 404)

    def test_paid_order_cannot_be_paid_again(self):
        Order.objects.update(status=Order.Status.PAID)
        self.client.login(username='buyer', password=PASSWORD)
        response = self.client.get(self.url, follow=True)
        self.assertRedirects(response, reverse('accounts:account'))
        self.assertContains(response, 'This order is already paid.')

    def test_order_past_its_deadline_cannot_be_paid(self):
        Order.objects.update(
            payment_due_at=timezone.now() - timedelta(minutes=1)
        )
        self.client.login(username='buyer', password=PASSWORD)
        response = self.client.get(self.url, follow=True)
        self.assertRedirects(response, reverse('accounts:account'))
        self.assertContains(response, 'The payment deadline has passed.')

    def test_pending_notice_offers_pay_now(self):
        self.client.login(username='buyer', password=PASSWORD)
        response = self.client.get(reverse('home:index'))
        self.assertContains(response, f'href="{self.url}"')
        self.assertContains(response, 'Pay now')


@override_settings(STORAGES=IN_MEMORY_STORAGE, **STRIPE_TEST_KEYS)
class ShippingStepTests(TestCase):
    """Step one: the total and the shipping address (#30)."""

    def setUp(self):
        self.buyer = make_buyer()
        self.order = make_won_order(self.buyer)
        self.url = reverse('checkout:shipping', args=[self.order.pk])
        self.client.login(username='buyer', password=PASSWORD)

    def test_step_is_a_card_with_the_work(self):
        response = self.client.get(self.url)
        self.assertContains(response, 'class="door receipt"')

    def test_page_shows_the_total_set_by_the_server(self):
        response = self.client.get(self.url)
        self.assertContains(response, 'Low Tide')
        self.assertContains(response, '€130')
        self.assertContains(response, '€25')
        self.assertContains(response, '€155')
        self.assertContains(response, "No buyer's fee")

    def test_order_total_adds_shipping_to_the_winning_bid(self):
        self.assertEqual(self.order.total, Decimal('155.00'))
        self.assertEqual(self.order.total_in_cents, 15500)

    def test_valid_address_is_saved_and_leads_to_payment(self):
        response = self.client.post(self.url, SHIPPING)
        self.assertRedirects(
            response, reverse('checkout:pay', args=[self.order.pk]),
            fetch_redirect_response=False,
        )
        self.order.refresh_from_db()
        self.assertEqual(self.order.city, 'Porto')

    def test_missing_address_shows_errors_and_saves_nothing(self):
        response = self.client.post(self.url, {**SHIPPING, 'city': ''})
        self.assertEqual(response.status_code, 200)
        self.order.refresh_from_db()
        self.assertEqual(self.order.full_name, '')

    def test_address_is_prefilled_from_the_last_order(self):
        Order.objects.filter(pk=self.order.pk).update(
            status=Order.Status.PAID, **SHIPPING
        )
        newer = make_won_order(self.buyer, title='Quiet')
        response = self.client.get(
            reverse('checkout:shipping', args=[newer.pk])
        )
        self.assertContains(response, 'value="1 Harbour Street"')


@override_settings(STORAGES=IN_MEMORY_STORAGE, **STRIPE_TEST_KEYS)
class PaymentStepTests(TestCase):
    """Step two: Stripe's Payment Element, for the server's amount (#30)."""

    def setUp(self):
        self.buyer = make_buyer()
        self.order = make_won_order(self.buyer)
        self.url = reverse('checkout:pay', args=[self.order.pk])
        self.client.login(username='buyer', password=PASSWORD)

    def add_shipping(self):
        Order.objects.filter(pk=self.order.pk).update(**SHIPPING)

    def test_payment_needs_a_shipping_address_first(self):
        response = self.client.get(self.url)
        self.assertRedirects(
            response, reverse('checkout:shipping', args=[self.order.pk])
        )

    @patch('checkout.payments.stripe.PaymentIntent.create')
    def test_step_is_a_card_with_the_work(self, create):
        create.return_value = FAKE_INTENT
        self.add_shipping()
        response = self.client.get(self.url)
        self.assertContains(response, 'class="door receipt"')

    @patch('checkout.payments.stripe.PaymentIntent.create')
    def test_payment_intent_is_created_for_the_server_amount(self, create):
        create.return_value = FAKE_INTENT
        self.add_shipping()
        response = self.client.get(self.url)
        create.assert_called_once()
        kwargs = create.call_args.kwargs
        self.assertEqual(kwargs['amount'], 15500)
        self.assertEqual(kwargs['currency'], 'eur')
        self.assertEqual(kwargs['metadata'], {'order_id': self.order.pk})
        self.order.refresh_from_db()
        self.assertEqual(self.order.stripe_payment_intent_id, 'pi_test_123')
        self.assertContains(
            response, 'data-client-secret="pi_test_123_secret_abc"'
        )
        self.assertContains(response, 'data-public-key="pk_test_dummy"')
        self.assertContains(response, 'https://js.stripe.com/')

    @patch('checkout.payments.stripe.PaymentIntent.retrieve')
    @patch('checkout.payments.stripe.PaymentIntent.create')
    def test_a_second_visit_reuses_the_payment_intent(self, create, retrieve):
        retrieve.return_value = FAKE_INTENT
        self.add_shipping()
        Order.objects.filter(pk=self.order.pk).update(
            stripe_payment_intent_id='pi_test_123'
        )
        self.client.get(self.url)
        create.assert_not_called()
        retrieve.assert_called_once_with('pi_test_123')

    @patch('checkout.payments.stripe.PaymentIntent.create')
    def test_test_mode_shows_the_test_card(self, create):
        create.return_value = FAKE_INTENT
        self.add_shipping()
        response = self.client.get(self.url)
        self.assertContains(response, 'Test mode: pay with the card')
        self.assertContains(response, '4242 4242 4242 4242')

    @override_settings(STRIPE_PUBLIC_KEY='pk_live_dummy')
    @patch('checkout.payments.stripe.PaymentIntent.create')
    def test_live_keys_hide_the_test_card(self, create):
        create.return_value = FAKE_INTENT
        self.add_shipping()
        response = self.client.get(self.url)
        self.assertNotContains(response, '4242 4242 4242 4242')


@override_settings(STORAGES=IN_MEMORY_STORAGE, **STRIPE_TEST_KEYS)
class PaymentReturnTests(TestCase):
    """After Stripe, the buyer hears what happened; only the webhook
    marks the order as paid (#30, #31)."""

    def setUp(self):
        self.buyer = make_buyer()
        self.order = make_won_order(self.buyer)
        Order.objects.filter(pk=self.order.pk).update(
            stripe_payment_intent_id='pi_test_123', **SHIPPING
        )
        self.url = reverse('checkout:complete', args=[self.order.pk])
        self.client.login(username='buyer', password=PASSWORD)

    @patch('checkout.payments.stripe.PaymentIntent.retrieve')
    def test_successful_payment_is_acknowledged_but_not_yet_paid(
        self, retrieve
    ):
        retrieve.return_value = SimpleNamespace(
            id='pi_test_123', status='succeeded'
        )
        response = self.client.get(self.url, follow=True)
        self.assertContains(response, 'Payment received.')
        self.order.refresh_from_db()
        self.assertEqual(self.order.status, Order.Status.AWAITING_PAYMENT)

    @patch('checkout.payments.stripe.PaymentIntent.retrieve')
    def test_failed_payment_explains_and_offers_another_try(self, retrieve):
        retrieve.return_value = SimpleNamespace(
            id='pi_test_123', status='requires_payment_method'
        )
        response = self.client.get(self.url)
        self.assertRedirects(
            response, reverse('checkout:pay', args=[self.order.pk]),
            fetch_redirect_response=False,
        )
        notes = [str(m) for m in get_messages(response.wsgi_request)]
        self.assertIn(
            'Your payment did not go through. Please try again.', notes
        )


WEBHOOK_SECRET = 'whsec_test_dummy'


def signed_event(event_type, intent):
    """
    Return a Stripe event and its signature header, signed the way Stripe
    signs them, so the view's real signature check runs in the tests.
    https://docs.stripe.com/webhooks#verify-manually
    """
    payload = json.dumps({
        'id': 'evt_test_1', 'object': 'event', 'type': event_type,
        'data': {'object': intent},
    })
    timestamp = int(time.time())
    signature = hmac.new(
        WEBHOOK_SECRET.encode(), f'{timestamp}.{payload}'.encode(),
        hashlib.sha256,
    ).hexdigest()
    return payload, f't={timestamp},v1={signature}'


@override_settings(
    STORAGES=IN_MEMORY_STORAGE, STRIPE_WEBHOOK_SECRET=WEBHOOK_SECRET,
    **STRIPE_TEST_KEYS
)
class WebhookTests(TestCase):
    """Only Stripe's signed notice marks an order as paid (#30)."""

    def setUp(self):
        self.order = make_won_order(make_buyer())
        self.order.stripe_payment_intent_id = 'pi_test_123'
        self.order.save()
        self.url = reverse('checkout:webhook')
        # The server asks Stripe again; by default Stripe confirms it
        patcher = patch('checkout.payments.stripe.PaymentIntent.retrieve')
        self.retrieve = patcher.start()
        self.addCleanup(patcher.stop)
        self.retrieve.return_value = SimpleNamespace(
            id='pi_test_123', status='succeeded', amount_received=15500,
        )

    def intent(self, **changes):
        """The PaymentIntent Stripe sends: €130 bid plus €25 shipping."""
        intent = {
            'id': 'pi_test_123', 'object': 'payment_intent',
            'amount_received': 15500, 'status': 'succeeded',
        }
        intent.update(changes)
        return intent

    def send(self, event_type='payment_intent.succeeded', **changes):
        payload, header = signed_event(event_type, self.intent(**changes))
        return self.client.post(
            self.url, payload, content_type='application/json',
            HTTP_STRIPE_SIGNATURE=header,
        )

    def test_signed_success_marks_the_order_paid(self):
        response = self.send()
        self.assertEqual(response.status_code, 200)
        self.order.refresh_from_db()
        self.assertEqual(self.order.status, Order.Status.PAID)
        self.assertIsNotNone(self.order.paid_at)

    def test_repeated_notice_changes_nothing(self):
        self.send()
        self.order.refresh_from_db()
        first_paid_at = self.order.paid_at
        response = self.send()
        self.assertEqual(response.status_code, 200)
        self.order.refresh_from_db()
        self.assertEqual(self.order.status, Order.Status.PAID)
        self.assertEqual(self.order.paid_at, first_paid_at)

    def test_forged_signature_is_refused(self):
        payload, header = signed_event(
            'payment_intent.succeeded', self.intent()
        )
        response = self.client.post(
            self.url, payload, content_type='application/json',
            HTTP_STRIPE_SIGNATURE=header[:-4] + 'abcd',
        )
        self.assertEqual(response.status_code, 400)
        self.order.refresh_from_db()
        self.assertEqual(self.order.status, Order.Status.AWAITING_PAYMENT)

    def test_notice_without_signature_is_refused(self):
        payload, _ = signed_event('payment_intent.succeeded', self.intent())
        response = self.client.post(
            self.url, payload, content_type='application/json',
        )
        self.assertEqual(response.status_code, 400)
        self.order.refresh_from_db()
        self.assertEqual(self.order.status, Order.Status.AWAITING_PAYMENT)

    def test_amount_different_from_the_total_is_not_paid(self):
        # The amount Stripe confirms is the one that counts
        self.retrieve.return_value = SimpleNamespace(
            id='pi_test_123', status='succeeded', amount_received=100,
        )
        response = self.send(amount_received=100)
        self.assertEqual(response.status_code, 200)
        self.order.refresh_from_db()
        self.assertEqual(self.order.status, Order.Status.AWAITING_PAYMENT)

    def test_unknown_payment_changes_nothing(self):
        response = self.send(id='pi_someone_else')
        self.assertEqual(response.status_code, 200)
        self.order.refresh_from_db()
        self.assertEqual(self.order.status, Order.Status.AWAITING_PAYMENT)

    def test_other_events_are_acknowledged_and_ignored(self):
        response = self.send(
            'payment_intent.payment_failed', status='requires_payment_method'
        )
        self.assertEqual(response.status_code, 200)
        self.order.refresh_from_db()
        self.assertEqual(self.order.status, Order.Status.AWAITING_PAYMENT)

    def test_payment_confirmed_after_the_deadline_still_counts(self):
        # The buyer paid in time; Stripe's notice arrived a little later
        self.order.status = Order.Status.EXPIRED
        self.order.save()
        self.send()
        self.order.refresh_from_db()
        self.assertEqual(self.order.status, Order.Status.PAID)

    def test_signed_notice_stripe_does_not_confirm_is_not_paid(self):
        # A leaked webhook secret could sign a fake notice; Stripe itself
        # still says the payment did not succeed, so nothing changes
        self.retrieve.return_value = SimpleNamespace(
            id='pi_test_123', status='requires_payment_method',
            amount_received=0,
        )
        response = self.send()
        self.assertEqual(response.status_code, 200)
        self.retrieve.assert_called_once_with('pi_test_123')
        self.order.refresh_from_db()
        self.assertEqual(self.order.status, Order.Status.AWAITING_PAYMENT)

    def test_get_is_not_allowed(self):
        self.assertEqual(self.client.get(self.url).status_code, 405)

    def test_paid_order_ends_the_notice_and_reads_sold(self):
        self.send()
        self.client.force_login(self.order.buyer)
        response = self.client.get(reverse('home:index'))
        self.assertNotContains(response, 'Pay now')
        auction = Auction.objects.get(pk=self.order.auction_id)
        self.assertEqual(auction.result_label, 'Sold')


def make_paid_order(buyer):
    """Return an order the buyer won, addressed and paid."""
    order = make_won_order(buyer)
    for field, value in SHIPPING.items():
        setattr(order, field, value)
    order.status = Order.Status.PAID
    order.paid_at = timezone.now()
    order.save()
    return order


@override_settings(STORAGES=IN_MEMORY_STORAGE)
class PurchasePageTests(TestCase):
    """After paying, the buyer has a page with the order and its
    certificate of authenticity (#32)."""

    def setUp(self):
        self.buyer = make_buyer()
        self.order = make_paid_order(self.buyer)
        self.url = reverse('checkout:purchase', args=[self.order.pk])

    def test_visitor_is_sent_to_log_in(self):
        response = self.client.get(self.url)
        self.assertRedirects(
            response, f'{reverse("accounts:login")}?next={self.url}'
        )

    def test_buyer_sees_order_and_shipping_details(self):
        self.client.force_login(self.buyer)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        for text in (
            'Low Tide', '€130', '€25', '€155', 'Ana Buyer',
            '1 Harbour Street', 'Porto', '4000-001', 'Portugal',
            'within 5 working days',
        ):
            self.assertContains(response, text)

    def test_page_has_a_certificate_of_authenticity(self):
        self.client.force_login(self.buyer)
        response = self.client.get(self.url)
        self.assertContains(response, 'Certificate of authenticity')
        for text in (
            self.order.auction.artwork.artist.display_name,
            'Oil on canvas', '60 × 80 × 3 cm', '2026', 'Signed',
        ):
            self.assertContains(response, text)

    def test_purchase_is_a_card_with_the_work_and_a_certificate(self):
        self.client.force_login(self.buyer)
        response = self.client.get(self.url)
        self.assertContains(response, 'class="door receipt"')
        self.assertContains(response, 'class="receipt-picture"')
        self.assertContains(response, 'class="door certificate"')

    def test_another_user_cannot_find_the_purchase(self):
        self.client.force_login(make_buyer('someone-else'))
        self.assertEqual(self.client.get(self.url).status_code, 404)

    def test_unpaid_order_has_no_purchase_page(self):
        self.order.status = Order.Status.AWAITING_PAYMENT
        self.order.save()
        self.client.force_login(self.buyer)
        self.assertEqual(self.client.get(self.url).status_code, 404)

    def test_account_page_links_a_paid_win_to_its_purchase(self):
        self.client.force_login(self.buyer)
        response = self.client.get(reverse('accounts:account'))
        self.assertContains(response, f'href="{self.url}"')


@override_settings(STORAGES=IN_MEMORY_STORAGE)
class SaleShippingTests(TestCase):
    """The artist sees where to send a sold artwork, once it is paid,
    and only for their own sales (#22)."""

    def setUp(self):
        self.order = make_paid_order(make_buyer())
        self.artist = self.order.auction.artwork.artist.user
        self.url = reverse('checkout:sale', args=[self.order.pk])

    def test_visitor_is_sent_to_log_in(self):
        response = self.client.get(self.url)
        self.assertRedirects(
            response, f'{reverse("accounts:login")}?next={self.url}'
        )

    def test_sale_is_the_same_card_with_the_work(self):
        self.client.force_login(self.artist)
        response = self.client.get(self.url)
        self.assertContains(response, 'class="door receipt"')
        self.assertContains(response, 'class="receipt-picture"')

    def test_artist_sees_where_to_send_a_paid_sale(self):
        self.client.force_login(self.artist)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        for text in (
            'Low Tide', 'Ana Buyer', '1 Harbour Street', '4000-001',
            'Porto', 'Portugal', 'within 5 working days',
        ):
            self.assertContains(response, text)

    def test_unpaid_sale_shows_no_address(self):
        self.order.status = Order.Status.AWAITING_PAYMENT
        self.order.save()
        self.client.force_login(self.artist)
        self.assertEqual(self.client.get(self.url).status_code, 404)

    def test_another_artist_cannot_find_the_sale(self):
        self.client.force_login(make_artist('other-artist'))
        self.assertEqual(self.client.get(self.url).status_code, 404)

    def test_buyer_cannot_open_the_artists_page(self):
        self.client.force_login(self.order.buyer)
        self.assertEqual(self.client.get(self.url).status_code, 404)

    def test_account_page_links_a_paid_sale_to_its_shipping_details(self):
        self.client.force_login(self.artist)
        response = self.client.get(reverse('accounts:account'))
        self.assertContains(response, f'href="{self.url}"')

    def test_account_page_shows_no_link_before_payment(self):
        self.order.status = Order.Status.AWAITING_PAYMENT
        self.order.save()
        self.client.force_login(self.artist)
        response = self.client.get(reverse('accounts:account'))
        self.assertNotContains(response, f'href="{self.url}"')
        self.assertNotContains(response, '1 Harbour Street')


@override_settings(STORAGES=IN_MEMORY_STORAGE)
class OrderAdminTests(TestCase):
    """The curator sees every order and its payment status in the admin
    panel, and can never change or delete one (#38)."""

    def setUp(self):
        self.order = make_paid_order(make_buyer())
        self.client.force_login(
            User.objects.create_superuser(
                username='curator', password=PASSWORD
            )
        )
        self.changelist = reverse('admin:checkout_order_changelist')
        self.change = reverse(
            'admin:checkout_order_change', args=[self.order.pk]
        )

    def test_orders_are_listed_with_their_payment_status(self):
        response = self.client.get(self.changelist)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Low Tide')
        self.assertContains(response, 'Paid')

    def test_orders_can_be_filtered_by_status(self):
        response = self.client.get(self.changelist + '?status__exact=paid')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Low Tide')

    def test_order_page_shows_the_shipping_address(self):
        response = self.client.get(self.change)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, '1 Harbour Street')

    def test_orders_cannot_be_added(self):
        response = self.client.get(reverse('admin:checkout_order_add'))
        self.assertEqual(response.status_code, 403)

    def test_orders_cannot_be_changed(self):
        response = self.client.post(self.change, {'status': 'expired'})
        self.assertEqual(response.status_code, 403)
        self.order.refresh_from_db()
        self.assertEqual(self.order.status, Order.Status.PAID)

    def test_orders_cannot_be_deleted(self):
        response = self.client.get(
            reverse('admin:checkout_order_delete', args=[self.order.pk])
        )
        self.assertEqual(response.status_code, 403)
        self.assertTrue(Order.objects.filter(pk=self.order.pk).exists())


@override_settings(STORAGES=IN_MEMORY_STORAGE, **STRIPE_TEST_KEYS)
class EmptyShipsFromTests(TestCase):
    """An artwork saved before "Ships from" existed has no country; no page
    may then read "shipping from" followed by nothing (fix)."""

    def setUp(self):
        self.buyer = make_buyer()
        self.order = make_paid_order(self.buyer)
        self.artwork = self.order.auction.artwork
        self.artwork.ships_from = ''
        self.artwork.save()
        self.client.force_login(self.buyer)

    def test_artwork_page_leaves_out_an_empty_country(self):
        response = self.client.get(
            reverse('artworks:detail', args=[self.artwork.pk])
        )
        self.assertContains(
            response, '<dt>Shipping</dt><dd>€25</dd>', html=True
        )
        self.assertNotContains(response, ' from \n')
        self.assertNotContains(response, 'from <')

    def test_free_shipping_leaves_out_an_empty_country(self):
        self.artwork.shipping_price = Decimal('0')
        self.artwork.save()
        response = self.client.get(
            reverse('artworks:detail', args=[self.artwork.pk])
        )
        self.assertContains(
            response, '<dt>Shipping</dt><dd>Free</dd>', html=True
        )
        self.assertNotContains(response, 'Free, from')

    def test_bid_confirmation_leaves_out_an_empty_country(self):
        auction = make_auction(
            make_artwork(
                make_artist('quiet-artist'), status=Artwork.Status.APPROVED,
                ships_from='',
            ),
            starting_price=Decimal('100.00'),
        )
        response = self.client.post(
            reverse('auctions:bid', args=[auction.pk]), {'amount': '130'}
        )
        self.assertContains(response, 'Plus €25 shipping.')

    def test_purchase_page_leaves_out_an_empty_country(self):
        response = self.client.get(
            reverse('checkout:purchase', args=[self.order.pk])
        )
        self.assertNotContains(response, 'Shipping from')
        self.assertNotContains(response, 'artwork from  within')
        self.assertContains(response, 'sends the artwork within 5 working')


FRAMED = {'framing_price': '40.00', 'framing_days': 7}


@override_settings(STORAGES=IN_MEMORY_STORAGE, **STRIPE_TEST_KEYS)
class FramingChoiceTests(TestCase):
    """The buyer chooses framed or unframed at checkout; the server sets
    the total and the order keeps the choice (#41)."""

    def setUp(self):
        self.buyer = make_buyer()
        self.client.login(username='buyer', password=PASSWORD)

    def shipping_url(self, order):
        return reverse('checkout:shipping', args=[order.pk])

    def choose(self, order, framing):
        self.client.post(
            self.shipping_url(order), {**SHIPPING, 'framing': framing}
        )
        order.refresh_from_db()

    def test_no_choice_when_the_artist_does_not_offer_framing(self):
        order = make_won_order(self.buyer)
        response = self.client.get(self.shipping_url(order))
        self.assertNotContains(response, 'name="framing"')

    def test_choice_shows_the_total_and_dispatch_of_each_option(self):
        order = make_won_order(self.buyer, **FRAMED)
        response = self.client.get(self.shipping_url(order))
        self.assertContains(response, 'name="framing"')
        self.assertContains(response, '€155')
        self.assertContains(response, '€195')
        self.assertContains(response, 'within 5 working days')
        self.assertContains(response, 'within 12 working days')

    def test_choice_is_required_when_framing_is_offered(self):
        order = make_won_order(self.buyer, **FRAMED)
        response = self.client.post(self.shipping_url(order), SHIPPING)
        self.assertEqual(response.status_code, 200)
        order.refresh_from_db()
        self.assertEqual(order.full_name, '')

    def test_order_copies_dispatch_days_when_the_auction_closes(self):
        order = make_won_order(self.buyer, **FRAMED)
        self.assertFalse(order.framed)
        self.assertEqual(order.framing_price, Decimal('0'))
        self.assertEqual(order.dispatch_days, 5)

    def test_framed_adds_the_frame_price_and_days(self):
        order = make_won_order(self.buyer, **FRAMED)
        self.choose(order, 'framed')
        self.assertTrue(order.framed)
        self.assertEqual(order.framing_price, Decimal('40.00'))
        self.assertEqual(order.dispatch_days, 12)
        self.assertEqual(order.total, Decimal('195.00'))
        self.assertEqual(order.total_in_cents, 19500)

    def test_unframed_keeps_the_winning_bid_and_shipping(self):
        order = make_won_order(self.buyer, **FRAMED)
        self.choose(order, 'framed')
        self.choose(order, 'unframed')
        self.assertFalse(order.framed)
        self.assertEqual(order.framing_price, Decimal('0'))
        self.assertEqual(order.dispatch_days, 5)
        self.assertEqual(order.total, Decimal('155.00'))

    def test_a_frame_cannot_be_forced_when_it_is_not_offered(self):
        order = make_won_order(self.buyer)
        self.choose(order, 'framed')
        self.assertFalse(order.framed)
        self.assertEqual(order.total, Decimal('155.00'))

    def test_order_keeps_its_frame_price_if_the_artist_changes_it(self):
        order = make_won_order(self.buyer, **FRAMED)
        self.choose(order, 'framed')
        Artwork.objects.update(framing_price=Decimal('90.00'))
        order.refresh_from_db()
        self.assertEqual(order.total, Decimal('195.00'))

    def test_summary_lists_the_frame(self):
        order = make_won_order(self.buyer, **FRAMED)
        self.choose(order, 'framed')
        response = self.client.get(self.shipping_url(order))
        self.assertContains(response, 'Frame')
        self.assertContains(response, '€40')

    @patch('checkout.payments.stripe.PaymentIntent.modify')
    @patch('checkout.payments.stripe.PaymentIntent.retrieve')
    def test_a_changed_choice_updates_the_payment_amount(
        self, retrieve, modify
    ):
        order = make_won_order(self.buyer, **FRAMED)
        Order.objects.filter(pk=order.pk).update(
            stripe_payment_intent_id='pi_test_123'
        )
        self.choose(order, 'framed')
        retrieve.return_value = SimpleNamespace(
            id='pi_test_123', client_secret='pi_test_123_secret_abc',
            amount=15500,
        )
        modify.return_value = retrieve.return_value
        self.client.get(reverse('checkout:pay', args=[order.pk]))
        modify.assert_called_once_with('pi_test_123', amount=19500)

    @patch('checkout.payments.stripe.PaymentIntent.modify')
    @patch('checkout.payments.stripe.PaymentIntent.retrieve')
    def test_an_unchanged_amount_is_not_sent_again(self, retrieve, modify):
        order = make_won_order(self.buyer)
        Order.objects.filter(pk=order.pk).update(
            stripe_payment_intent_id='pi_test_123', **SHIPPING
        )
        retrieve.return_value = SimpleNamespace(
            id='pi_test_123', client_secret='pi_test_123_secret_abc',
            amount=15500,
        )
        self.client.get(reverse('checkout:pay', args=[order.pk]))
        modify.assert_not_called()

    def test_purchase_page_shows_the_frame_and_its_dispatch_time(self):
        order = make_won_order(self.buyer, **FRAMED)
        self.choose(order, 'framed')
        Order.objects.filter(pk=order.pk).update(status=Order.Status.PAID)
        response = self.client.get(
            reverse('checkout:purchase', args=[order.pk])
        )
        self.assertContains(response, 'Frame')
        self.assertContains(response, 'within 12 working days')


@override_settings(STORAGES=IN_MEMORY_STORAGE, **STRIPE_TEST_KEYS)
class ThousandsSeparatorTests(TestCase):
    """Prices of €1,000 or more are grouped with a comma, so they read
    at a glance; the bid field keeps a plain number."""

    def setUp(self):
        self.buyer = make_buyer()

    def big_order(self):
        """An awaiting order won with €1,500, shipping €25."""
        order = make_won_order(self.buyer)
        order.amount = Decimal('1500.00')
        order.save()
        return order

    def test_format_euros_groups_thousands(self):
        self.assertEqual(format_euros(Decimal('1170')), '€1,170')
        self.assertEqual(format_euros(Decimal('1170.50')), '€1,170.50')

    def test_artwork_page_groups_the_current_price(self):
        artwork = make_artwork(make_artist(), status=Artwork.Status.APPROVED)
        make_auction(artwork, starting_price=Decimal('1200.00'))
        # Logged in, so the page shows the bid field
        self.client.login(username='buyer', password=PASSWORD)
        response = self.client.get(
            reverse('artworks:detail', args=[artwork.pk])
        )
        self.assertContains(response, '€1,200')
        # The bid field takes a plain number, never a grouped one
        self.assertContains(response, 'value="1200"')

    def test_checkout_groups_the_total(self):
        order = self.big_order()
        self.client.login(username='buyer', password=PASSWORD)
        response = self.client.get(
            reverse('checkout:shipping', args=[order.pk])
        )
        self.assertContains(response, '€1,525')

    def test_ghost_groups_the_final_price(self):
        order = self.big_order()
        order.status = Order.Status.PAID
        order.save()
        response = self.client.get('/')
        self.assertContains(response, 'Sold · €1,500')


@override_settings(STORAGES=IN_MEMORY_STORAGE)
class CommissionTests(TestCase):
    """
    The house keeps 5% of the winning bid, never more; shipping and the
    frame go to the artist in full, and the buyer pays no fee. The rule
    lives in the order, so every page shows the same figures.
    """

    def setUp(self):
        self.order = make_paid_order(make_buyer())

    def test_commission_is_five_percent_of_the_winning_bid(self):
        self.assertEqual(self.order.amount, Decimal('130.00'))
        self.assertEqual(self.order.commission, Decimal('6.50'))

    def test_commission_is_rounded_to_the_cent(self):
        self.order.amount = Decimal('133.33')
        self.assertEqual(self.order.commission, Decimal('6.67'))

    def test_artist_receives_the_rest_with_shipping_and_frame(self):
        self.order.framing_price = Decimal('60.00')
        # €130 − €6.50, plus €25 shipping and €60 for the frame
        self.assertEqual(self.order.artist_receives, Decimal('208.50'))

    def test_the_buyer_pays_no_fee(self):
        self.assertEqual(
            self.order.total,
            self.order.amount + self.order.shipping_price,
        )

    def test_sale_page_shows_the_artist_what_they_receive(self):
        self.client.force_login(self.order.auction.artwork.artist.user)
        response = self.client.get(
            reverse('checkout:sale', args=[self.order.pk])
        )
        self.assertContains(response, 'Commission, 5%')
        self.assertContains(response, '−€6.50')
        self.assertContains(response, 'You receive')
        self.assertContains(response, '€148.50')
