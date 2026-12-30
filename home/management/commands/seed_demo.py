"""
seed_demo: fill an empty site with demo accounts, artworks and auctions in
every state, so the assessor sees a full site and manual tests are easy to
repeat. Everything is created through the models' own methods, so the demo
follows the same rules as real users.

Passwords come from the environment, never from the code:
DEMO_PASSWORD for the artists and collectors (shared in the README) and
DEMO_ADMIN_PASSWORD for the curator (given privately to the assessor).

Usage: python manage.py seed_demo [--images PATH]
Management commands:
https://docs.djangoproject.com/en/5.2/howto/custom-management-commands/
"""

import os
from datetime import timedelta
from decimal import Decimal
from pathlib import Path

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.files import File
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from accounts.models import ArtistProfile
from artworks.models import Artwork
from auctions.models import Auction
from checkout.models import Order

User = get_user_model()

# The first demo account: if it exists, the demo has already been created
MARKER_USERNAME = 'rai'

ARTISTS = {
    'rai': {
        'display_name': 'Rai',
        'bio': 'Artist and designer. Digital charcoal drawings, printed on '
               'cotton rag paper.',
        'portrait': 'portrait-rai.jpg',
    },
    'edna-lima': {
        'display_name': 'Edna Lima',
        'bio': 'Painter working in oil and acrylic on canvas.',
        'portrait': 'portrait-edna-lima.jpg',
    },
}
COLLECTORS = ['collector-a', 'collector-b']

# Details shared by all of Rai's prints
RAI_PRINT = {
    'medium': 'Giclée print of a digital charcoal drawing, on cotton rag '
              'paper',
    'height_cm': 59, 'width_cm': 42, 'depth_cm': None,
    'signed': True, 'year': 2025,
    'shipping_price': Decimal('25'), 'ships_from': 'Switzerland',
    'dispatch_days': 5,
    'framing_price': Decimal('60'), 'framing_days': 5,
}
# Details shared by all of Edna Lima's paintings
EDNA_PAINTING = {
    'depth_cm': 3, 'signed': True, 'year': 2024,
    'shipping_price': Decimal('90'), 'ships_from': 'Brazil',
    'dispatch_days': 10,
    'framing_price': None, 'framing_days': None,
}

