"""Tests for the home app."""

from django.test import SimpleTestCase


class HomePageTests(SimpleTestCase):
    """The home page is public and introduces the site."""

    def test_home_page_loads_without_login(self):
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'home/index.html')

    def test_home_page_explains_the_site(self):
        response = self.client.get('/')
        self.assertContains(response, 'Ghost Art House')
        self.assertContains(
            response, 'Original art by emerging artists, sold at auction.'
        )
