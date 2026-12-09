"""Tests for project-wide configuration."""

from django.conf import settings
from django.core.files.storage import storages
from django.test import SimpleTestCase


class MediaStorageTests(SimpleTestCase):
    """Uploaded images go to Cloudinary; static files stay with the site."""

    def test_uploaded_files_are_stored_on_cloudinary(self):
        self.assertEqual(
            type(storages['default']).__name__, 'MediaCloudinaryStorage'
        )

    def test_static_files_are_not_sent_to_cloudinary(self):
        backend = settings.STORAGES['staticfiles']['BACKEND']
        self.assertNotIn('cloudinary', backend)