# Each artwork, its image and the state its auction is left in
ARTWORKS = [
    {
        'artist': 'rai', 'image': 'rai-01.jpg', 'title': 'Crossing',
        'price': 180, 'state': 'live_with_bids',
        'description': 'Two heavy strokes cross and press into each other, '
                       'the charcoal grain left raw.',
        'alt_text': 'Dense black charcoal strokes crossing at the centre '
                    'of white paper.',
        **RAI_PRINT,
    },
    {
        'artist': 'rai', 'image': 'rai-02.jpg', 'title': 'Hook',
        'price': 150, 'state': 'live',
        'description': 'A single gesture that bends and fades, most of the '
                       'sheet left empty.',
        'alt_text': 'One curved black stroke, like a hook, fading downward '
                    'on white paper.',
        **RAI_PRINT,
    },
    {
        'artist': 'rai', 'image': 'rai-03.jpg', 'title': 'Cairn',
        'price': 180, 'state': 'ending_soon',
        'description': 'Stacked marks rise like a pile of stones on a path.',
        'alt_text': 'Grey and black charcoal bands stacked into a narrowing '
                    'tower.',
        **RAI_PRINT,
    },
    {
        'artist': 'rai', 'image': 'rai-04.jpg', 'title': 'Knot',
        'price': 200, 'state': 'live',
        'description': 'A thick loop folds back on itself and closes.',
        'alt_text': 'A heavy black charcoal loop folded into a knot on '
                    'white paper.',
        **RAI_PRINT,
    },
    {
        'artist': 'rai', 'image': 'rai-05.jpg', 'title': 'Bust',
        'price': 220, 'state': 'pending',
        'description': 'A head and shoulders built from smudged charcoal, '
                       'without features.',
        'alt_text': 'A charcoal silhouette of a head and shoulders, softly '
                    'smudged.',
        **RAI_PRINT,
    },
    {
        'artist': 'edna-lima', 'image': 'edna-01.jpg', 'title': 'Green Eye',
        'price': 900, 'state': 'live_with_bids',
        'medium': 'Oil on canvas', 'height_cm': 100, 'width_cm': 80,
        'description': 'A face in close-up, where the paint runs like '
                       'tears.',
        'alt_text': "A woman's face in close-up: one green eye, red lips, "
                    'and paint running down like tears.',
        **EDNA_PAINTING,
    },
    {
        'artist': 'edna-lima', 'image': 'edna-02.jpg',
        'title': 'Blue Portrait', 'price': 850, 'state': 'live',
        'medium': 'Oil on canvas', 'height_cm': 90, 'width_cm': 70,
        'description': 'A portrait built from blocks of colour and cut by '
                       'light.',
        'alt_text': 'A face painted in blocks of blue, orange and red, '
                    'crossed by white diagonal lines.',
        **EDNA_PAINTING,
    },
    {
        'artist': 'edna-lima', 'image': 'edna-03.jpg',
        'title': 'Violin in Blue', 'price': 700, 'state': 'live_with_bids',
        'medium': 'Acrylic on canvas', 'height_cm': 80, 'width_cm': 60,
        'description': 'A violin resting in deep blue, warm against cold.',
        'alt_text': 'A violin and bow in warm colours against a deep blue '
                    'background.',
        **EDNA_PAINTING,
    },
    {
        'artist': 'edna-lima', 'image': 'edna-04.jpg',
        'title': 'Calla Lilies', 'price': 950, 'state': 'live',
        'medium': 'Oil on canvas', 'height_cm': 80, 'width_cm': 100,
        'description': 'Figures and flowers grow into one another.',
        'alt_text': 'Pale figures and white calla lilies intertwined, in '
                    'cream and brown tones.',
        **EDNA_PAINTING,
    },
    {
        'artist': 'edna-lima', 'image': 'edna-05.jpg', 'title': 'Heat',
        'price': 600, 'state': 'awaiting_payment',
        'medium': 'Acrylic on canvas', 'height_cm': 70, 'width_cm': 100,
        'description': 'Poured colour, left to find its own shape.',
        'alt_text': 'An abstract pour of red, yellow and white with blue '
                    'drops.',
        **EDNA_PAINTING,
        # The one painting offered with a frame, to show the checkout choice
        'framing_price': Decimal('120'), 'framing_days': 7,
    },
    # Ten more, added on 18 December so the wall reads as a full show
    # The newest open the home page, so the quiet monochrome works come
    # last in this list
    {
        'artist': 'edna-lima', 'image': 'edna-06.jpg',
        'title': 'Blue Piano', 'price': 800, 'state': 'live_with_bids',
        'medium': 'Acrylic on canvas', 'height_cm': 70, 'width_cm': 100,
        'description': 'A piano and its player dissolve into music.',
        'alt_text': 'Flowing blue lines suggest a piano and a figure '
                    'playing, over yellow and white.',
        **EDNA_PAINTING,
    },
    {
        'artist': 'edna-lima', 'image': 'edna-07.jpg', 'title': 'Sensation',
        'price': 750, 'state': 'live',
        'medium': 'Acrylic on canvas', 'height_cm': 100, 'width_cm': 85,
        'description': 'A guitar half hidden in drips of bright colour.',
        'alt_text': 'Drips of turquoise, orange and red over a white '
                    'ground, with the outline of a guitar.',
        **EDNA_PAINTING,
    },
    {
        'artist': 'edna-lima', 'image': 'edna-08.jpg', 'title': 'The Bow',
        'price': 900, 'state': 'live',
        'medium': 'Oil on canvas', 'height_cm': 100, 'width_cm': 80,
        'description': 'A hand draws the bow, and light pours from it.',
        'alt_text': 'A hand holding a bow, painted in yellow and orange '
                    'rays against a dark background.',
        **EDNA_PAINTING,
    },
    {
        'artist': 'edna-lima', 'image': 'edna-09.jpg', 'title': 'Tide',
        'price': 650, 'state': 'live_with_bids',
        'medium': 'Acrylic on canvas', 'height_cm': 90, 'width_cm': 75,
        'description': 'Blue and yellow meet like water and sand.',
        'alt_text': 'An abstract pour where deep blue sweeps across '
                    'bright yellow and white.',
        **EDNA_PAINTING,
    },
    {
        'artist': 'edna-lima', 'image': 'edna-10.jpg',
        'title': 'Yellow Burst', 'price': 600, 'state': 'live',
        'medium': 'Acrylic on canvas', 'height_cm': 90, 'width_cm': 75,
        'description': 'Splashes of colour thrown with energy.',
        'alt_text': 'Abstract splashes of yellow, blue and black on a '
                    'white ground.',
        **EDNA_PAINTING,
    },
    {
        'artist': 'rai', 'image': 'rai-07.jpg', 'title': 'Pillar',
        'price': 160, 'state': 'paid',
        'description': 'One vertical stroke, pressed hard and let go.',
        'alt_text': 'A single vertical band of black charcoal down the '
                    'centre of white paper.',
        **RAI_PRINT,
    },
    {
        'artist': 'rai', 'image': 'rai-06.jpg', 'title': 'Standing',
        'price': 190, 'state': 'live_with_bids',
        'description': 'A figure held upright by a few dense strokes.',
        'alt_text': 'A tall, narrow charcoal form like a standing figure, '
                    'its edges soft and grainy.',
        **RAI_PRINT,
    },
    {
        'artist': 'rai', 'image': 'rai-11.jpg', 'title': 'Ring',
        'price': 260, 'state': 'live',
        'description': 'A dark ring turns in the light, its edge worn '
                       'like stone.',
        'alt_text': 'A thick black charcoal ring seen at an angle, glowing '
                    'at its edges, on pale grey paper.',
        **RAI_PRINT,
        'room_image': 'room-rai-11.jpg',
    },
    {
        'artist': 'rai', 'image': 'rai-12.jpg', 'title': 'Eclipse',
        'price': 280, 'state': 'live_with_bids',
        'description': 'A black disc covers a pale one; a single dot '
                       'waits below.',
        'alt_text': 'A large dark charcoal circle over a lighter grey '
                    'ring, with one small dot beneath, on pale paper.',
        **RAI_PRINT,
        'room_image': 'room-rai-12.jpg',
    },
    {
        'artist': 'rai', 'image': 'rai-10.jpg', 'title': 'Folded',
        'price': 220, 'state': 'live',
        'description': 'A seated figure folds in on itself, lit from '
                       'above.',
        'alt_text': 'A charcoal drawing of a seated woman hugging her '
                    'knees, pale against a dark background.',
        **RAI_PRINT,
        'height_cm': 47,
    },
    {
        'artist': 'rai', 'image': 'rai-09.jpg', 'title': 'Arch',
        'price': 240, 'state': 'live_with_bids',
        'description': 'A dancer bends back until the body becomes a '
                       'curve.',
        'alt_text': 'A charcoal drawing of a dancer arching backwards on '
                    'one pointed foot, on a pale grey ground.',
        **RAI_PRINT,
        'height_cm': 50,
        'room_image': 'room-rai-09.jpg',
    },
    {
        'artist': 'rai', 'image': 'rai-08.jpg', 'title': 'Heron',
        'price': 140, 'state': 'live',
        'description': 'A heron drawn in quick, broken ink lines.',
        'alt_text': "A loose black line drawing of a heron's head and "
                    'long beak on white paper.',
        **RAI_PRINT,
        'medium': 'Giclée print of a digital ink drawing, on cotton rag '
                  'paper',
    },
    {
        'artist': 'rai', 'image': 'rai-13.jpg', 'title': 'Coil',
        'price': 220, 'state': 'live',
        'description': 'One broad band of charcoal winds down the sheet '
                       'and turns back on itself.',
        'alt_text': 'A wide grey and black charcoal band twisting into '
                    'a spiral on pale paper.',
        **RAI_PRINT,
    },
    {
        'artist': 'rai', 'image': 'rai-14.jpg', 'title': 'Delta',
        'price': 240, 'state': 'live_with_bids',
        'description': 'A thick band folds into a triangle; a tiny '
                       'figure and a bird stand at its scale.',
        'alt_text': 'A heavy charcoal band folded into a triangle, with '
                    'a small figure inside and a bird above, on pale '
                    'paper.',
        **RAI_PRINT,
    },
    {
        'artist': 'rai', 'image': 'rai-15.jpg', 'title': 'Shield',
        'price': 260, 'state': 'live',
        'description': 'Three dark bands stacked like a shield, crossed '
                       'by fine white lines and signs.',
        'alt_text': 'Three stacked black charcoal bands covered in thin '
                    'white drawn lines and symbols, on pale paper.',
        **RAI_PRINT,
    },
]

