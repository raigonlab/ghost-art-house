"""
refresh_demo: give the demo auctions new end dates, so the assessor never
finds the site with every auction over. Run before the assessment, or on
each deploy after seed_demo.

Only the demo artworks change, and only through the models' own rules:
1. ended demo auctions are closed, and unpaid wins past their deadline
   lapse, exactly as a page request would do;
2. open demo auctions get a new end, keeping their bids;
3. demo artworks free to be auctioned again are relisted in the state
   seed_demo gave them;
4. Hook is always left waiting for collector-a's payment, with a fresh
   48 hours, so the assessor can try the "Pay now" notice and checkout.
   Once collector-a has paid for it, the demo purchase is removed and
   Hook waits again, so anyone may try the payment. If a real user has
   bid on it or bought it, it is left to them.
5. A site seeded when Knot was the demo sale moves the sale to Pillar
   once: Knot's demo sale is removed and both are put in their demo
   state. Never if a real user bought Knot or bid on Pillar.
Paid sales (except collector-a's demo purchase of Hook), payments still
within their deadline, pending artworks and other users' auctions are
left as they are.

Usage: python manage.py refresh_demo
"""

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from artworks.models import Artwork
from auctions.models import Auction, Bid
from checkout.models import Order
from home.management.commands.seed_demo import (
    ARTISTS, ARTWORKS, COLLECTORS, MARKER_USERNAME,
    Command as SeedCommand,
)

User = get_user_model()

# The demo artwork kept waiting for collector-a's payment
PAY_NOW_TITLE = 'Hook'

# The demo sale was Knot until 21 Dec 2026, then Pillar, so Knot, a
# favourite, hangs as itself and not as a ghost
OLD_SALE_TITLE = 'Knot'
SALE_TITLE = 'Pillar'


class Command(BaseCommand):
    help = 'Give the demo auctions new end dates (safe to run again).'

    def handle(self, *args, **options):
        if not User.objects.filter(username=MARKER_USERNAME).exists():
            raise CommandError('No demo data: run seed_demo first.')

        seed = SeedCommand()
        collectors = [User.objects.get(username=name) for name in COLLECTORS]
        demo = Artwork.objects.filter(
            artist__user__username__in=ARTISTS
        )
        report = {
            'Sale moved': [], 'Extended': [], 'Relisted': [],
            'Waiting for payment': [], 'Left as they are': [],
        }

        # All or nothing: an error halfway leaves the database untouched
        with transaction.atomic():
            # 1. Bring every demo auction and order up to date
            for auction in Auction.objects.filter(artwork__in=demo):
                auction.close_if_ended()
            Order.objects.filter(
                auction__artwork__in=demo
            ).expire_overdue()

            # 5. Done before the loop, which then relists both artworks
            if self.move_old_sale(demo, collectors):
                report['Sale moved'].append(
                    f'{OLD_SALE_TITLE} to {SALE_TITLE}'
                )

            for entry in ARTWORKS:
                artwork = demo.get(
                    title=entry['title'],
                    artist__user__username=entry['artist'],
                )
                if entry['title'] == PAY_NOW_TITLE:
                    action = self.keep_waiting_for_payment(
                        artwork, entry, seed, collectors
                    )
                elif entry['state'] == 'pending':
                    action = 'Left as they are'
                elif artwork.has_live_auction():
                    # 2. Still open: only the end moves
                    live = artwork.auctions.get(status=Auction.Status.LIVE)
                    Auction.objects.filter(pk=live.pk).update(
                        ends_at=seed.ends_at_for(artwork, entry['state'])
                    )
                    action = 'Extended'
                elif artwork.can_be_auctioned():
                    # 3. Free again: a new auction in its demo state
                    seed.set_state(artwork, entry, collectors)
                    action = 'Relisted'
                else:
                    action = 'Left as they are'
                report[action].append(entry['title'])

        for action, titles in report.items():
            self.stdout.write(f'{action}: {", ".join(titles) or "none"}')

    def keep_waiting_for_payment(self, artwork, entry, seed, collectors):
        """
        Leave the artwork waiting for collector-a's payment, and say what
        was done. A real user's bid or win is never taken away.
        """
        self.remove_demo_purchase(artwork, collectors)
        order = Order.objects.filter(
            auction__artwork=artwork,
            status=Order.Status.AWAITING_PAYMENT,
        ).first()
        if order:
            if order.buyer != collectors[0]:
                return 'Left as they are'
            # A fresh deadline, as if the auction had just ended
            Order.objects.filter(pk=order.pk).update(
                payment_due_at=timezone.now() + Order.PAYMENT_WINDOW
            )
            return 'Waiting for payment'

        live = artwork.auctions.filter(status=Auction.Status.LIVE).first()
        if live:
            real_bids = live.bids.exclude(bidder__in=collectors)
            if real_bids.exists():
                Auction.objects.filter(pk=live.pk).update(
                    ends_at=seed.ends_at_for(artwork, 'live')
                )
                return 'Extended'
            live.status = Auction.Status.CANCELLED
            live.save(update_fields=['status'])

        if artwork.can_be_auctioned():
            # A new auction, won by collector-a and closed at once
            pay_now = dict(entry, state='awaiting_payment')
            seed.set_state(artwork, pay_now, collectors)
            return 'Waiting for payment'
        return 'Left as they are'

    def remove_demo_purchase(self, artwork, collectors):
        """
        Remove collector-a's paid demo purchase of this artwork, so it can
        wait for payment again. A purchase by a real user, or an auction
        a real user bid on, is never touched.
        """
        order = Order.objects.filter(
            auction__artwork=artwork,
            status=Order.Status.PAID,
            buyer=collectors[0],
        ).first()
        if order is None:
            return
        auction = order.auction
        if auction.bids.exclude(bidder__in=collectors).exists():
            return
        # Order, then bids, then auction: each protects the next one
        order.delete()
        auction.bids.all().delete()
        auction.delete()

    def move_old_sale(self, demo, collectors):
        """
        Remove Knot's demo sale and stop Pillar's demo auction, so the
        loop puts Knot back on sale and sells Pillar. Only demo data is
        removed: nothing happens if a real user bought Knot or bid on
        Pillar, or if the sale has already moved. Says whether it moved.
        """
        old_order = Order.objects.filter(
            auction__artwork__in=demo,
            auction__artwork__title=OLD_SALE_TITLE,
            status=Order.Status.PAID,
            buyer=collectors[1],
        ).first()
        if old_order is None:
            return False
        pillar = demo.get(title=SALE_TITLE)
        if pillar.auctions.filter(order__isnull=False).exists():
            return False
        if Bid.objects.filter(auction__artwork=pillar).exclude(
            bidder__in=collectors
        ).exists():
            return False
        old_auction = old_order.auction
        if old_auction.bids.exclude(bidder__in=collectors).exists():
            return False
        # Order, then bids, then auction: each protects the next one
        old_order.delete()
        old_auction.bids.all().delete()
        old_auction.delete()
        pillar.auctions.filter(status=Auction.Status.LIVE).update(
            status=Auction.Status.CANCELLED
        )
        return True
