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
| accounts | `test_login_page_loads_for_visitors` | Visitors can open the login page | #25 |
| accounts | `test_logged_in_user_is_sent_away_from_login_page` | Logged-in users are redirected away from the login page | #25 |
| accounts | `test_valid_login_signs_in_and_confirms` | Correct details log the user in, redirect home and confirm with a message | #25 |
| accounts | `test_wrong_password_shows_error_without_signing_in` | Wrong details show one generic error that never reveals which accounts exist | #25 |
| accounts | `test_logout_signs_out_and_confirms` | Logging out ends the session and confirms with a message | #25 |
| accounts | `test_logout_refuses_get_requests` | Logout accepts POST only, so a link or image elsewhere cannot log anyone out | #25 |
| accounts | `test_visitor_sees_log_in_link` | Visitors see "Log in" in the menu | #25 |
| accounts | `test_logged_in_user_sees_log_out_button_in_a_form` | Logged-in users see "Log out" as a button inside a POST form | #25 |
| accounts | `test_register_page_loads_for_visitors` | Visitors can open the registration page | #10 |
| accounts | `test_logged_in_user_is_sent_away_from_register_page` | Logged-in users are redirected away from the registration page | #10 |
| accounts | `test_valid_details_create_account_and_log_in` | Valid details create the account, log the user in and show a welcome message | #10 |
| accounts | `test_email_is_required` | An account cannot be created without an email address | #10 |
| accounts | `test_email_must_be_unique_ignoring_case` | An email already in use is refused, whatever its capitals, with neutral wording | #10 |
| accounts | `test_mismatched_passwords_show_error_next_to_field` | Different passwords show an error on the confirmation field | #10 |
| accounts | `test_visitor_sees_register_link_in_menu` | Visitors see "Register" in the menu | #10 |

Result: 20 tests, all passing.

Tests that use the database run on a temporary test database, which Django creates before the tests and destroys afterwards. Development and production data are never touched.

## Manual Tests

### Main navigation (#42)

| Action | Expected | Result |
| --- | --- | --- |
| Open the home page | "Ghost Art House" appears at the top of the page | Pass |
| Press Tab once | The "Skip to main content" link appears in the top corner | Pass |
| Press Enter on the skip link | Focus moves to the main content, past the menu | Pass |
| Press Tab again from the top | The site name shows a visible focus outline | Pass |
| Open the page in mobile view (browser developer tools) | The header fits the screen and nothing overflows | Pass |

### Log in and log out (#25)

| Action | Expected | Result |
| --- | --- | --- |
| Click "Log in" in the menu | The login page opens and "Log in" is marked as the current page | Pass |
| Submit a wrong password | A red message says "Please enter a correct username and password", without saying which one was wrong | Pass |
| Submit the correct username and password | Back on the home page with "You are logged in."; the menu shows "Log out" | Pass |
| Open the login address while logged in | Redirected to the home page | Pass |
| Click the close button on a message | The message closes | Pass |
| Click "Log out" | Back on the home page with "You are logged out."; the menu shows "Log in" | Pass |
| Move through the page with Tab only | Every link and button receives a visible focus outline | Pass |
| Open the page in mobile view | The menu collapses behind a toggle button that opens and closes it | Pass |

### Create an account (#10)

| Action | Expected | Result |
| --- | --- | --- |
| Click "Register" in the menu | The "Create an account" page opens and "Register" is marked as the current page | Pass |
| Submit without an email | "This field is required." under the email field | Pass |
| Type two different passwords | An error under the password confirmation field | Pass |
| Use the password 12345678 | Errors saying the password is too common and entirely numeric | Pass |
| Use an email already in use, typed in capitals | "Use a different email address." under the email field | Pass |
| Submit valid details | Back on the home page with "Welcome, your account is ready."; the menu shows "Log out" | Pass |
| Open the registration address while logged in | Redirected to the home page | Pass |
| Follow "Create an account" on the login page, and "Log in" on the registration page | Each link leads to the other page | Pass |
| Open the page in mobile view | The menu shows "Log in" and "Register" behind the toggle; the form fits the screen | Pass |

## User Story Testing

Each user story is verified against its acceptance criteria as it is completed, and recorded here.

| User story | Acceptance criteria | How it was verified | Result |
| --- | --- | --- | --- |
| Main navigation menu (#42), first version | Labelled navigation on every page; site name links home with the current page marked; keyboard access with visible focus | Automated tests above and manual tests in the browser | Pass |
| V4: Create an account (#10) | A visitor can register with valid details; invalid details show a clear error next to the field; the page is not available to logged-in users | Automated tests above and manual tests in the browser | Pass |
| B1: Log in and out (#25) | A user can log in and out; errors are clear; the login page is for visitors only; the menu shows the right action | Automated tests above and manual tests in the browser | Pass |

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