# Each artwork's style, colour and mood, for the auctions' filters
TAGS = {
    'Crossing': ('expressionist', 'mono', 'intense'),
    'Hook': ('minimal', 'mono', 'calm'),
    'Cairn': ('abstract', 'mono', 'contemplative'),
    'Knot': ('abstract', 'mono', 'intense'),
    'Bust': ('figurative', 'mono', 'sombre'),
    'Green Eye': ('expressionist', 'vivid', 'sombre'),
    'Blue Portrait': ('figurative', 'vivid', 'contemplative'),
    'Violin in Blue': ('figurative', 'cool', 'calm'),
    'Calla Lilies': ('figurative', 'earth', 'calm'),
    'Heat': ('abstract', 'warm', 'intense'),
    'Blue Piano': ('figurative', 'cool', 'joyful'),
    'Sensation': ('expressionist', 'vivid', 'joyful'),
    'The Bow': ('expressionist', 'warm', 'intense'),
    'Tide': ('abstract', 'cool', 'calm'),
    'Yellow Burst': ('abstract', 'vivid', 'joyful'),
    'Pillar': ('minimal', 'mono', 'contemplative'),
    'Standing': ('figurative', 'mono', 'contemplative'),
    'Ring': ('abstract', 'mono', 'calm'),
    'Eclipse': ('minimal', 'mono', 'sombre'),
    'Folded': ('figurative', 'mono', 'sombre'),
    'Arch': ('figurative', 'mono', 'intense'),
    'Heron': ('line', 'mono', 'calm'),
    'Coil': ('abstract', 'mono', 'calm'),
    'Delta': ('abstract', 'mono', 'contemplative'),
    'Shield': ('abstract', 'mono', 'intense'),
}
TAG_FIELDS = ('style', 'colour', 'mood')


