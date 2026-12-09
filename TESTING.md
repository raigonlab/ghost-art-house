# Testing

Ghost Art House is tested in two ways, and both grow with each feature:

- **Automated tests** written before the code (test-driven development). In the Git history, each feature has a `test:` commit with the failing test, then a `feat:` commit that makes it pass.
- **Manual tests** in the browser, on desktop and in mobile view, recorded in the tables below.

## Contents

- [Automated Tests](#automated-tests)
- [Manual Tests](#manual-tests)
- [User Story Testing](#user-story-testing)
- [Validators](#validators)
- [Lighthouse](#lighthouse)
- [Responsiveness and Browsers](#responsiveness-and-browsers)
- [Bugs](#bugs)

## Automated Tests

### How to run

From the project root, with the virtual environment set up as described in the README:

```
.venv/bin/python manage.py test
```

To run the tests of one app only, add its name, for example `.venv/bin/python manage.py test home`.

### Test list

| App | Test | What it checks | Issue |
| --- | --- | --- | --- |
| home | `test_home_page_loads_without_login` | The home page is public and uses its template | #5 |
| home | `test_home_page_explains_the_site` | The home page shows the site name and its one-sentence purpose | #5 |
| home | `test_page_has_labelled_main_navigation` | Every page has a main navigation landmark with an accessible label | #42 |
| home | `test_site_name_links_home_and_marks_current_page` | The site name links home and is marked as the current page there | #42 |
| home | `test_skip_link_jumps_to_main_content` | A skip link leads to the main content, for keyboard users | #42 |

Result: 5 tests, all passing.

## Manual Tests

### Main navigation (#42)

| Action | Expected | Result |
| --- | --- | --- |
| Open the home page | "Ghost Art House" appears at the top of the page | Pass |
| Press Tab once | The "Skip to main content" link appears in the top corner | Pass |
| Press Enter on the skip link | Focus moves to the main content, past the menu | Pass |
| Press Tab again from the top | The site name shows a visible focus outline | Pass |
| Open the page in mobile view (browser developer tools) | The header fits the screen and nothing overflows | Pass |

## User Story Testing

Each user story is verified against its acceptance criteria as it is completed, and recorded here.

| User story | Acceptance criteria | How it was verified | Result |
| --- | --- | --- | --- |
| Main navigation menu (#42), first version | Labelled navigation on every page; site name links home with the current page marked; keyboard access with visible focus | Automated tests above and manual tests in the browser | Pass |

The menu grows with the site: each later feature adds its own link and test, so the site never shows a broken link.

## Validators

HTML (W3C), CSS (Jigsaw), JavaScript (JSHint) and Python (CI Python Linter) are checked for every page and file during milestone 6, Testing, and recorded here.

## Lighthouse

Performance, accessibility, best practices and SEO are measured on the deployed site for each main page, on mobile and desktop, during milestone 6.

## Responsiveness and Browsers

Each main page is checked on mobile, tablet and desktop widths, and in Chrome, Firefox and Safari, during milestone 6.

## Bugs

Bugs found while testing are recorded here, with their cause and fix.

None found so far.
