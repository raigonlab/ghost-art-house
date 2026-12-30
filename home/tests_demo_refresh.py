"""Tests for the demo that renews itself while the site is visited, so an
assessor who comes weeks after the last deploy still finds live auctions
and Hook waiting for collector-a's payment."""

import os
from datetime import timedelta
from unittest.mock import patch

from django.core.cache import cache
from django.test import TestCase, override_settings
from django.utils import timezone

from artworks.tests import IN_MEMORY_STORAGE
from checkout.models import Order
from home.tests_refresh_demo import DemoTestCase
from home.tests_seed_demo import DEMO_ENV


def hook_orders():
    return Order.objects.filter(
        auction__artwork__title='Hook',
        status__in=[
            Order.Status.AWAITING_PAYMENT, Order.Status.EXPIRED,
        ],
    )


@override_settings(STORAGES=IN_MEMORY_STORAGE)
@patch.dict(os.environ, DEMO_ENV)
class DemoAutoRefreshTests(DemoTestCase):
    """Once an hour at most, a visit renews the demo when Hook's payment
    has less than a day left; only when the setting turns it on."""

    def setUp(self):
        super().setUp()
        # As a deploy leaves it: Hook waiting for collector-a's payment
        self.refresh()
        cache.clear()

    def hook_due_in(self, hours):
        due = timezone.now() + timedelta(hours=hours)
        hook_orders().update(payment_due_at=due)
        return due

    def hook_waiting(self):
        return hook_orders().get(status=Order.Status.AWAITING_PAYMENT)

    def test_off_unless_the_setting_turns_it_on(self):
        due = self.hook_due_in(1)
        self.client.get('/')
        self.assertEqual(self.hook_waiting().payment_due_at, due)

    @override_settings(DEMO_AUTO_REFRESH=True)
    def test_renews_when_the_payment_has_under_a_day_left(self):
        self.hook_due_in(1)
        self.client.get('/')
        self.assertGreater(
            self.hook_waiting().payment_due_at,
            timezone.now() + timedelta(hours=40),
        )

    @override_settings(DEMO_AUTO_REFRESH=True)
    def test_renews_a_payment_already_past_its_deadline(self):
        self.hook_due_in(-5)
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertGreater(
            self.hook_waiting().payment_due_at, timezone.now()
        )

    @override_settings(DEMO_AUTO_REFRESH=True)
    def test_leaves_a_fresh_demo_alone(self):
        due = self.hook_due_in(40)
        self.client.get('/')
        self.assertEqual(self.hook_waiting().payment_due_at, due)

    @override_settings(DEMO_AUTO_REFRESH=True)
    @override_settings(DEMO_AUTO_REFRESH=True)
    def test_hook_waits_again_once_collector_a_has_paid(self):
        hook_orders().update(
            status=Order.Status.PAID, paid_at=timezone.now()
        )
        self.client.get('/')
        self.assertGreater(
            self.hook_waiting().payment_due_at,
            timezone.now() + timedelta(hours=40),
        )

    def test_looks_once_an_hour_at_most(self):
        self.client.get('/')
        due = self.hook_due_in(1)
        self.client.get('/')
        self.assertEqual(self.hook_waiting().payment_due_at, due)


@override_settings(DEMO_AUTO_REFRESH=True)
class DemoAutoRefreshWithoutDemoTests(TestCase):
    """A site with no demo data is never troubled by the setting."""

    def setUp(self):
        cache.clear()

    def test_pages_still_open(self):
        self.assertEqual(self.client.get('/').status_code, 200)