def missing_tags(artwork):
    """The artwork's blank tags, filled from TAGS; chosen ones are kept."""
    chosen = dict(zip(TAG_FIELDS, TAGS[artwork.title]))
    return {
        field: value for field, value in chosen.items()
        if not getattr(artwork, field)
    }


# Fields copied as they are from each entry above onto the Artwork
ARTWORK_FIELDS = [
    'title', 'medium', 'height_cm', 'width_cm', 'depth_cm', 'signed',
    'year', 'description', 'alt_text', 'shipping_price', 'ships_from',
    'dispatch_days', 'framing_price', 'framing_days',
]

# A made-up address for the paid demo order, so the artist's sale page
# shows where to send the artwork
DEMO_ADDRESS = {
    'full_name': 'Collector B',
    'address_line1': '1 Demo Street',
    'city': 'Zurich',
    'postcode': '8000',
    'country': 'Switzerland',
}


def image_names(entries, artists=()):
    """
    Every image file the entries need: the artworks and room photos, and
    the portraits of the artists named.
    """
    names = [entry['image'] for entry in entries]
    names += [
        entry['room_image'] for entry in entries if 'room_image' in entry
    ]
    names += [ARTISTS[username]['portrait'] for username in artists]
    return names


class Command(BaseCommand):
    help = 'Create the demo accounts, artworks and auctions (run once).'

    def add_arguments(self, parser):
        parser.add_argument(
            '--images',
            default=str(Path(settings.BASE_DIR) / 'demo' / 'images'),
            help='Folder with the demo images (default: demo/images).',
        )

    def handle(self, *args, **options):
        if User.objects.filter(username=MARKER_USERNAME).exists():
            self.add_missing_artworks(options)
            return

        # Every check runs before anything is written
        password = os.environ.get('DEMO_PASSWORD', '')
        admin_password = os.environ.get('DEMO_ADMIN_PASSWORD', '')
        if not password:
            raise CommandError('Set DEMO_PASSWORD in the environment.')
        new_curator = not User.objects.filter(username='curator').exists()
        if new_curator and not admin_password:
            raise CommandError('Set DEMO_ADMIN_PASSWORD in the environment.')
        if admin_password == password:
            raise CommandError(
                'DEMO_ADMIN_PASSWORD must differ from DEMO_PASSWORD.'
            )
        images = Path(options['images'])
        missing = [
            name for name in image_names(ARTWORKS, ARTISTS)
            if not (images / name).is_file()
        ]
        if missing:
            raise CommandError(f'Missing images: {", ".join(missing)}')

        # All or nothing: an error halfway leaves the database untouched
        with transaction.atomic():
            if new_curator:
                User.objects.create_superuser(
                    username='curator', password=admin_password
                )
            artists = self.create_artists(password, images)
            collectors = [
                User.objects.create_user(username=name, password=password)
                for name in COLLECTORS
            ]
            for entry in ARTWORKS:
                artwork = self.create_artwork(
                    entry, artists[entry['artist']], images
                )
                self.set_state(artwork, entry, collectors)

        self.stdout.write(self.style.SUCCESS(
            f'Created the demo: {len(ARTWORKS)} artworks, '
            f'{len(ARTISTS)} artists, {len(COLLECTORS)} collectors.'
        ))

    def add_missing_artworks(self, options):
        """
        The demo already exists: add only what it does not have yet, the
        artworks, room photos, tags and portraits added to the list later,
        so they reach the live site.
        """
        existing = {
            (artwork.artist.user.username, artwork.title): artwork
            for artwork in Artwork.objects.filter(
                artist__user__username__in=ARTISTS
            ).select_related('artist__user')
        }
        missing = [
            entry for entry in ARTWORKS
            if (entry['artist'], entry['title']) not in existing
        ]
        no_room = [
            entry for entry in ARTWORKS
            if 'room_image' in entry
            and (entry['artist'], entry['title']) in existing
            and not existing[(entry['artist'], entry['title'])].room_image
        ]
        untagged = [
            artwork for artwork in existing.values()
            if artwork.title in TAGS and missing_tags(artwork)
        ]
        # Artists with no portrait get theirs; one already chosen is kept
        no_portrait = [
            profile for profile in ArtistProfile.objects.filter(
                user__username__in=ARTISTS, portrait=''
            ).select_related('user')
        ]
        if not missing and not no_room and not untagged and not no_portrait:
            self.stdout.write('The demo data already exists: nothing to do.')
            return
        images = Path(options['images'])
        absent = [
            name for name in image_names(
                missing + no_room,
                [profile.user.username for profile in no_portrait],
            )
            if not (images / name).is_file()
        ]
        if absent:
            raise CommandError(f'Missing images: {", ".join(absent)}')
        collectors = [User.objects.get(username=name) for name in COLLECTORS]
        with transaction.atomic():
            for entry in missing:
                artist = ArtistProfile.objects.get(
                    user__username=entry['artist']
                )
                artwork = self.create_artwork(entry, artist, images)
                self.set_state(artwork, entry, collectors)
            for entry in no_room:
                artwork = existing[(entry['artist'], entry['title'])]
                self.add_room_image(artwork, entry, images)
            for artwork in untagged:
                # A direct update: save() would send an approved artwork
                # back to curation, and only blank tags are filled
                Artwork.objects.filter(pk=artwork.pk).update(
                    **missing_tags(artwork)
                )
            for profile in no_portrait:
                self.add_portrait(profile, images)
        # Only what was added is named, e.g. 'added 1 room photo'
        added = []
        if missing:
            added.append(f'{len(missing)} new artworks')
        if no_room:
            plural = '' if len(no_room) == 1 else 's'
            added.append(f'{len(no_room)} room photo{plural}')
        if untagged:
            plural = '' if len(untagged) == 1 else 's'
            added.append(f'tags to {len(untagged)} artwork{plural}')
        if no_portrait:
            plural = '' if len(no_portrait) == 1 else 's'
            added.append(f'{len(no_portrait)} portrait{plural}')
        self.stdout.write(self.style.SUCCESS(
            f'The demo data already exists: added {" and ".join(added)}.'
        ))

    def create_artists(self, password, images):
        """Each artist's account and profile, with a portrait, by username."""
        artists = {}
        for username, details in ARTISTS.items():
            user = User.objects.create_user(
                username=username, password=password
            )
            profile = ArtistProfile.objects.create(
                user=user,
                display_name=details['display_name'],
                bio=details['bio'],
            )
            self.add_portrait(profile, images)
            artists[username] = profile
        return artists

    def add_portrait(self, profile, images):
        """Attach the artist's portrait, checked before the upload."""
        name = ARTISTS[profile.user.username]['portrait']
        with open(images / name, 'rb') as photo:
            # Checked while the file keeps its name: Cloudinary stores it
            # without an extension, which the image check would refuse
            profile.portrait = File(photo, name=name)
            profile.full_clean()
            profile.save()

    def create_artwork(self, entry, artist, images):
        """One artwork with its image, checked by the model's validation."""
        artwork = Artwork(
            artist=artist,
            **{field: entry[field] for field in ARTWORK_FIELDS},
            **dict(zip(TAG_FIELDS, TAGS[entry['title']])),
        )
        if entry['state'] != 'pending':
            artwork.approve()
        with open(images / entry['image'], 'rb') as image:
            # Checked before the upload: Cloudinary stores the file under a
            # name without its extension, which the image check would refuse
            artwork.image = File(image, name=entry['image'])
            artwork.full_clean()
            artwork.save()
        if 'room_image' in entry:
            self.add_room_image(artwork, entry, images)
        return artwork

    def add_room_image(self, artwork, entry, images):
        """Attach the artwork's room photo, checked before the upload."""
        with open(images / entry['room_image'], 'rb') as photo:
            artwork.room_image = File(photo, name=entry['room_image'])
            # The main image was checked before its own upload; Cloudinary
            # then stores it without an extension, so it is not checked
            # again here
            artwork.full_clean(exclude=['image'])
            artwork.save()

    def set_state(self, artwork, entry, collectors):
        """Leave the artwork's auction in the state the demo needs."""
        state = entry['state']
        if state == 'pending':
            return
        now = timezone.now()
        ends_at = self.ends_at_for(artwork, state)
        starting_price = Decimal(entry['price'])
        auction = Auction(
            artwork=artwork, starting_price=starting_price,
            starts_at=now - timedelta(days=2), ends_at=ends_at,
        )
        auction.full_clean()
        auction.save()

        if state in ('live_with_bids', 'paid', 'awaiting_payment'):
            self.place_bids(auction, starting_price, collectors, state)
        if state in ('paid', 'awaiting_payment'):
            self.close(auction, state)

    def ends_at_for(self, artwork, state):
        """When the artwork's demo auction ends, counted from now."""
        now = timezone.now()
        if state == 'ending_soon':
            return now + timedelta(hours=18)
        if state in ('live', 'live_with_bids'):
            # Spread the endings, so the list shows different times left
            return now + timedelta(days=3 + artwork.pk % 8)
        # Open for the bids first; close() moves the end into the past
        return now + timedelta(days=1)

    def place_bids(self, auction, starting_price, collectors, state):
        """
        Alternate bids between the two collectors, through place_bid, so
        every bid is checked like a real one. The last bidder wins:
        collector-b for the paid sale, collector-a for the one awaiting
        payment.
        """
        winner, other = collectors[0], collectors[1]
        if state == 'paid':
            winner, other = other, winner
        # About a tenth of the starting price, at least €10
        step = max(Decimal('10'), round(starting_price / 10))
        auction.place_bid(other, starting_price)
        auction.place_bid(winner, starting_price + step)
        auction.place_bid(other, starting_price + 2 * step)
        auction.place_bid(winner, starting_price + 3 * step)

    def close(self, auction, state):
        """
        End the auction a few hours ago and close it through the model,
        which creates the winner's order. The paid sale is then marked as
        paid, as Stripe's confirmation would.
        """
        Auction.objects.filter(pk=auction.pk).update(
            ends_at=timezone.now() - timedelta(hours=3)
        )
        auction.refresh_from_db()
        auction.close_if_ended()
        if state != 'paid':
            return
        order = auction.order
        order.choose_framing(False)
        for field, value in DEMO_ADDRESS.items():
            setattr(order, field, value)
        order.status = Order.Status.PAID
        order.paid_at = timezone.now() - timedelta(hours=1)
        order.save()
