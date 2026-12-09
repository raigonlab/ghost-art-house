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


class NavigationTests(SimpleTestCase):
    """The main navigation lives in the base template, on every page."""

    def test_page_has_labelled_main_navigation(self):
        response = self.client.get('/')
        self.assertContains(response, '<nav aria-label="Main"')

    def test_site_name_links_home_and_marks_current_page(self):
        response = self.client.get('/')
        self.assertContains(
            response,
            '<a class="site-name" href="/" aria-current="page">'
            'Ghost Art House</a>',
            html=True,
        )

    def test_skip_link_jumps_to_main_content(self):
        response = self.client.get('/')
        self.assertContains(
            response,
            '<a class="skip-link" href="#main-content">'
            'Skip to main content</a>',
            html=True,
        )
        self.assertContains(response, '<main id="main-content"')
