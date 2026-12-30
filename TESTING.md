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

Last full run, on 30 December 2026: 570 tests, all passing, in about 20 minutes.

### Test list

| App | Test | What it checks | Issue |
| --- | --- | --- | --- |
| home | `test_home_page_loads_without_login` | The home page is public and uses its template | #5 |
| home | `test_home_page_has_one_main_heading` | The home page has one main heading, the hero's sentence | #5, #7, Design |
| home | `test_page_has_labelled_main_navigation` | Every page has a main navigation landmark with an accessible label | #42 |
| home | `test_site_name_links_home_and_marks_current_page` | The site name links home and is marked as the current page there | #42 |
| home | `test_skip_link_jumps_to_main_content` | A skip link leads to the main content, for keyboard users | #42 |
| home | `test_approved_artwork_is_shown_with_title_and_artist` | The home page shows approved artworks with link, title, artist and description | #7 |
| home | `test_artworks_not_public_are_left_out` | Pending and rejected artworks stay off the home page | #7 |
| home | `test_shows_the_twenty_four_newest_artworks` | The home page shows the 24 newest artworks, newest first | #7, Design |
| home | `test_artworks_sit_in_the_drift_layout` | Artworks sit in the Drift layout | #7 |
| home | `test_empty_gallery_says_artworks_are_coming` | With no artworks, the home page says they arrive soon | #7 |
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
| accounts | `test_profile_is_shown_by_its_display_name` | An artist profile is named by its display name | #16 |
| accounts | `test_user_reaches_their_profile` | A user reaches their artist profile through their account | #16 |
| accounts | `test_user_with_profile_cannot_be_deleted` | A user with an artist profile cannot be deleted, only deactivated | #16 |
| accounts | `test_visitor_is_sent_to_login` (activate) | Visitors are sent to log in before activating a profile | #16 |
| accounts | `test_logged_in_user_sees_the_form` | Logged-in users can open the activation form | #16 |
| accounts | `test_valid_details_activate_profile_for_this_user` | Valid details create the profile for the logged-in user and confirm it | #16 |
| accounts | `test_display_name_is_required` | A profile cannot be activated without a display name | #16 |
| accounts | `test_existing_artist_is_sent_to_edit_page` | A user who is already an artist is sent to edit their profile | #16 |
| accounts | `test_visitor_is_sent_to_login` (edit) | Visitors are sent to log in before editing a profile | #16 |
| accounts | `test_user_without_profile_is_sent_to_activate_one` | A user without a profile is sent to activate one | #16 |
| accounts | `test_artist_sees_form_with_current_details` | The edit form shows the artist's current details | #16 |
| accounts | `test_artist_updates_own_profile` | An artist can update their own profile and sees a confirmation | #16 |
| accounts | `test_edit_never_changes_another_artists_profile` | Editing never changes another artist's profile | #16 |
| accounts | `test_deactivated_user_cannot_log_in` | A deactivated user cannot log in and sees the usual neutral error | #39 |
| accounts | `test_open_session_ends_after_deactivation` | A deactivated user is logged out on their next page | #39 |
| accounts | `test_admin_action_deactivates_and_keeps_history` | The admin action deactivates an account and keeps its artist profile | #39 |
| accounts | `test_admin_cannot_deactivate_own_account` | The administrator cannot deactivate their own account | #39 |
| accounts | `test_accounts_cannot_be_deleted_in_admin` | Accounts cannot be deleted in the admin panel | #39 |
| accounts | `test_user_list_shows_active_status` | The user list shows whether each account is active | #39 |
| accounts | `test_artist_page_is_public` | Anyone can open an artist's page, with name and bio | #11 |
| accounts | `test_only_approved_artworks_are_listed` | The artist's page lists approved artworks only, each linking to its page | #11 |
| accounts | `test_artist_sees_the_same_public_list` | The artist sees the same public list, without pending artworks | #11 |
| accounts | `test_artist_without_approved_artworks_says_so` | An artist with nothing approved shows "No artworks on show yet." | #11 |
| accounts | `test_missing_artist_returns_404` | An artist that does not exist returns the 404 page | #11 |
| accounts | `test_deactivated_artist_is_not_found` | A deactivated artist's page is not found | #11 |
| accounts | `test_portrait_is_shown_with_a_description` | The portrait is shown with "Portrait of …" as its description | #11 |
| accounts | `test_page_without_portrait_shows_no_image` | No portrait means no empty image | #11 |
| artworks | `test_page_hangs_in_the_soft_room` | The artwork page has the soft room behind it | Artwork page |
| accounts | `test_page_hangs_in_the_soft_room` | The artist page has the soft room behind it | Artist page |
| accounts | `test_works_hang_in_the_shared_grid` | The works sit in the shared Grid and frame, under a count | Artist page |
| accounts | `test_each_work_says_where_its_sale_stands` | A caption gives the price and time left, or "Not at auction" | Artist page |
| accounts | `test_form_accepts_files_and_links_to_public_page` | The profile form accepts files and links to the public page | #11 |
| accounts | `test_portrait_is_saved_in_its_own_folder` | Portraits are stored in their own Cloudinary folder | #11 |
| accounts | `test_portrait_over_the_size_limit_is_refused` | A portrait over 10 MB is refused | #11 |
| accounts | `test_portrait_in_another_format_is_refused` | A portrait in another format is refused | #11 |
| accounts | `test_new_portrait_replaces_and_deletes_the_old_one` | A new portrait deletes the old file | #11 |
| ghost_art_house | `test_uploaded_files_are_stored_on_cloudinary` | Uploaded images are stored on Cloudinary, not on the server's temporary disk | Setup |
| ghost_art_house | `test_static_files_are_not_sent_to_cloudinary` | Static files (CSS, JavaScript) stay with the site | Setup |
| artworks | `test_new_artwork_waits_for_review` | A new artwork starts as Pending and is named by its title | #17 |
| artworks | `test_image_is_stored_in_the_project_folder` | Images are stored in the project's own Cloudinary folder | #17 |
| artworks | `test_valid_artwork_passes_validation` | A complete artwork passes the model's validation | #17 |
| artworks | `test_year_cannot_be_in_the_future` | The year cannot be later than the current year | #17 |
| artworks | `test_year_cannot_be_before_1900` | The year cannot be earlier than 1900 | #17 |
| artworks | `test_dispatch_days_must_be_at_least_one` | Dispatch takes at least one day | #17 |
| artworks | `test_framing_price_needs_framing_days` | A framing price without framing days is refused | #17 |
| artworks | `test_framing_days_need_framing_price` | Framing days without a framing price are refused | #17 |
| artworks | `test_framing_with_price_and_days_is_valid` | Framing with both a price and days is accepted | #17 |
| artworks | `test_artist_with_artworks_cannot_be_deleted` | An artist profile with artworks cannot be deleted | #17 |
| artworks | `test_visitor_is_sent_to_login` | Visitors are sent to log in before submitting | #17 |
| artworks | `test_user_without_artist_profile_is_sent_to_activate_one` | Users without an artist profile are sent to activate one, with a message | #17 |
| artworks | `test_artist_sees_the_form` | Artists can open the submission form | #17 |
| artworks | `test_valid_submission_is_saved_as_pending_for_this_artist` | A valid submission is saved as Pending for the logged-in artist and confirmed | #17 |
| artworks | `test_status_sent_by_the_browser_is_ignored` | A status sent by the browser is ignored; the artwork stays Pending | #17 |
| artworks | `test_missing_alt_text_shows_error` | The image description is required | #17 |
| artworks | `test_image_over_10_mb_is_refused` | Images over 10 MB are refused with a clear error | #17 |
| artworks | `test_image_in_other_format_is_refused` | Images in formats other than JPG, PNG and WebP are refused | #17 |
| artworks | `test_form_shows_progress_text_while_uploading` | The submit button carries the "Uploading…" progress text | #17 |
| artworks | `test_artist_sees_sell_link_in_menu` | Artists see "Sell" in the menu | #17 |
| artworks | `test_size_reads_height_by_width_by_depth` | The size reads as height × width × depth in centimetres | #17 |
| artworks | `test_size_without_depth_reads_height_by_width` | Without a depth, the size reads as height × width | #17 |
| artworks | `test_height_and_width_must_be_at_least_one_cm` | Height and width must be at least 1 cm | #17 |
| artworks | `test_shipping_can_be_free_but_not_negative` | Shipping can be free but never negative | #17 |
| artworks | `test_missing_shipping_details_show_errors` | The shipping price and the country it ships from are required | #17 |
| artworks | `test_visitor_is_sent_to_login` (my artworks) | Visitors are sent to log in before seeing an artwork list | #19 |
| artworks | `test_user_without_artist_profile_is_sent_to_activate_one` (my artworks) | Users without an artist profile are sent to activate one | #19 |
| artworks | `test_artist_sees_only_their_own_artworks` | Artists see their own artworks and never another artist's | #19 |
| artworks | `test_each_artwork_shows_its_status` | Each artwork shows its review status in words | #19 |
| artworks | `test_rejected_artwork_shows_the_reason` | A rejected artwork shows the reason | #19 |
| artworks | `test_image_has_its_description_as_alt_text` | Each image uses the artist's description as alternative text | #19 |
| artworks | `test_empty_list_invites_a_first_submission` | An empty list invites the artist to submit a first artwork | #19 |
| artworks | `test_artwork_without_bids_can_be_changed` | An artwork without bids can be edited or deleted (the bid rule joins in milestone 3) | #18 |
| artworks | `test_marking_for_review_resets_status_and_reason` | Marking for review sets Pending and clears the rejection reason | #18 |
| artworks | `test_visitor_is_sent_to_login` (edit) | Visitors are sent to log in before editing | #18 |
| artworks | `test_another_artist_gets_not_found` (edit) | Another artist gets "not found" and cannot change the artwork | #18 |
| artworks | `test_owner_sees_form_with_current_details` | The owner sees the edit form with the current details | #18 |
| artworks | `test_owner_saves_changes_and_returns_to_list` | Saved changes return the owner to their list with a message | #18 |
| artworks | `test_edited_approved_artwork_goes_back_to_review` | An edited approved artwork goes back to Pending | #18 |
| artworks | `test_status_sent_by_the_browser_is_ignored` (edit) | A status sent by the browser is ignored when editing | #18 |
| artworks | `test_image_is_kept_when_no_new_one_is_chosen` | The image stays when no new file is chosen | #18 |
| artworks | `test_new_image_replaces_and_removes_the_old_one` | A new image replaces the old one, which is removed from storage | #18 |
| artworks | `test_locked_artwork_cannot_be_edited` | When the model says an artwork cannot change, editing is refused with a message | #18 |
| artworks | `test_visitor_is_sent_to_login` (delete) | Visitors are sent to log in before deleting | #18 |
| artworks | `test_owner_is_asked_to_confirm_first` | Deleting first shows a confirmation page and deletes nothing | #18 |
| artworks | `test_confirming_deletes_artwork_and_its_image` | Confirming deletes the artwork and its image, with a message | #18 |
| artworks | `test_another_artist_gets_not_found` (delete) | Another artist gets "not found" and cannot delete the artwork | #18 |
| artworks | `test_locked_artwork_cannot_be_deleted` | When the model says an artwork cannot change, deleting is refused | #18 |
| artworks | `test_list_offers_edit_and_delete_for_each_artwork` | The artist's list links to edit and delete each artwork | #18 |
| artworks | `test_rejecting_without_a_reason_is_invalid` | The model refuses a rejection without a reason | #36 |
| artworks | `test_rejecting_with_a_reason_is_valid` | A rejection with a reason is valid | #36 |
| artworks | `test_saving_any_other_status_clears_the_reason` | Saved with any status but Rejected, an artwork keeps no reason | #36 |
| artworks | `test_approving_clears_an_old_rejection_reason` | Approving clears an old rejection reason | #36 |
| artworks | `test_curator_sees_the_artwork_image` | The curator sees the artwork's image in the admin panel | #36 |
| artworks | `test_curator_approves_an_artwork` | The curator can approve an artwork | #36 |
| artworks | `test_rejecting_without_a_reason_shows_an_error` | Rejecting without a reason shows an error and changes nothing | #36 |
| artworks | `test_approving_a_rejected_artwork_clears_its_reason` | Approving a rejected artwork in the admin panel clears its reason | #36 |
| artworks | `test_curator_rejects_with_a_reason` | The curator can reject an artwork with a reason | #36 |
| artworks | `test_curator_cannot_change_the_artists_details` | The artist's details are read-only to the curator | #36 |
| artworks | `test_artworks_cannot_be_added_in_the_admin` | Artworks cannot be created in the admin panel | #36 |
| artworks | `test_bulk_action_approves_selected_artworks` | Several artworks can be approved at once | #36 |
| artworks | `test_artworks_waiting_for_review_are_listed_first` | Artworks waiting for review are listed first | #36 |
| artworks | `test_approved_artwork_is_public` | Anyone can open an approved artwork's page | #14 |
| artworks | `test_pending_artwork_is_hidden_from_others` | A pending artwork is not found by other users | #14 |
| artworks | `test_rejected_artwork_is_hidden_from_visitors` | A rejected artwork is not found by visitors | #14 |
| artworks | `test_missing_artwork_returns_404` | An artwork that does not exist returns the 404 page | #14 |
| artworks | `test_artist_previews_own_pending_artwork` | The artist previews their own pending artwork, with a notice | #14 |
| artworks | `test_approved_artwork_shows_no_preview_notice` | An approved artwork shows no preview notice | #14 |
| artworks | `test_buyer_essentials_are_always_visible` | Size, signature, shipping and "No buyer's fee" are always visible | #14 |
| artworks | `test_free_shipping_is_stated` | Free shipping is stated in words | #14 |
| artworks | `test_unsigned_artwork_says_so` | An unsigned artwork says so | #14 |
| artworks | `test_details_open_on_request` | Medium and year as labelled pairs, and the description, open on request | #14 |
| artworks | `test_dispatch_time_is_shown` | Dispatch: "Within 5 days of payment" | #40 |
| artworks | `test_framing_is_shown_when_available` | Framing: "Optional, €60 · adds 7 days", and a note that bids are for the unframed work | #40 |
| artworks | `test_framing_says_when_it_is_not_offered` | Framing: "Not offered" when the artist did not set it | #40 |
| home | `test_black_and_white_works_are_marked_to_soften` | Only black and white works carry the class that softens them | Pale works |
| auctions | `test_black_and_white_works_are_marked_to_soften` | The same in the auctions Grid | Pale works |
| artworks | `test_image_opens_in_a_larger_view` | The image opens in a larger view with a close button and the same description | #14 |
| artworks | `test_my_artworks_links_each_title_to_its_page` | Each title in "My artworks" links to its page | #14 |
| artworks | `test_artwork_page_links_to_the_artist` | The artwork page links to the artist's page | #11 |
| artworks | `test_artwork_of_deactivated_artist_is_hidden` | A deactivated artist's artworks leave public view | #11 |
| artworks | `test_only_approved_artworks_are_public` | The model's public selection holds approved artworks only | #7 |
| artworks | `test_deactivated_artists_artworks_are_not_public` | The public selection leaves out deactivated artists' artworks | #7 |
| auctions | `test_new_auction_is_live_and_starts_now` | A new auction is live and starts at once | #20 |
| auctions | `test_auction_reads_as_its_artwork` | An auction reads as "Auction of" its artwork | #20 |
| auctions | `test_starting_price_below_one_euro_is_refused` | The starting price must be at least €1 | #20 |
| auctions | `test_artwork_not_approved_cannot_be_auctioned` | Only approved artworks can be auctioned | #20 |
| auctions | `test_end_must_be_after_the_start` | The end must be after the start | #20 |
| auctions | `test_second_live_auction_is_refused_by_validation` | A second live auction of the same artwork is refused with a message | #20 |
| auctions | `test_second_live_auction_is_refused_by_the_database` | The database itself refuses a second live auction | #20 |
| auctions | `test_ended_auction_allows_a_new_one` | An artwork can be auctioned again after its auction ends | #20 |
| auctions | `test_artwork_with_an_auction_cannot_be_deleted` | An artwork with an auction history cannot be deleted | #20 |
| auctions | `test_only_approved_artwork_without_live_auction_can_be_auctioned` | The model says when an auction may start | #20 |
| auctions | `test_visitor_is_sent_to_log_in` | Starting an auction needs a login | #20 |
| auctions | `test_user_without_profile_is_sent_to_become_an_artist` | Users without an artist profile are sent to "Become an artist" | #20 |
| auctions | `test_another_artists_artwork_is_not_found` | An artist cannot auction another artist's artwork (404) | #20 |
| auctions | `test_form_offers_fixed_durations` | The form offers 3, 5, 7, 10 or 14 days | #20 |
| auctions | `test_valid_auction_starts_and_ends_after_the_chosen_days` | The server sets the end from the chosen duration; success message shown | #20 |
| auctions | `test_starting_price_of_zero_shows_an_error` | A starting price of zero shows an error | #20 |
| auctions | `test_duration_outside_the_list_is_refused` | A duration outside the list is refused | #20 |
| auctions | `test_pending_artwork_is_refused_with_a_message` | A pending artwork is refused with a clear message | #20 |
| auctions | `test_artwork_already_live_is_refused` | An artwork already at auction is refused | #20 |
| auctions | `test_my_artworks_offers_start_auction_only_when_possible` | "Start auction" appears only when an auction may start | #20 |
| auctions | `test_list_is_public` | The auction list is public | #8 |
| auctions | `test_live_auction_shows_title_price_and_time_left` | Each auction shows title, price and time left | #8 |
| auctions | `test_each_auction_links_to_its_artwork` | Each auction links to its artwork page | #8 |
| auctions | `test_ended_and_cancelled_auctions_are_not_listed` | Ended and cancelled auctions are not listed | #8 |
| auctions | `test_auction_past_its_end_is_not_listed` | An auction past its end leaves the list at once | #8 |
| auctions | `test_deactivated_artists_auction_is_not_listed` | A deactivated artist's auctions are not listed | #8 |
| auctions | `test_empty_list_shows_a_clear_message` | An empty list shows a clear message | #8 |
| auctions | `test_list_hangs_in_the_soft_room` | The auctions list has the room behind it, with its light kept low | Auctions page |
| auctions | `test_works_hang_on_the_drift` | The auctions hang on the Drift, from the same include as the home page | Auctions page, #59 |
| home | `test_footer_says_the_house_ships_worldwide` | The footer's last line says Shipped worldwide, not Payments by Stripe | #61 |
| auctions | `test_drift_pictures_keep_their_place_and_size` | Each Drift picture carries the work's shape (width and height in cm) and a 400 px and an 800 px file | Lighthouse |
| auctions | `test_grid_is_one_choice_away` | `?view=grid` shows the Grid and keeps the choice in a cookie | #60, V7 |
| auctions | `test_the_choice_is_remembered` | The cookie brings back the Grid on the next visit | #60, V7 |
| auctions | `test_an_unknown_view_keeps_the_drift` | An unknown view is ignored and sets no cookie | #60 |
| auctions | `test_switch_marks_the_current_view_and_keeps_the_filters` | Each view link keeps the search, and the current one is marked | #60 |
| auctions | `test_menu_links_to_auctions_and_marks_it` | The menu links to Auctions and marks it as the current page | #8 |
| auctions | `test_days_left_with_the_end` | Time left reads in days, with the end date | #8 |
| auctions | `test_one_day_is_singular` | "1 day" is singular | #8 |
| auctions | `test_hours_left_on_the_last_day` | On the last day, time left reads in hours | #8 |
| auctions | `test_minutes_left_in_the_last_hour` | In the last hour, time left reads in minutes | #8 |
| auctions | `test_ended` | A past end time reads "Ended" | #8 |
| auctions | `test_live_auction_shows_price_bids_and_time_left` | The artwork page shows the starting price, bids and time left | #9 |
| auctions | `test_time_left_carries_the_end_time_held_on_the_server` | The time left carries the exact end time from the server | #9 |
| auctions | `test_visitor_is_asked_to_log_in_to_bid` | A visitor is asked to log in to bid, and returns to the artwork | #9 |
| auctions | `test_logged_in_user_is_not_asked_to_log_in` | A logged-in user is not asked to log in | #9 |
| auctions | `test_artwork_without_live_auction_says_so` | An artwork without a live auction says so | #9 |
| auctions | `test_ended_or_expired_auction_is_not_shown_as_live` | An expired auction is not shown as live | #9 |
| auctions | `test_first_bid_at_the_starting_price_is_accepted` | A first bid at the starting price is accepted | #26 |
| auctions | `test_first_bid_below_the_starting_price_is_refused` | A first bid below the starting price is refused with the reason | #26 |
| auctions | `test_next_bid_must_beat_the_current_bid_by_one_euro` | Each new bid beats the current one by at least €1 | #26 |
| auctions | `test_minimum_bid_follows_the_bids` | The next minimum bid follows the bids | #26 |
| auctions | `test_artist_cannot_bid_on_their_own_artwork` | Artists cannot bid on their own artworks | #26 |
| auctions | `test_highest_bidder_cannot_outbid_themselves` | The highest bidder cannot outbid themselves | #26 |
| auctions | `test_bid_after_the_end_is_refused` | Bids after the end time are refused | #26 |
| auctions | `test_bid_on_a_cancelled_auction_is_refused` | Bids on a cancelled auction are refused | #26 |
| auctions | `test_placing_a_bid_locks_the_auction_row` | Placing a bid locks the auction row (SELECT … FOR UPDATE) | #26 |
| auctions | `test_rules_are_checked_again_after_the_lock` | The rules are checked again on fresh data after the lock | #26 |
| auctions | `test_the_database_refuses_two_bids_of_the_same_amount` | The database refuses two bids of the same amount | #26 |
| auctions | `test_auction_with_bids_cannot_be_deleted` | An auction with bids cannot be deleted | #26 |
| auctions | `test_visitor_is_sent_to_log_in` | Bidding needs a login | #26 |
| auctions | `test_bid_page_only_accepts_posts` | The bid address accepts only posts | #26 |
| auctions | `test_first_step_asks_for_confirmation_and_saves_nothing` | The first step asks to confirm and saves nothing | #26 |
| auctions | `test_confirmed_bid_counts_and_says_so` | A confirmed bid counts, with a success message | #27 |
| auctions | `test_too_low_bid_is_refused_with_the_reason_before_confirming` | A too-low bid shows the reason before any confirmation | #27 |
| auctions | `test_too_low_bid_is_refused_even_when_confirmed` | A too-low bid is refused even if confirmed | #26 |
| auctions | `test_amount_that_is_not_a_number_shows_an_error` | An amount that is not a number shows an error | #27 |
| auctions | `test_artwork_page_offers_a_bid_form_with_the_minimum` | The artwork page offers a bid form with the next minimum bid | #26 |
| auctions | `test_artwork_page_shows_the_current_bid_and_count` | The artwork page shows the current bid and the number of bids | #9 |
| auctions | `test_artist_sees_no_bid_form_on_their_own_artwork` | Artists see "This is your auction." and no bid form | #26 |
| auctions | `test_artwork_without_bids_can_still_change` | An artwork at auction without bids can still change | #43 |
| auctions | `test_artwork_with_a_bid_is_locked` | An artwork with a bid can no longer change | #43 |
| auctions | `test_edit_and_delete_are_refused_after_a_bid` | Edit and delete are refused after a bid, with a message | #43 |
| auctions | `test_edit_and_delete_links_are_hidden_after_a_bid` | The Edit and Delete links are hidden after a bid | #43 |
| checkout | `test_ended_auction_with_bids_closes_with_an_order_for_the_winner` | An ended auction with bids closes; the winner gets an order with the amount, shipping and a 48-hour deadline | #29 |
| checkout | `test_ended_auction_without_bids_closes_without_an_order` | An ended auction without bids closes with no order | #29 |
| checkout | `test_auction_before_its_end_stays_live` | An auction before its end stays live | #29 |
| checkout | `test_closing_twice_creates_only_one_order` | Closing twice creates only one order | #29 |
| checkout | `test_closing_locks_the_auction_row` | Closing locks the auction row (SELECT … FOR UPDATE) | #29 |
| checkout | `test_any_page_request_closes_ended_auctions` | Any page request closes ended auctions (middleware) | #29 |
| checkout | `test_order_reads_as_its_artwork` | An order reads as "Order for" its artwork | #29 |
| checkout | `test_overdue_order_expires` | An unpaid order past 48 hours expires | #29 |
| checkout | `test_order_within_its_deadline_stays_open` | An order within its deadline stays open | #29 |
| checkout | `test_paid_order_never_expires` | A paid order never expires | #29 |
| checkout | `test_any_page_request_expires_overdue_orders` | Any page request expires overdue orders (middleware) | #29 |
| checkout | `test_artwork_awaiting_payment_cannot_be_relisted` | An artwork awaiting payment cannot be relisted | #23 |
| checkout | `test_artwork_can_be_relisted_after_the_order_expires` | An artwork can be relisted once its order expires | #23 |
| checkout | `test_sold_artwork_cannot_be_relisted` | A sold artwork can never be relisted | #23 |
| checkout | `test_artwork_can_be_relisted_after_an_auction_without_bids` | An artwork can be relisted after an auction without bids | #23 |
| checkout | `test_winner_sees_the_notice_with_the_deadline_on_every_page` | The winner sees "You won …. Pay by …" on every page | #29 |
| checkout | `test_other_users_and_visitors_see_no_notice` | Other users and visitors see no notice | #29 |
| checkout | `test_notice_disappears_when_the_order_expires` | The notice disappears when the order expires | #29 |
| auctions | `test_edit_page_warns_that_saving_cancels_the_auction` | Editing an artwork at auction shows a warning and a confirmation box | Fix |
| auctions | `test_no_warning_without_a_live_auction` | No warning or box without a live auction | Fix |
| auctions | `test_saving_without_confirming_changes_nothing` | Saving without confirming shows an error and changes nothing | Fix |
| auctions | `test_confirmed_edit_cancels_the_auction_and_says_so` | A confirmed edit cancels the auction and sends the artwork to review, with a message | Fix |
| auctions | `test_review_cancels_only_the_live_auction` | Only the live auction is cancelled, never an ended one | Fix |
| auctions | `test_artwork_whose_auction_ended_without_bids_can_be_deleted` | An artwork whose auction ended without bids can be deleted | Fix |
| auctions | `test_delete_page_warns_that_a_live_auction_ends_too` | The delete page warns that a live auction ends too | Fix |
| auctions | `test_artwork_in_a_live_auction_without_bids_can_be_deleted` | An artwork in a live auction without bids can be deleted | Fix |
| auctions | `test_artwork_with_bids_is_never_deleted_with_its_auctions` | An artwork with bids is never deleted | Fix |
| checkout | `test_highest_bidder_in_an_open_auction_is_winning` | The highest bidder in an open auction reads "Winning" | #28 |
| checkout | `test_overtaken_bidder_is_outbid` | An overtaken bidder reads "Outbid" | #28 |
| checkout | `test_winner_waiting_to_pay` | The winner reads "Won · Payment pending" | #28 |
| checkout | `test_winner_who_paid` | A winner who paid reads "Won · Paid" | #28 |
| checkout | `test_winner_who_did_not_pay_in_time` | A winner who did not pay in time reads "Won · Payment expired" | #28 |
| checkout | `test_bidder_who_did_not_win_lost` | A bidder who did not win reads "Lost" | #28 |
| checkout | `test_auctions_bid_on_are_listed_once_each` | Each auction bid on is listed once, however many bids | #28 |
| checkout | `test_live` | A live auction reads "Live" for its artist | #21 |
| checkout | `test_ended_without_bids_is_unsold` | An auction ended without bids reads "Unsold" | #21 |
| checkout | `test_ended_with_a_winner_awaits_payment` | An auction with a winner reads "Awaiting payment" | #21 |
| checkout | `test_paid_is_sold` | A paid auction reads "Sold" | #21 |
| checkout | `test_unpaid_in_time_is_payment_expired` | An unpaid auction reads "Payment expired" | #21 |
| checkout | `test_cancelled` | A cancelled auction reads "Cancelled" | #21 |
| checkout | `test_buyer_sees_their_bids_with_price_and_status` | The account page lists the buyer's bids with price and status | #28 |
| checkout | `test_buyer_without_bids_is_told_so` | A buyer without bids is told so | #28 |
| checkout | `test_buyer_never_sees_other_peoples_bids` | Nobody sees other people's bids | #28 |
| checkout | `test_buyer_without_artist_profile_has_no_sales_section` | Users without an artist profile have no Sales section | #21 |
| checkout | `test_artist_sees_their_sales_with_final_price_and_result` | The artist sees their sales with the final price and result | #21 |
| checkout | `test_artist_never_sees_other_artists_sales` | An artist never sees another artist's sales | #21 |
| checkout | `test_auction_past_its_end_is_shown_as_closed` | An auction past its end is shown as closed | #21 |
| accounts | `test_visitor_sees_sell_and_log_in` | Visitors see "Sell" and one "Log in", not "Register" or "Account" | #42, #65 |
| accounts | `test_logged_in_user_sees_account_link` | Logged-in users see "Account" instead of "Register" | #42 |
| accounts | `test_personal_links_live_on_the_account_page_not_the_menu` | "My artworks" and "Artist profile" are no longer in the menu | #42 |
| accounts | `test_account_link_is_marked_on_the_account_page` | "Account" is marked as the current page on the account page | #42 |
| accounts | `test_sell_sends_a_visitor_to_log_in` | "Sell" sends a visitor to the login page | #42 |
| accounts | `test_sell_sends_a_buyer_to_become_an_artist` | "Sell" sends a user without a profile to "Become an artist" | #42 |
| accounts | `test_visitor_is_sent_to_log_in` | The account page is for logged-in users only | #42 |
| accounts | `test_page_shows_the_users_details` | The account page shows the user's username and email | #42 |
| accounts | `test_buyer_is_invited_to_become_an_artist` | A user without a profile is invited to become an artist | #42 |
| accounts | `test_artist_sees_their_artist_links` | An artist reaches their artworks, profile and public page from the account page | #42 |
| checkout | `test_visitor_is_sent_to_log_in` | Checkout is for logged-in users only | #30 |
| checkout | `test_another_user_cannot_find_the_order` | Another user's order is not found (404) | #30 |
| checkout | `test_paid_order_cannot_be_paid_again` | A paid order cannot be paid again | #30 |
| checkout | `test_order_past_its_deadline_cannot_be_paid` | An order past its deadline cannot be paid | #30 |
| checkout | `test_pending_notice_offers_pay_now` | The payment notice offers "Pay now" | #30 |
| checkout | `test_page_shows_the_total_set_by_the_server` | The checkout shows the total set by the server | #30 |
| checkout | `test_order_total_adds_shipping_to_the_winning_bid` | The total is the winning bid plus shipping | #30 |
| checkout | `test_valid_address_is_saved_and_leads_to_payment` | A valid address is saved and leads to payment | #30 |
| checkout | `test_missing_address_shows_errors_and_saves_nothing` | A missing address shows errors and saves nothing | #30 |
| checkout | `test_address_is_prefilled_from_the_last_order` | The address is prefilled from the buyer's last order | #30 |
| checkout | `test_payment_needs_a_shipping_address_first` | Payment needs a shipping address first | #30 |
| checkout | `test_payment_intent_is_created_for_the_server_amount` | The Stripe payment is created for the server's amount | #30 |
| checkout | `test_a_second_visit_reuses_the_payment_intent` | A second visit reuses the same Stripe payment | #30 |
| checkout | `test_successful_payment_is_acknowledged_but_not_yet_paid` | A successful payment is acknowledged but not yet marked paid | #30 |
| checkout | `test_failed_payment_explains_and_offers_another_try` | A failed payment explains and offers another try | #30 |
| checkout | `test_signed_success_marks_the_order_paid` | Stripe's signed notice of success marks the order paid, with the time | #30 |
| checkout | `test_repeated_notice_changes_nothing` | A repeated notice changes nothing | #30 |
| checkout | `test_forged_signature_is_refused` | A forged signature is refused (400) | #30 |
| checkout | `test_notice_without_signature_is_refused` | A notice without a signature is refused (400) | #30 |
| checkout | `test_amount_different_from_the_total_is_not_paid` | An amount Stripe confirms that differs from the order's total is not marked paid | #30 |
| checkout | `test_unknown_payment_changes_nothing` | A payment that belongs to no order changes nothing | #30 |
| checkout | `test_other_events_are_acknowledged_and_ignored` | Other events are acknowledged and ignored | #30 |
| checkout | `test_payment_confirmed_after_the_deadline_still_counts` | A payment confirmed just after the deadline still counts | #30 |
| checkout | `test_signed_notice_stripe_does_not_confirm_is_not_paid` | A signed notice that Stripe itself does not confirm marks nothing paid | #30 |
| checkout | `test_get_is_not_allowed` | The webhook accepts POST only (405) | #30 |
| checkout | `test_paid_order_ends_the_notice_and_reads_sold` | A paid order ends the "Pay now" notice and reads "Sold" | #30 |
| checkout | `test_visitor_is_sent_to_log_in` | The purchase page is for logged-in users only | #32 |
| checkout | `test_buyer_sees_order_and_shipping_details` | The buyer sees the order, the total, the address and the dispatch time | #32 |
| checkout | `test_page_has_a_certificate_of_authenticity` | The page has a certificate with artist, medium, size, year and signature | #32 |
| checkout | `test_another_user_cannot_find_the_purchase` | Another user's purchase is not found (404) | #32 |
| checkout | `test_unpaid_order_has_no_purchase_page` | An unpaid order has no purchase page (404) | #32 |
| checkout | `test_account_page_links_a_paid_win_to_its_purchase` | The account page links a paid win to its purchase page | #32 |
| checkout | `test_visitor_is_sent_to_log_in` | The artist's sale page is for logged-in users only | #22 |
| checkout | `test_artist_sees_where_to_send_a_paid_sale` | The artist sees the buyer's name, address and the dispatch time of a paid sale | #22 |
| checkout | `test_unpaid_sale_shows_no_address` | An unpaid sale shows no address (404) | #22 |
| checkout | `test_another_artist_cannot_find_the_sale` | Another artist cannot find the sale (404) | #22 |
| checkout | `test_buyer_cannot_open_the_artists_page` | The buyer cannot open the artist's page (404) | #22 |
| checkout | `test_account_page_links_a_paid_sale_to_its_shipping_details` | The Sales table links a paid sale to its shipping details | #22 |
| checkout | `test_account_page_shows_no_link_before_payment` | Before payment, the Sales table shows no link and no address | #22 |
| checkout | `test_orders_are_listed_with_their_payment_status` | The admin panel lists every order with its payment status | #38 |
| checkout | `test_orders_can_be_filtered_by_status` | Orders can be filtered by status | #38 |
| checkout | `test_order_page_shows_the_shipping_address` | An order's admin page shows the shipping address | #38 |
| checkout | `test_orders_cannot_be_added` | Orders cannot be added in the admin panel (403) | #38 |
| checkout | `test_orders_cannot_be_changed` | Orders cannot be changed in the admin panel (403); the status stays | #38 |
| checkout | `test_orders_cannot_be_deleted` | Orders cannot be deleted in the admin panel (403) | #38 |
| checkout | `test_artwork_page_leaves_out_an_empty_country` | With no ships-from country, the artwork page shows the shipping price without "from" | Bug fix |
| checkout | `test_free_shipping_leaves_out_an_empty_country` | Free shipping with no country reads "Free shipping", without "from" | Bug fix |
| checkout | `test_bid_confirmation_leaves_out_an_empty_country` | The bid confirmation page leaves out an empty country | Bug fix |
| checkout | `test_purchase_page_leaves_out_an_empty_country` | The purchase page leaves out an empty country in the summary and the delivery text | Bug fix |
| checkout | `test_no_choice_when_the_artist_does_not_offer_framing` | No framing choice when the artist offers no frame | #41 |
| checkout | `test_choice_shows_the_total_and_dispatch_of_each_option` | Each option shows its total and dispatch time | #41 |
| checkout | `test_choice_is_required_when_framing_is_offered` | When a frame is offered, the buyer must choose; nothing is saved without it | #41 |
| checkout | `test_order_copies_dispatch_days_when_the_auction_closes` | A new order starts unframed, with the artwork's dispatch days | #41 |
| checkout | `test_framed_adds_the_frame_price_and_days` | Framed adds the frame price to the total and the extra days to dispatch | #41 |
| checkout | `test_unframed_keeps_the_winning_bid_and_shipping` | Changing back to unframed restores the total and dispatch time | #41 |
| checkout | `test_a_frame_cannot_be_forced_when_it_is_not_offered` | A forged "framed" choice is ignored when no frame is offered | #41 |
| checkout | `test_order_keeps_its_frame_price_if_the_artist_changes_it` | The order keeps its frame price if the artist changes it later | #41 |
| checkout | `test_summary_lists_the_frame` | The order summary lists the frame and its price | #41 |
| checkout | `test_a_changed_choice_updates_the_payment_amount` | A changed total updates the amount on Stripe before payment | #41 |
| checkout | `test_an_unchanged_amount_is_not_sent_again` | An unchanged total is not sent to Stripe again | #41 |
| checkout | `test_purchase_page_shows_the_frame_and_its_dispatch_time` | The purchase page shows the frame and the order's dispatch time | #41 |
| home | `test_demo_accounts_log_in_with_the_demo_password` | The demo artists and collectors log in with `DEMO_PASSWORD` | Demo data |
| home | `test_artists_have_their_display_names` | The two demo artists show as "Rai" and "Edna Lima" | Demo data |
| home | `test_curator_is_staff_with_its_own_password` | The curator is staff and uses `DEMO_ADMIN_PASSWORD`, never the public demo password | Demo data |
| home | `test_an_existing_curator_keeps_its_password` | An existing curator's password is never changed | Demo data |
| home | `test_twenty_five_artworks_with_images_and_alt_text` | Twenty-five artworks, each with an image and alternative text | Demo data |
| home | `test_coil_delta_and_shield_are_prints_by_rai` | Coil, Delta and Shield are Rai's prints, same medium and size, on auction | Demo data |
| home | `test_both_artists_have_their_portrait` | Rai and Edna Lima are created with their portraits | Demo data |
| home | `test_missing_portraits_are_added_to_an_existing_demo` | A demo seeded before the portraits gets them on the next run ("added 2 portraits") | Demo data |
| home | `test_a_portrait_already_chosen_is_kept` | A portrait the artist chose is never replaced | Demo data |
| home | `test_bust_waits_for_curation` | Bust is pending and has no auction | Demo data |
| home | `test_pillar_is_sold_and_paid` | Pillar's auction has ended and its order is paid by `collector-b` | Demo data |
| home | `test_knot_is_on_sale_without_bids` | Knot is live, with no bids | Demo data |
| home | `test_heat_awaits_payment_and_offers_a_frame` | Heat awaits payment from `collector-a`, with a frame on offer | Demo data |
| home | `test_three_live_auctions_have_bids_from_collectors` | Crossing, Green Eye and Violin in Blue are live, led by a collector's bid | Demo data |
| home | `test_cairn_ends_within_a_day` | Cairn is live and ends within 24 hours | Demo data |
| home | `test_three_live_auctions_have_no_bids_yet` | Hook, Blue Portrait and Calla Lilies are live without bids | Demo data |
| home | `test_running_it_again_changes_nothing` | Running the command again creates nothing and says the data already exists | Demo data |
| home | `test_new_artworks_are_added_to_an_existing_demo` | On a demo seeded with ten artworks, the command adds only the ten missing ones | Demo data |
| home | `test_without_a_demo_password_nothing_is_created` | Without `DEMO_PASSWORD` the command stops and creates nothing | Demo data |
| home | `test_sold_price_is_only_given_for_paid_orders` | `with_sold_price()` gives the winning bid of a paid sale, and nothing for a sale awaiting payment | #44 |
| home | `test_sold_artwork_shows_sold_and_its_final_price` | A sold artwork's caption reads "Sold · €130" | #44 |
| home | `test_sold_artwork_shows_its_own_image_as_decoration` | A sold artwork shows its own image, linked to its page, with empty alt text, hidden from the keyboard and screen readers (replaced the particles test on 29 Dec) | #44, Design |
| home | `test_ghost_still_links_to_the_artwork_page` | The ghost still links to the artwork page | #44 |
| home | `test_artwork_page_still_shows_the_image_once_sold` | The artwork page keeps the image after the sale | #44 |
| home | `test_artwork_page_says_sold_for_the_final_price` | A sold artwork's page reads "Sold for €130" instead of "Not at auction" | Polish |
| home | `test_artwork_page_awaiting_payment_is_not_sold` | An artwork waiting for payment is not called sold | Polish |
| home | `test_artwork_awaiting_payment_is_not_a_ghost` | An artwork waiting for payment keeps its image | #44 |
| home | `test_artwork_without_a_sale_shows_its_image` | An artwork without a sale keeps its image | #44 |
| checkout | `test_format_euros_groups_thousands` | Messages read "€1,170" and "€1,170.50" | Polish |
| checkout | `test_artwork_page_groups_the_current_price` | The artwork page reads "€1,200"; the bid field keeps the plain number 1200 | Polish |
| checkout | `test_checkout_groups_the_total` | The checkout total reads "€1,525" | Polish |
| checkout | `test_ghost_groups_the_final_price` | The ghost reads "Sold · €1,500" | Polish |
| home | `test_unknown_address_shows_the_custom_404_page` | An unknown address shows the custom 404 page with a link home | Polish |
| home | `test_404_page_keeps_the_main_navigation` | The 404 page keeps the main navigation | Polish |
| home | `test_500_page_leads_back_home_without_a_request` | The 500 page renders on its own and links home | Polish |
| home | `test_shows_the_starting_price_and_time_left` | An artwork at auction shows "€100 · 7 days left" on the home page | Polish |
| home | `test_shows_the_highest_bid_once_there_are_bids` | After a bid, the home page shows the highest bid | Polish |
| home | `test_artwork_not_at_auction_shows_no_price` | An artwork not at auction shows no price or time | Polish |
| home | `test_queries_do_not_grow_with_the_number_of_artworks` | The home page uses the same number of queries for 2 or 6 artworks | Polish |
| home | `test_home_page_leads_to_all_auctions` | The home page ends with a "See all auctions" link | Polish |
| checkout | `test_test_mode_shows_the_test_card` | With test keys, the payment page names the test card | Design |
| checkout | `test_live_keys_hide_the_test_card` | With live keys, the test card is not shown | Design |
| home | `test_footer_closes_every_page_quietly` | Every page ends with the footer, without the student note | Design |
| home | `test_footer_offers_the_ways_in_by_group` | Explore, Account and House, with a link to the privacy page | Footer |
| home | `test_menu_offers_search_on_every_page` | The menu's magnifier leads to the auctions search, named Search auctions | #58 |
| home | `test_menu_button_is_two_lines_named_for_screen_readers` | The phone's menu button is two lines named Menu, with no Bootstrap icon | Phone |
| auctions | `test_search_from_the_menu_opens_the_search` | Arriving from the magnifier opens the panel with the cursor in Search | #58 |
| auctions | `test_list_alone_keeps_the_search_folded` | The list alone keeps the panel folded and takes no focus | #58 |
| accounts | `test_menu_offers_one_door_marked_on_register` | The menu has one Log in, marked as current on the register page too | #65 |
| home | `test_footer_offers_the_house_email` | Every page's footer has a Contact link to the house's email, with a drawn arrow, never the emoji-prone character | #57, #62 |
| home | `test_says_whom_to_write_to` | The privacy page names the house's email | #57 |
| home | `test_footer_offers_one_way_to_sell` | One "Sell your work" button, to For artists | Footer |
| home | `test_footer_offers_account_ways_by_state` | Log in and Create an account for visitors; Your account once logged in | Footer |
| home | `test_social_links_open_in_a_new_tab_with_a_name` | Instagram and YouTube open in a new tab, each named for screen readers | Footer |
| home | `test_privacy_page_is_public` | The privacy page opens for everyone | Privacy |
| home | `test_names_each_cookie_and_why` | It names sessionid, csrftoken, theme and view, four cookies, and says there is no tracking | Privacy |
| home | `test_says_card_details_never_reach_the_house` | It says card details go only to Stripe | Privacy |
| home | `test_without_the_demo_it_stops_with_an_error` | `refresh_demo` stops with an error when there is no demo | Demo refresh |
| home | `test_open_auction_gets_a_later_end` | An open demo auction ending soon gets a later end | Demo refresh |
| home | `test_open_auction_keeps_its_bids` | An extended auction keeps its bids | Demo refresh |
| home | `test_ending_soon_still_ends_within_a_day` | Cairn still ends within a day after a refresh | Demo refresh |
| home | `test_ended_auction_without_bids_is_relisted` | A demo auction that ended without bids is auctioned again | Demo refresh |
| home | `test_unpaid_win_past_its_deadline_is_relisted_with_bids` | A win left unpaid past 48 hours lapses, and the artwork is relisted with bids | Demo refresh |
| home | `test_unpaid_win_within_its_deadline_is_kept` | A payment still within its deadline is left as it is | Demo refresh |
| home | `test_paid_sale_is_left_as_it_is` | A paid sale is never changed | Demo refresh |
| home | `test_knot_goes_back_on_sale_with_no_trace_of_the_sale` | On a site seeded with Knot sold, Knot's demo sale is removed and Knot is live again, with no bids | Demo sale move |
| home | `test_pillar_is_sold_and_paid_by_collector_b` | Pillar becomes the demo sale, paid by `collector-b` | Demo sale move |
| home | `test_running_twice_moves_the_sale_once` | Running it twice moves the sale only once | Demo sale move |
| home | `test_knot_bought_by_a_real_user_is_left_as_it_is` | If a real user bought Knot, nothing moves | Demo sale move |
| home | `test_pillar_with_a_real_bid_is_left_on_sale` | If a real user bid on Pillar, nothing moves | Demo sale move |
| home | `test_reports_the_sale_moved` | The command says "Sale moved: Knot to Pillar" | Demo sale move |
| home | `test_pending_artwork_gets_no_auction` | A pending artwork gets no auction | Demo refresh |
| home | `test_other_artists_auctions_are_left_as_they_are` | Other users' auctions are never changed | Demo refresh |
| home | `test_running_twice_relists_only_once` | Running it twice relists an artwork only once | Demo refresh |
| home | `test_reports_what_it_did` | The command says what it extended, relisted and left alone | Demo refresh |
| home | `test_hook_waits_for_collector_a_to_pay` | Hook waits for `collector-a`'s payment, due in about 48 hours | Demo refresh |
| home | `test_hook_old_auction_is_cancelled` | Hook's old auction is cancelled and a new one ends with collector-a's win | Demo refresh |
| home | `test_running_again_renews_the_deadline_only` | Running again only renews Hook's deadline | Demo refresh |
| home | `test_hook_with_a_real_bid_stays_live` | If a real user has bid on Hook, its auction is only extended | Demo refresh |
| home | `test_hook_paid_by_collector_a_waits_for_payment_again` | After collector-a's demo payment, Hook waits for collector-a's payment again, with a fresh 48 hours (replaced `test_paid_hook_is_left_as_it_is` on 30 Dec) | Demo refresh |
| home | `test_hook_bought_by_a_real_user_is_left_as_it_is` | A real buyer's purchase of Hook is never changed | Demo refresh |
| home | `test_other_paid_sales_by_collector_a_are_left_as_they_are` | Only Hook's demo purchase is removed: collector-a's paid Heat stays | Demo refresh |
| home | `test_reports_the_payment_waiting` | The command reports "Waiting for payment: Hook" | Demo refresh |
| auctions | `test_days_left` (TimeLeftShortTests) | In captions, time left reads "4 days left", without the end | Design |
| auctions | `test_hours_left` (TimeLeftShortTests) | "5 hours left" | Design |
| auctions | `test_minutes_left` (TimeLeftShortTests) | "12 minutes left" | Design |
| auctions | `test_ended` (TimeLeftShortTests) | "Ended" | Design |
| auctions | `test_caption_reads_in_two_lines` | On the auctions page: "by Artist", then "€120 · 7 days left" | Design |
| home | `test_caption_reads_in_two_lines` | On the home page: "by Artist", then "€100 · 7 days left" | Design |
| artworks | `test_wider_than_tall_is_landscape` | An artwork wider than tall is landscape | Design |
| artworks | `test_taller_or_square_is_not_landscape` | A tall or square artwork is not landscape | Design |
| home | `test_landscape_artwork_takes_a_wider_place` | Only the landscape artwork gets the wider place on the wall | Design |
| home | `test_three_artworks_have_a_photo_in_a_room` | Arch, Eclipse and Ring come with a photo in a room | Demo data |
| home | `test_a_missing_room_photo_is_added_to_an_existing_artwork` | Running the seed again adds a room photo to an artwork that has none | Demo data |
| home | `test_bar_names_the_work_that_ends_first` | The story's bar names the work on sale that ends first, as "Ending first:" | Story |
| home | `test_story_photos_come_as_webp_with_a_jpeg_fallback` | The three story photos come as WebP, with the JPEG kept in the img | Lighthouse |
| home | `test_a_phone_gets_two_ways_in` | On a phone the bar offers Live auctions, then Sell your work | Phone |
| home | `test_a_phone_caption_keeps_to_title_and_data` | On a phone the Drift's caption leaves out the artist, keeping to two lines | Phone |
| home | `test_ending_first_and_artists_wait_for_a_wider_screen` | Ending first and the word for artists show from a tablet up | Phone |
| home | `test_three_steps_each_with_its_picture` | Three steps, each with its fixed photo: the artist in the studio, the hand with the brush, and a large work in a calm, sunlit living room | Story |
| home | `test_headline_stays_one_main_heading` | The first sentence is the only main heading; the other two are in the page as text | Story |
| home | `test_says_plainly_what_the_site_is` | With or without a story, the first screen says "Original art, sold at auction." | Story |
| home | `test_ways_in_are_always_there` | "Explore the works", "How it works" and the artists' link are always there | Story |
| home | `test_story_is_told_even_with_nothing_on_sale` | With nothing on sale, the three steps still show, without "Ending first:" | Story |
| home | `test_header_lies_over_the_story_only_on_the_home_page` | The menu lies over the story on the home page only | Story |
| home | `test_header_lies_over_the_story_with_nothing_on_sale` | The menu lies over the story even with nothing on sale | Story |
| home | `test_how_it_works_gives_the_facts` | How it works gives the 48 hours to pay and "No buyer's fee" | Story |
| home | `test_artworks_on_sale_stay_on_the_drift` | Artworks on sale also stay on the Drift | Story |
| home | `test_the_home_page_hangs_the_full_wall` | The home page has the room at full light; only the auctions list keeps it soft | Dark wall |
| home | `test_collection_has_a_title_and_counts_the_works_on_auction` | "Live auctions", with the number of works open for bids (sold works not counted) | Dark wall |
| home | `test_one_work_on_auction_reads_in_the_singular` | One work reads "1 work open for bids" | Dark wall |
| home | `test_how_it_works_opens_on_request` | How it works is folded in a `details` element, its button marked with a plus | Dark wall |
| home | `test_how_it_works_reads_as_three_numbered_steps` | Open, it reads 01 Curated originals, 02 Highest bid wins, 03 From the studio to you | Dark wall |
| home | `test_the_wall_shows_only_works_still_to_buy` | A sold work is not on the wall | Recently sold |
| home | `test_sold_works_gather_under_recently_sold` | It shows under "Recently sold" with "Sold · €130" | Recently sold |
| home | `test_recently_sold_shows_four_at_most` | Five sales show four | Recently sold |
| home | `test_no_sales_means_no_recently_sold` | Without sales the section is left out | Recently sold |
| home | `test_light_crosses_the_room_by_script` | The page loads the script that moves the light | Dark wall |
| home | `test_the_wall_leaves_out_works_with_no_live_auction` | A work whose auction ended unsold, or that was never auctioned, waits off the wall | Bug fix |
| home | `test_sun_through_leaves_lies_on_the_wall` | The wall carries the layer of sun through leaves, and its image exists | Daylight |
| home | `test_moonlight_through_leaves_has_its_own_image` | The Black wall's moonlight through leaves has its own image | Daylight |
| home | `test_caption_links_the_artist_to_their_portfolio` | In a caption, the artist's name links to their portfolio | Artist link |
| home | `test_story_links_the_artist_to_their_portfolio` | The story's caption links the artist too | Artist link |
| home | `test_site_opens_in_black` | Every page opens in Black, with Bootstrap's dark mode | Theme |
| home | `test_chosen_theme_is_remembered` | A visitor who chose White sees White | Theme |
| home | `test_unknown_theme_in_the_cookie_falls_back_to_black` | An unknown value in the cookie gives Black | Theme |
| home | `test_choosing_a_theme_keeps_it_and_returns_to_the_page` | Choosing a theme keeps it in a cookie and returns to the same page | Theme |
| home | `test_theme_changes_only_by_post` | The theme cannot be changed by a link (GET is refused) | Theme |
| home | `test_unknown_choice_changes_nothing` | An unknown theme sets no cookie | Theme |
| home | `test_never_returns_to_another_site` | A way back to another site is not followed | Theme |
| home | `test_switch_marks_the_theme_in_use` | The switch marks the theme in use as pressed, named Dark (Black) and Light (White) | Theme |
| home | `test_theme_is_chosen_in_the_menu_not_the_footer` | The half-filled circle named Theme opens the choices in the menu; the footer has none | Theme |
| artworks | `test_room_image_is_optional` | An artwork is valid without a photo in a room | Room photo |
| artworks | `test_room_image_is_saved_with_the_artwork` | The artist can add a photo in a room | Room photo |
| artworks | `test_room_image_in_another_format_is_refused` | A room photo in another format is refused, as for the main image | Room photo |
| artworks | `test_artwork_page_shows_the_room_image` | The artwork page shows the photo in a room, with alternative text | Room photo |
| artworks | `test_artwork_page_without_a_room_image_shows_none` | Without a room photo, the page shows no empty picture | Room photo |
| artworks | `test_image_is_dropped_in_a_paper_folder` | The submit page has the drop zone, its words, the preview and its script | Upload folder |
| artworks | `test_the_file_input_stays_a_real_input` | The image is still a real file input with its label, for the keyboard and screen readers | Upload folder |
| artworks | `test_details_come_in_short_groups` | The work and Shipping are groups; framing and the room photo fold away | Upload folder |
| artworks | `test_says_what_happens_next` | The page says what happens after Submit | Upload folder |
| artworks | `test_a_submission_still_works` | A submission through the new form is saved | Upload folder |
| artworks | `test_errors_open_the_group_they_belong_to` | An error in framing opens its folded group, and only that one | Upload folder |
| artworks | `test_queryset_finds_approved_works_never_auctioned` | Only approved works with no auction yet are found; a pending one is not | Approval notice |
| artworks | `test_artist_is_told_and_can_start_the_auction` | The artist sees "Knot was approved." with a link to start its auction | Approval notice |
| artworks | `test_no_notice_once_the_auction_has_started` | The notice goes once the auction exists | Approval notice |
| artworks | `test_no_notice_for_a_work_still_waiting` | A pending work gives no notice | Approval notice |
| artworks | `test_nobody_else_sees_it` | Visitors and other artists never see it | Approval notice |
| home | `test_a_sale_reads_as_four_numbered_steps` | The four steps of a sale use the shared numbered steps, with no icons | For artists |
| home | `test_faq_opens_under_the_steps` | Under the always-open steps, FAQ opens four questions, each a line that opens its own answer, with no numbers | For artists, #70 |
| home | `test_the_room_lies_behind_the_page` | The page has the home page's light and leaves, and its script | For artists |
| home | `test_artist_tile_shows_the_portrait_when_there_is_one` | An artist's tile shows their portrait, or one of their works if they have none | For artists |
| artworks | `test_artist_chooses_style_colour_and_mood` | The artist's form saves a style, colour and mood | Tags |
| artworks | `test_each_one_is_required` | A submission without style, colour or mood shows an error | Tags |
| artworks | `test_a_choice_outside_the_list_is_refused` | A value outside the fixed lists is refused | Tags |
| artworks | `test_the_lists_read_in_plain_words` | The lists read "Black & white", "Line drawing" and so on | Tags |
| artworks | `test_curator_can_correct_style_colour_and_mood` | The admin can change the tags and filter by them | Tags |
| artworks | `test_cloudinary_image_is_sized_and_laid_on_white` | A Cloudinary picture is asked for at the width of its place, on white, in an automatic format | Bug fix |
| artworks | `test_other_storage_keeps_its_url` | Pictures from any other storage keep their URL | Bug fix |
| artworks | `test_no_image_gives_an_empty_url` | No image gives an empty URL instead of an error | Bug fix |
| auctions | `test_queryset_searches_title_artist_medium_and_description` | The search looks in the title, artist, medium and description, ignoring case | Search |
| auctions | `test_search_matches_the_start_of_words` | "rai" finds the artist Rai and not "Blue Portrait"; "port" finds Blue Portrait | Search |
| auctions | `test_search_by_keyword` | A word from the description finds the work | Search |
| auctions | `test_empty_search_shows_every_auction` | Spaces alone show every auction | Search |
| auctions | `test_filter_by_style_colour_or_mood` | Each filter narrows the list on its own | Search |
| auctions | `test_filters_and_search_combine` | Words and filters combine | Search |
| auctions | `test_a_value_outside_the_lists_is_ignored` | A made-up filter value in the address shows every auction, not an error | Search |
| auctions | `test_no_match_says_so_and_offers_to_clear` | No match says so and links to every auction | Search |
| auctions | `test_filter_form_keeps_the_choices` | The form keeps the words and choices after Show | Search |
| auctions | `test_queryset_filters_by_shape` | The queryset finds vertical, horizontal and square works from their height and width | Shape filter |
| auctions | `test_filter_by_shape` | The Shape filter narrows the list | Shape filter |
| auctions | `test_filters_fold_behind_one_button` | The filters are closed behind one Filter button | Auctions page |
| auctions | `test_filters_stay_open_while_they_narrow_the_list` | With a filter applied, the panel loads open | Auctions page |
| auctions | `test_count_says_how_many_are_live_or_match` | The count reads "2 live auctions", or "1 matches your search" | Auctions page |
| auctions | `test_search_lives_on_the_auctions_page_only` | The home page has no search; the auctions page has one | Search |
| home | `test_every_artwork_has_a_style_colour_and_mood` | Every demo artwork has a style, colour and mood; Heron is Line drawing, Black & white, Calm | Demo data |
| home | `test_existing_artworks_get_their_missing_tags` | Demo artworks created before the tags get them on the next run | Demo data |
| home | `test_tags_already_chosen_are_kept` | Only blank tags are filled; a changed one is kept | Demo data |
| home | `test_page_speaks_to_artists` | The page opens for everyone with its heading | For artists |
| home | `test_states_the_terms_honestly` | It states the 5% commission, never more, and payment within 48 hours | For artists |
| home | `test_shows_works_already_sold_as_ghosts` | A paid sale shows with its title, "Sold · €130" and its image, as on the home page | For artists |
| home | `test_no_sales_means_no_sold_section` | Without sales, the sold section is left out | For artists |
| home | `test_lists_artists_with_their_public_works` | An artist shows in a tile with a link to their portfolio, "Ships from Portugal", "2 works" and their bio; a pending work is not counted, and an artist with only pending works is left out | For artists |
| home | `test_start_selling_leads_to_submitting_a_work` | Both Start selling buttons lead to submitting a work | For artists |
| home | `test_sell_in_the_menu_leads_here_for_visitors_and_buyers` | Sell in the menu leads visitors and buyers to this page | For artists |
| home | `test_sell_marks_this_page_as_current` | On this page, Sell is marked as the current page | For artists |
| home | `test_the_hero_waits_for_a_work_on_a_plinth` | The page opens on the plinth photo with "This place is waiting for your work.", and no charcoal stroke | For artists |
| checkout | `test_commission_is_five_percent_of_the_winning_bid` | A €130 win gives a €6.50 commission | Commission |
| checkout | `test_commission_is_rounded_to_the_cent` | €133.33 gives €6.67 | Commission |
| checkout | `test_artist_receives_the_rest_with_shipping_and_frame` | €130 − €6.50 + €25 shipping + €60 frame = €208.50 for the artist | Commission |
| checkout | `test_the_buyer_pays_no_fee` | The buyer's total stays the bid plus shipping: no fee | Commission |
| checkout | `test_sale_page_shows_the_artist_what_they_receive` | The sale page shows "Commission, 5%", "−€6.50" and "You receive €148.50" | Commission |
| accounts | `test_file_input_has_no_autocomplete` | File inputs carry no `autocomplete` attribute, which HTML does not allow on them | Valid HTML |
| accounts | `test_search_field_has_one_type` | The search field is written `type="search"` once, not twice | Valid HTML |
| accounts | `test_login_is_a_card_with_the_studio_photo` | Log in opens on the card, with the studio photo and "Every work here was made by hand." | The door |
| accounts | `test_register_is_the_same_card_with_the_hand_photo` | Create an account uses the same card, with the photo of the hand | The door |
| accounts | `test_both_doors_share_one_fixed_card` | Log in and Create an account carry the same fixed card class | The door, #53 |
| accounts | `test_a_phone_sees_only_the_form` | On a phone Log in and Create an account hide the photo, so the form fills the first screen | Phone |
| accounts | `test_the_photo_is_decorative` | The photo has empty alt text, since the sentence says it in words | The door |
| accounts | `test_the_other_door_is_offered_before_the_form` | "New here?" and "Already have an account?" come before the form | The door |
| auctions | `test_end_time_is_a_valid_html_date_time` | The end time's `datetime` has no microseconds, so HTML accepts it | Valid HTML |
| auctions | `test_price_time_and_bid_stand_in_one_block` | Price, time left, the bid field, "Place a bid" and "You confirm it before it counts" stand in one block | Artwork page |
| auctions | `test_the_name_opens_a_card_about_the_artist` | "by Rai" opens a card with the artist's words, the curators' approval and a link to all their works | Artwork page |
| auctions | `test_the_card_counts_public_works_and_sales` | The card counts public works only ("2 works · 0 sold"), not pending ones | Artwork page |
| auctions | `test_more_by_the_artist_lists_their_other_works_on_sale` | More by Rai lists their other works on sale, not those without an auction | Artwork page |
| auctions | `test_similar_works_share_a_style_or_a_mood` | Similar works share the style or the mood; a work sharing neither is left out | Artwork page |
| auctions | `test_similar_works_leave_out_the_same_artist` | Similar works come from other artists only | Artwork page |
| auctions | `test_four_at_most_in_each_section` | Each row shows four at most | Artwork page |
| auctions | `test_no_sections_without_matches` | With no match, neither row is shown | Artwork page |
| accounts | `test_form_is_a_door_card_with_the_studio_photo` | Become an artist opens on the door's card with the studio photo | Design |
| accounts | `test_bio_box_is_short` | The bio box is four lines high | Design |
| accounts | `test_portrait_field_is_a_plain_file_picker` | The portrait is a plain file picker; the page shows the current portrait instead of a raw path | Design |
| artworks | `test_page_uses_the_shared_head_and_grid` | My artworks uses the shared section head, a count and the Grid | Design |
| artworks | `test_form_lies_on_a_paper_sheet` | The artwork form lies on a sheet of paper | Design |
| artworks | `test_confirmation_is_a_card_with_the_work` | Deleting a work is confirmed on the card, with the work | Design |
| auctions | `test_confirmation_is_a_card_with_the_work` | Confirming a bid shows the work on the card | Design |
| auctions | `test_page_is_a_card_with_the_work` | Start an auction shows the work on the card | Design |
| checkout | `test_step_is_a_card_with_the_work` (shipping and payment) | Both checkout steps show the work on the card | Design |
| checkout | `test_purchase_is_a_card_with_the_work_and_a_certificate` | The purchase is a card with the work, and the certificate a second sheet | Design |
| checkout | `test_sale_is_the_same_card_with_the_work` | The artist's sale uses the same card | Design |
| home | `test_error_pages_are_door_cards` | The 404 and 500 pages use the door's card | Design |
| artworks | `test_main_image_keeps_its_shape_before_it_loads` | The artwork page's image carries the work's size in cm, so the price and the bid never jump when it arrives | Lighthouse |
| artworks | `test_edit_without_a_new_image_keeps_one_stored_without_extension` | An edit that keeps an image stored on Cloudinary, whose name has no extension, is saved | Mentor's review |
| accounts | `test_saving_again_keeps_a_portrait_stored_without_extension` | The same for an artist's portrait | Mentor's review |
| home | `test_off_unless_the_setting_turns_it_on` | Without `DEMO_AUTO_REFRESH`, a visit never changes the demo | Demo for the assessor |
| home | `test_renews_when_the_payment_has_under_a_day_left` | A visit renews Hook's 48 hours when less than a day is left | Demo for the assessor |
| home | `test_renews_a_payment_already_past_its_deadline` | A lapsed payment is replaced by a fresh one, and the page still opens | Demo for the assessor |
| home | `test_leaves_a_fresh_demo_alone` | With a day or more left, nothing changes | Demo for the assessor |
| home | `test_hook_waits_again_once_collector_a_has_paid` | After collector-a pays for Hook, a visit puts Hook back to wait for payment | Demo for the assessor |
| home | `test_looks_once_an_hour_at_most` | A second visit within the hour does not look again | Demo for the assessor |
| home | `test_pages_still_open` | A site without demo data opens normally with the setting on | Demo for the assessor |
| home | `test_good_news_leaves_after_ten_seconds` | "You are logged in." is marked to close itself after ten seconds | Messages |
| home | `test_messages_script_is_loaded` | Every page loads `messages.js` | Messages |

`test_valid_submission_is_saved_as_pending_for_this_artist` now also checks that a submission leads to the artist's list.

`test_buyer_essentials_are_always_visible` now expects whole prices without decimals ("Shipping €25 from Portugal").

The fake Stripe payment used by the payment step tests now carries its amount, which the page compares with the order's total.

The demo data tests use small generated images, so they never need the real photos or Cloudinary.

The four ghost tests that keep an image or a link passed before the ghost was built. They stay as guards, so the ghost never hides an artwork that is not sold.

`test_framing_is_shown_when_available` now expects "+€60": the frame price uses the same format as every other price.

The query test passed before the change: it guards the home page against one query per artwork.

Result: 474 tests, all passing.

True simultaneous requests cannot be staged in a normal test, so the lock is proven in two parts: the SQL contains `FOR UPDATE`, and a bid from an out-of-date copy of the auction is checked again, and refused, after the lock.

With #42 the personal links moved from the menu to the account page, so the three older menu tests for "Become an artist", "Artist profile" and "My artworks" were replaced by the account page tests above.

The two "Sell" redirect tests passed before any code was written: the artist check from #17 already sends each user to the right place. They stay as a record of that behaviour.

The home page now reads artworks from the database, so its older tests moved from `SimpleTestCase` to `TestCase`.

The login and session tests for #39 passed before any code was written: Django already refuses inactive users. They stay as a guard for that rule.

The two "locked" tests stand in for the bid rule: they make the model report that an artwork cannot change and check that both views refuse. When bids exist in milestone 3, a test with a real bid joins them.

Uploads in the artwork tests are kept in memory, so the tests never send files to Cloudinary.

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

### Activate and edit an artist profile (#16)

| Action | Expected | Result |
| --- | --- | --- |
| Open the activation address while logged out | Sent to the login page; after logging in, back on "Become an artist" | Pass |
| Log in as a user without a profile | The menu shows "Become an artist" | Pass |
| Submit without a display name | "This field is required." under the display name field | Pass |
| Submit a display name and bio | Home page with "Your artist profile is active."; the menu shows "Artist profile" | Pass |
| Open the activation address again | Sent straight to the edit page | Pass |
| Edit the bio and save | "Your artist profile is updated." | Pass |
| Open the admin panel as the administrator | "Artist profiles" lists the new profile | Pass |
| Open the pages in mobile view | The form and the collapsed menu work and fit the screen | Pass |

### Cloudinary setup

| Action | Expected | Result |
| --- | --- | --- |
| Upload a one-pixel test image through Django's storage, then delete it | The image reaches the project's Cloudinary account under a `res.cloudinary.com` address, and the Cloudinary API then lists no files left | Pass |

### Submit an artwork (#17)

| Action | Expected | Result |
| --- | --- | --- |
| Open the submission address as a user without an artist profile | Sent to "Become an artist" with "Activate your artist profile to sell your work." | Pass |
| Log in as an artist | The menu shows "Sell" and "Artist profile" | Pass |
| Submit the empty form | An error under each required field | Pass |
| Add a framing price without framing days | "Add the extra days needed for framing." | Pass |
| Enter the year 2030 | "The year cannot be in the future." | Pass |
| Choose a GIF, or an image over 10 MB | An error under the image field | Pass |
| Open the file picker | Only JPG, PNG and WebP files can be chosen | Pass |
| Submit a valid artwork with a photo, on a slow connection (Slow 4G) | The button turns grey and reads "Uploading…", then the home page shows "Your artwork was submitted for review." | Pass |
| Open Artworks in the admin panel | The artwork is listed as Pending with the artist's name | Pass |
| Open the Cloudinary Media Library | The image is in the `ghost-art-house/artworks/` folder | Pass |
| Open the form in mobile view | The form fits the screen | Pass |

### Artwork size, signature and shipping (#17)

Added after comparing the artwork page with Catawiki, so buyers know what arrives and what it costs before bidding.

| Action | Expected | Result |
| --- | --- | --- |
| Open the submission form | Height, width, depth, a "Signed by the artist" checkbox beside its label, shipping price and country | Pass |
| Enter a height of 0 | An error under the height field | Pass |
| Leave the shipping price and country empty | An error under each field | Pass |
| Enter a shipping price of -5 | An error under the shipping price | Pass |
| Submit with free shipping (0) and no depth, the rest valid | The artwork is accepted | Pass |
| Open the earlier test artwork in the admin panel | It shows the placeholder size and shipping from the migration; corrected and saved | Pass |
| Open the form in mobile view | The form fits the screen | Pass |

### See artwork review status (#19)

| Action | Expected | Result |
| --- | --- | --- |
| Click "My artworks" as an artist | The artist's artworks, newest first, each with "Pending review" | Pass |
| Submit a new artwork | Lands on the list with the success message and the new artwork at the top | Pass |
| Approve an artwork in the admin panel | The list shows "Approved" in green | Pass |
| Reject an artwork in the admin panel with a reason | The list shows "Rejected" in red and "Reason:" with the text | Pass |
| Open the list address as a user without an artist profile | Sent to "Become an artist" | Pass |
| Open the list as an artist with no artworks | "You have not submitted any artworks yet." with a link to submit | Pass |
| Open the list in mobile view | Each image sits beside its details and nothing overflows | Pass |

### Edit or delete an artwork (#18)

| Action | Expected | Result |
| --- | --- | --- |
| Open "My artworks" | Each artwork has "Edit" and "Delete" | Pass |
| Edit an approved artwork | The form is filled in and shows the current image | Pass |
| Change the title and save without a new image | Back on the list with "Your changes were saved. The artwork will be reviewed again."; the title changed, the image stayed and the status is Pending review | Pass |
| Edit and replace the image | The new image shows; the old one is gone from the Cloudinary folder | Pass |
| Edit, then choose "Cancel" | Back on the list with nothing changed | Pass |
| Choose "Delete" | A confirmation page with the image and "This cannot be undone."; nothing is deleted yet | Pass |
| Choose "Keep it" | Back on the list; the artwork is still there | Pass |
| Confirm "Delete artwork" | Back on the list with a message; the image is gone from Cloudinary | Pass |
| Open another artist's edit address while logged in as a different artist | "Not found" page | Pass |
| Move through the list with Tab | Edit and Delete links receive a visible focus outline | Pass |
| Open the edit and delete pages in mobile view | Both pages fit the screen | Pass |

### Approve or reject artworks (#36)

| Action | Expected | Result |
| --- | --- | --- |
| Open Artworks in the admin panel | A thumbnail on each row, artworks waiting for review at the top, and no "Add artwork" button | Pass |
| Open an artwork | "Decision" (status and reason) first, then the large image and the artist's details as read-only text | Pass |
| Choose Rejected with no reason and save | "Give a reason when rejecting…" | Pass |
| Choose Rejected with a reason and save | Saved; the artist's list shows the reason | Pass |
| Change the same artwork to Approved | Saved; the artist's list shows "Approved" without the old reason | Pass |
| Select two artworks and run "Approve selected artworks" | "2 artwork(s) approved." | Pass |
| Use the status filter | The list shows only artworks with the chosen status | Pass |

### Deactivate an account (#39)

| Action | Expected | Result |
| --- | --- | --- |
| Open Users in the admin panel | An "Active" column and a filter by active status | Pass |
| Select an account and run "Deactivate selected accounts" | "1 account was deactivated." | Pass |
| Log in to the site with that account | "Please enter a correct username and password…"; not logged in | Pass |
| Run the action on your own account and another one | "You cannot deactivate your own account."; only the other account is deactivated | Pass |
| Open an account | No Delete button, and no "Delete selected users" action | Pass |
| Tick Active on the deactivated account and save | The account can log in again | Pass |

### Artwork page and enlarged view (#40, #14)

| Action | Expected | Result |
| --- | --- | --- |
| In "My artworks", click an artwork's title | Its page opens | Pass |
| Open your own pending artwork | "Pending review — only you can see this page." | Pass |
| Open the same address in a private window | "Not Found" (404) | Pass |
| Approve the artwork in the admin panel and open it in the private window | The page opens for anyone, without the notice | Pass |
| Read the page | Size, signature, shipping and "No buyer's fee" visible without opening anything | Pass |
| Open "About the work" and "Framing and dispatch" | Medium, year, description, dispatch time and framing details | Pass |
| Click the image | The artwork opens full screen | Pass |
| Close it with the X, with Esc, and with the keyboard only (Tab, Enter, Esc) | The larger view closes each time | Pass |
| View the page on a mobile screen | Image first, details below | Pass |

### Artist page and portrait (#11)

| Action | Expected | Result |
| --- | --- | --- |
| In Artist profile, upload a JPG or PNG portrait and save | "Saving…", then "Your artist profile is updated." | Pass |
| Click "View your public page" | Portrait, name, bio and approved artworks only | Pass |
| On an artwork page, click the artist's name | The artist's page opens | Pass |
| Upload a GIF or a file over 10 MB | A clear error; nothing is saved | Pass |
| Upload another portrait | The old file is removed from the Cloudinary folder | Pass |
| View the artist's page on a mobile screen | Portrait above the text, artworks in one column | Pass |

### Account page and menu (#42)

Accounts used: `artist-a` on the site (normal window), `buyer-b` on the site (private window) and a logged-out visitor.

| Action | Expected | Result |
| --- | --- | --- |
| As `artist-a`, open the home page | The menu shows "Sell", "Account" and "Log out" | Pass |
| Click "Account" | "My account" opens with username and email; "Account" is marked as the current page | Pass |
| Follow "My artworks", "Artist profile" and "View your public page" | Each page opens | Pass |
| As `buyer-b`, open `/accounts/` | The page invites the user to "Become an artist" | Pass |
| As `buyer-b`, click "Sell" | Sent to "Become an artist" | Pass |
| As a visitor, open `/accounts/` or click "Sell" | Sent to the login page | Pass |
| Open the menu in mobile view and move through it with Tab | The toggle opens and closes the menu; each link shows a visible focus outline | Pass |

### Start an auction (#20) and browse auctions (#8)

Accounts used: `artist-a` on the site (normal window) and a logged-out visitor on the site (private window).

| Action | Expected | Result |
| --- | --- | --- |
| As `artist-a`, open "My artworks" | Only approved artworks show "Start auction" | Pass |
| Submit the form with a starting price of 0 | An error next to the field; no auction starts | Pass |
| Submit €120 and 5 days | The artwork page opens with "Your auction is live. It ends …"; the button leaves "My artworks" | Pass |
| Open the same start address again | Back on "My artworks" with a clear error | Pass |
| As a visitor, click "Auctions" in the menu | "Auctions" is marked; the card shows image, title, artist, €120 and time left | Pass |
| View the list on a mobile screen | The cards stack in one column | Pass |

### Auction on the artwork page and bidding (#9, #26, #43)

Accounts used: a logged-out visitor, then a buyer on the site (private window), `artist-a` on the site (normal window) and `curator` in the admin panel. The buyer was `curator` logged in on the site, as the admin login also counts on the site; any account other than the artist's behaves the same. (Corrected on 11 Dec: this table first named `buyer-b`.)

| Action | Expected | Result |
| --- | --- | --- |
| As a visitor, open an artwork at auction | The panel shows the price, "No bids yet", the time left and "Log in to bid" | Pass |
| Click "Log in to bid" and log in as the buyer | Back on the same artwork, with a bid form | Pass |
| Bid below the minimum and click "Place bid" | A message with the reason; no confirmation page | Pass |
| Bid €130 and click "Place bid", then "Cancel" | The confirmation page shows the amount, shipping and "No buyer's fee"; Cancel saves nothing | Pass |
| Bid €130 again and click "Confirm bid" | "Your bid of €130 is the highest bid."; the panel shows "Current bid €130" and "1 bid" | Pass |
| As the same buyer, bid again | "You already have the highest bid." | Pass |
| As `artist-a`, open the artwork and "My artworks" | "This is your auction."; Edit and Delete are gone | Pass |
| As `curator`, open Bids in the admin panel | The bid is listed and cannot be added, changed or deleted | Pass |

### Close an auction and the payment deadline (#29, #23)

Accounts used: `curator` on the site (private window), as the winner; `artist-a` on the site (normal window); a logged-out visitor; and `curator` in the admin panel. To avoid waiting days, the end of the auction was moved one minute into the past in the development database.

| Action | Expected | Result |
| --- | --- | --- |
| As the winner, open the home page | The auction closes; the notice reads "You won Quiet Tide. Pay by Sun 13 Dec, 12:32 UTC." | Pass |
| Open the auction list and the artwork page | The same notice on every page | Pass |
| As `artist-a`, open "My artworks" | No "Start auction" for the artwork awaiting payment; Edit and Delete stay hidden | Pass |
| As a visitor, open the auction list and the artwork | No notice; "No live auctions right now."; "Not at auction right now." | Pass |
| As `curator`, open Auctions in the admin panel | The auction shows the status "Ended" | Pass |

### Edit or delete an artwork at auction (fix)

Accounts used: `artist-a` on the site (normal window) and a logged-out visitor.

| Action | Expected | Result |
| --- | --- | --- |
| As `artist-a`, start an auction for an approved artwork | "Your auction is live. It ends Fri 18 Dec, 14:29 UTC." | Pass |
| Click "Edit" on that artwork | "This artwork is at auction." and a confirmation box at the end of the form | Pass |
| Change the title and save without ticking the box | An error asks for confirmation; nothing is saved | Pass |
| Tick the box and save | "… The auction was cancelled."; the artwork shows "Pending review" | Pass |
| As a visitor, open the auction list | The artwork is no longer listed | Pass |
| As `artist-a`, delete the artwork | It is deleted with a confirmation message, with no error page | Pass |

### Bids and sales on the account page (#28, #21)

Accounts used: `curator` on the site (private window), as the winner of Quiet Tide; `artist-a` on the site (normal window); `buyer-b` on the site.

| Action | Expected | Result |
| --- | --- | --- |
| As `curator`, open the account page | Bids: Quiet Tide · €1000 · "Won · Payment pending" | Pass |
| As `artist-a`, open the account page | Sales: Quiet Tide · €1000 · "Awaiting payment"; Bids: "You have not placed any bids yet." with a link to the auctions | Pass |
| As `buyer-b`, open the account page | No one else's bids or sales; no Sales section | Pass |
| View the account page on a mobile screen | The tables fit the screen | Pass |

### Home page in Drift (#7)

Accounts used: `curator` in the admin panel (private window) and a logged-out visitor on the site.

| Action | Expected | Result |
| --- | --- | --- |
| As `curator`, approve three artworks | "3 artwork(s) approved." | Pass |
| As a visitor, open the home page | The sentence as heading, then the approved artworks with title and artist | Pass |
| Click an artwork | Its page opens | Pass |
| Reload several times | The composition never changes | Pass |
| Move through the page with Tab | Each artwork receives a visible focus outline, in reading order | Pass |
| View the home page on a mobile screen | One column with gentle offsets left and right | Pass |

### Checkout: shipping and payment (#30)

Accounts used: `curator` on the site, as the winner of Silent Bloom (€800 bid plus €550 shipping), and `artist-a` on the site. To avoid waiting days, the end of the auction was moved one minute into the past in the development database. Stripe in test mode, with Stripe's test cards.

| Action | Expected | Result |
| --- | --- | --- |
| As `curator`, click "Pay now" in the notice | "Checkout", "Step 1 of 2: delivery" with the total €1350 and "No buyer's fee" | Pass |
| Fill in the address and continue | "Step 2 of 2: payment", the address with a "Change" link, and Stripe's card form | Pass |
| Click "Pay €1350" with the card fields empty | Each card field is marked; the message appears above the button, which works again | Pass |
| Pay with the declined card 4000 0000 0000 0002 | "Your card was declined."; the button works again | Pass |
| Pay with the card 4242 4242 4242 4242 | Stripe accepts the payment | Pass |
| As `curator`, return to the checkout's complete page | The account page with "Payment received. Your order is confirmed as soon as Stripe notifies us." | Pass |
| As `artist-a`, open the checkout and payment pages of order 2 | Page not found (404) | Pass |
| View the payment step on a narrow screen | The summary, card form and button fit the screen | Pass |
| As `curator`, open the account page | Quiet Tide, unpaid since 13 Dec, reads "Won · Payment expired" | Pass |

The order stays "Payment pending" until Stripe's webhook confirms it, tested below. Stripe showed its messages in Portuguese, the browser's language.

### Payment confirmed by Stripe's webhook (#30)

Accounts used: `artist-a` on the site, to start an auction of Adam; `curator` on the site, as the winner (€100, free shipping). The Stripe CLI forwarded Stripe's notices to the local site. To avoid waiting days, the end of the auction was moved one minute into the past in the development database.

| Action | Expected | Result |
| --- | --- | --- |
| As `curator`, open the checkout of the new order | The address is prefilled from the last order; shipping reads "Free"; the total is €100 | Pass |
| Pay with the declined card 4000 0000 0000 0002 | The CLI shows `payment_intent.payment_failed` answered with `[200]`; the order is unchanged | Pass |
| Pay with the card 4242 4242 4242 4242 | The CLI shows `payment_intent.succeeded` answered with `[200]`; the order becomes "Paid" with its time | Pass |
| As `curator`, open the account page | Adam reads as paid | Pass |
| Reload any page | The "You won Adam" notice is gone | Pass |

The earlier Silent Bloom payment was made before the webhook existed, so its order stayed unpaid. This is the case the webhook prevents.

### Purchase page and certificate (#32)

Accounts used: `curator` on the site, as the buyer of Adam (paid through the webhook test above), and `artist-a` on the site.

| Action | Expected | Result |
| --- | --- | --- |
| As `curator`, open the account page (`/accounts/`) | The Adam row reads "Won · Paid" with a "View purchase" link | Pass |
| Click "View purchase" | "Your purchase", the date paid, the order summary without a payment deadline, the delivery address and the dispatch time | Pass |
| Read the certificate | Title, artist, medium, size, year, signature, buyer, date of sale and reference, in a white card | Pass |
| View the page on a narrow screen | The image, summary and certificate fit the screen | Pass |
| As `artist-a`, open `/checkout/3/purchase/` | Page not found (404) | Pass |

### Shipping details for the artist (#22)

Accounts used: `artist-a` on the site, as the artist of Adam (paid), and `curator` on the site, as its buyer.

| Action | Expected | Result |
| --- | --- | --- |
| As `artist-a`, open the account page (`/accounts/`) | The Adam row in Sales reads "Sold · Shipping details" | Pass |
| Click "Shipping details" | "Send Adam", the price and date paid, the buyer's name and address, and the dispatch time | Pass |
| View the page on a narrow screen | The address and text fit the screen | Pass |
| As `curator`, open `/checkout/3/sale/` | Page not found (404) | Pass |

### Orders in the admin panel (#38)

Accounts used: `curator` in the admin panel.

| Action | Expected | Result |
| --- | --- | --- |
| Open Checkout → Orders (`/admin/checkout/order/`) | Quiet Tide (Expired), Silent Bloom (Awaiting payment) and Adam (Paid), each with buyer, total and dates | Pass |
| Filter by "Paid" | Only Adam is listed | Pass |
| Open the Adam order | The Sale and Shipping address sections, with no Save or Delete button | Pass |
| Open the admin home page | Orders has no "+ Add" button | Pass |

### Shipping text without a country (bug fix)

Accounts used: `curator` on the site.

| Action | Expected | Result |
| --- | --- | --- |
| Open `/artworks/1/` (Adam, free shipping, no country) | "Free shipping", with no "from" | Pass |
| Open `/artworks/2/` (Silent Bloom) | "Shipping €550 from Switzerland", with no ".00" | Pass |
| Open `/checkout/3/purchase/` | "Shipping" in the summary without "from", and "rai-ghost sends the artwork within…" | Pass |

### Framing at checkout (#41)

Accounts used: `artist-a` and `curator` on the site. Quiet Tide offers a frame for €90 and 7 extra days; the auction was ended in the development database.

| Action | Expected | Result |
| --- | --- | --- |
| As `curator`, open the checkout of Quiet Tide (`/checkout/4/`) | "Unframed · €15,950 total · 5 working days" and "Framed (+€90) · €16,040 total · 12 working days" | Pass |
| Continue without choosing | An error on Framing; nothing is saved | Pass |
| Choose Framed, add the address and continue | The payment page shows "Frame €90" and "Pay €16,040" | Pass |
| Go back and choose Unframed | The total returns to €15,950 | Pass |
| Choose Framed again and pay with the test card 4242 4242 4242 4242 | Payment received; the purchase page shows the frame and "framed … within 12 working days" | Pass |

### Demo data (seed_demo)

Command run once on the development database with `DEMO_PASSWORD` set: `.venv/bin/python manage.py seed_demo`. Accounts used: the demo accounts in private windows, and `curator` in the admin.

| Action | Expected | Result |
| --- | --- | --- |
| Logged out, open `/` | The demo artworks with images; Bust is not shown | Pass |
| Logged out, open `/` and find Knot | Knot shows as a ghost with "Sold" and its price | Not built yet: Knot shows as a normal artwork; the ghost is #44 (built and tested below) |
| Logged out, open `/auctions/` | Seven live auctions with price and time left; Cairn ends tomorrow | Pass |
| Logged out, open `/artworks/4/` (Crossing) | Image, 59 × 42 cm, shipping €25 from Switzerland, current bid above €180 | Pass |
| Log in as `collector-a` at `/accounts/login/` | Login works; the "Pay now" notice for Heat shows on every page | Pass |
| As `collector-a`, open `/checkout/6/` (Heat) | The framing choice: unframed €870, framed €990 | Pass |
| As `rai`, open `/artworks/mine/` | Knot Sold, Bust Pending, the others Live | Pass |
| As `rai`, open `/checkout/5/sale/` (Knot) | The shipping address of Collector B | Pass |
| As `curator`, open `/admin/artworks/artwork/` | Bust is listed as pending review | Pass |
| Run `seed_demo` again | "The demo data already exists: nothing to do."; nothing is created | Pass |
| On https://ghost-art-house.onrender.com/for-artists/, logged out, after the deploy that adds the portraits (30 December) | Rai and Edna Lima show their own portraits in the circle, not a work | Pass (checked on the live page after Rai's push) |

### Refreshing the demo (refresh_demo)

Command run on the development database, after Cairn's auction had ended without bids: `.venv/bin/python manage.py refresh_demo`. No account needed.

| Action | Expected | Result |
| --- | --- | --- |
| Run `refresh_demo` | "Extended: Crossing, Hook, Green Eye, Blue Portrait, Violin in Blue, Calla Lilies", "Relisted: Cairn", "Left as they are: Knot, Bust, Heat" | Pass |
| Logged out, open `/auctions/` | Every demo auction has days left again; Cairn ends within a day | Pass: seven live, Cairn "17 hours left" |
| As `rai`, open `/artworks/mine/` | Knot Sold, Bust Pending, the others Live | Pass |
| Run `refresh_demo` again (Hook was live, with no bids) | "Waiting for payment: Hook"; the other six are extended | Pass |
| Log in as `collector-a` | The "Pay now" notice for Hook, due in about 45 hours | Pass on the live site: "Hook. Pay by Sun 20 Dec, 06:55 UTC." |
| As `collector-a`, pay for Hook with the test card 4242 4242 4242 4242 | Payment received; Hook becomes a ghost on the home page | Not run on purpose: Hook is kept for the assessor; the same payment flow passed with Heat (see "Payment on the live site"). Superseded (30 December): Hook now waits again after a demo payment, see the row below |

Moving the demo sale from Knot to Pillar (21 Dec 2026), on the development database, which still had Knot sold: `.venv/bin/python manage.py refresh_demo`, run twice. Logged out for the page check.

| Action | Expected | Result |
| --- | --- | --- |
| Run `refresh_demo` | "Sale moved: Knot to Pillar"; Knot and Pillar listed as relisted | Pass |
| Run `refresh_demo` again | "Sale moved: none"; Pillar left as it is, Knot extended | Pass |
| Logged out, open http://127.0.0.1:8001/ | Pillar hangs third as a ghost, "Sold · €208"; Knot hangs as itself | Pass |
| After the deploy, read Render's build log | "Sale moved: Knot to Pillar" | Pending |
| Logged out, open https://ghost-art-house.onrender.com/ | Pillar is the ghost; Knot is on sale | Pass: the ghosts are Pillar "Sold · €208" and Heat "Sold · €780"; Knot hangs as itself |
| As `collector-b`, open https://ghost-art-house.onrender.com/ and the account's purchases | The purchase page of Pillar | Pass on the live site (30 December): the account lists Pillar with "View purchase"; the page shows "Your purchase" and the certificate of authenticity |

### The demo renews itself (mentor's review)

The mentor could not try the payment: an assessor must find it ready at any time, even weeks after the last deploy. With `DEMO_AUTO_REFRESH` set to `True` on Render, a visit renews the demo at most once an hour, when Hook's payment has less than a day left.

| Action | Expected | Result |
| --- | --- | --- |
| On Render, add `DEMO_AUTO_REFRESH` = `True` and deploy | The site opens as before | Pass on the live site (30 December): `collector-a` sees "Pay now" for Hook, due Fri 1 Jan |
| On the development server, with Hook's payment due in under a day (31 December, 08:25 UTC), start the server with `DEMO_AUTO_REFRESH=True` and open http://127.0.0.1:8002/ | Hook waits for payment again, due 48 hours after the visit | Pass on the development server (30 December): due Fri 1 January, 20:02 UTC |
| As `collector-a` (site), pay for Hook with the test card on https://ghost-art-house.onrender.com/ | "Payment received"; the purchase page opens; within the hour Hook shows the "Pay now" notice again | Pending |
| Two days after the deploy, as `collector-a` (site), open https://ghost-art-house.onrender.com/ | The "Pay now" notice for Hook, due in about 48 hours, never lapsed | Pending |
| The same day, logged out, open https://ghost-art-house.onrender.com/auctions/ | The demo works are still live | Pending |
| As `rai` (site), edit Bust at https://ghost-art-house.onrender.com/artworks/mine/ without choosing a new image, and save | "Your changes were saved"; the image is kept (the mentor's bug) | Pass on the live site (30 December): "Your changes were saved. The artwork will be reviewed again." |

### Messages that float and leave (30 December)

| Action | Expected | Result |
| --- | --- | --- |
| As `collector-b` (site), open http://127.0.0.1:8001/checkout/10/ (already paid) | "This order is already paid." floats under the menu, over the page, on a translucent ground in the theme's tone; the page below does not move | Pass on the development server |
| Wait ten seconds | The message fades away | Pass on the development server |
| As `rai` (site), try to start an auction for Bust, which waits for curation | The error stays until closed with × | Pass (test `test_pending_artwork_is_refused_with_a_message`) |
| Hold the pointer over a message, or Tab to its ×, for more than ten seconds | It stays while the pointer or the focus is on it | Pass with the keyboard only, live site (Rai, 30 December) |
| The same with reduced motion turned on | It goes after ten seconds without the fade | Pending |

On the live site, after adding `refresh_demo` to Render's build command, the build log showed "Extended: Crossing, Green Eye, Blue Portrait, Violin in Blue, Calla Lilies", "Relisted: Cairn" and "Waiting for payment: Hook", and `/auctions/` showed new end dates. Pass.

### Payment on the live site

Tested on https://ghost-art-house.onrender.com after `seed_demo` ran on deploy. Account used: `collector-a` on the site, in a private window.

| Action | Expected | Result |
| --- | --- | --- |
| Log in as `collector-a` | The "Pay now" notice for Heat shows at the top | Pass |
| Select "Pay now", choose the framing, add an invented address and continue | The payment page with the total from the server | Pass |
| Pay with the test card 4242 4242 4242 4242 | "Payment received. Your order is confirmed as soon as Stripe notifies us." | Pass |
| Open the account page | Heat reads "Won · Paid · View purchase", so Stripe's webhook reached the live site and was verified; the "Pay now" notice is gone | Pass |

### The ghost of a sold artwork (#44)

Development database with the demo data. No account needed.

| Action | Expected | Result |
| --- | --- | --- |
| Open `/` | Knot shows as an empty upright outline with "Knot · Rai · Sold · €260" | Pass |
| Look at the other artworks | They keep their images; Heat, waiting for payment, is not a ghost | Pass |
| Select Knot's ghost | Knot's page opens with its image | Pass |
| Move through the page with the Tab key | The ghost's link takes a visible focus, like the others | Pass |
| Narrow the window to a phone width | The outline fills the column without distortion | Pass |
| Reload `/` after the ordering fix | The newest artworks come first again | Pass |

### Thousands separator in prices

Checked on the live site with the demo data. Account used: `collector-a` for the bid.

| Action | Expected | Result |
| --- | --- | --- |
| Open `/auctions/` | Green Eye and the other paintings read "€1,170" style prices | Pass |
| As `collector-a`, open Green Eye and place a bid | The bid field shows a plain number; the confirmation reads "€1,180" style | Pass |

### Colour contrast (#15)

Each colour pair was measured with the WCAG 2.2 contrast formula against the page background (#f7f7f7). AA asks for 4.5:1 for text.

| Text | Before | After | Result |
| --- | --- | --- | --- |
| Links (Bootstrap blue #0d6efd) | 4.2:1 | Ink #111111, underlined: 17.6:1 | Pass after fix |
| Form help text (Bootstrap grey #6c757d) | 4.4:1 | #555555: 7.0:1 | Pass after fix |
| Grey captions and artist names (#555555) | 7.0:1 | unchanged | Pass |
| Success and error messages | 7.2:1 and 7.1:1 | unchanged | Pass |
| Dark buttons (white on #212529) | 15.4:1 | unchanged | Pass |
| Danger button (white on #dc3545) | 4.5:1 | unchanged | Pass |

The ghost's grey outline (2.0:1) is decorative: the word "Sold" carries the meaning, so the 3:1 rule for meaningful graphics does not apply.

### Screen readers (#15)

The site was not tested by hand with a screen reader such as VoiceOver. Screen reader support comes from the code and is checked by tools:

- Semantic HTML: one `h1` per page (checked on seven live pages), `nav`, `main` and `footer` landmarks, native `<details>` for the layers of information.
- Every artwork image has alternative text, every field a label, and every icon-only button or link an `aria-label`; decorative images have empty alt text. Automated tests check these (see the unit tests above).
- Lighthouse scores Accessibility 100 on every page, and the HTML validator finds no errors.

The keyboard test, which shares the same structure, was done by hand on the live site (rows above, 30 December).

### Error pages

Checked on the live site, where `DEBUG` is off.

| Action | Expected | Result |
| --- | --- | --- |
| Open `/no-such-page/` | "This page does not exist." with the menu and a link home | Pass |
| Select "Back to the home page" | The home page opens | Pass |

### UX polish (heuristic review)

A heuristic review found nine issues, fixed one per commit. Checked by eye on the live site, on a phone and a wide desktop screen.

| Change | Expected | Result |
| --- | --- | --- |
| Price and time left on the home page | Each artwork at auction reads "€1,170 · 3 days left · ends Mon 21 Dec, 10:28" | Pass |
| Sold artwork page | Knot's page reads "Sold for €260" | Pass |
| Readable width | On a wide screen the menu stays near the site name; the page is centred | Pass |
| One heading scale | "My account", "Auctions" and an artwork title share one size | Pass |
| Same title separator | Browser tabs read "Page not found \| Ghost Art House" | Pass |
| Square corners | Buttons, fields and messages have square corners | Pass |
| Link to all auctions | "See all auctions" under the home page artworks | Pass |
| Footer | Every page ends with the footer and the test mode notice (the notice was removed later, see below) | Pass |
| Favicon | The browser tab shows the empty frame | Pass |

### Type, captions and a fuller wall

A design review with the type set in two voices (Geist and Geist Mono), two-line captions and ten more demo artworks. Checked on the development server in a 1440 px wide browser (headless Chrome screenshot); the live site and a phone are still to check.

| Change | Expected | Result |
| --- | --- | --- |
| Home page without the sentence | The page opens on the artworks; a screen reader still finds the heading "Ghost Art House" | Pass on the development server |
| Two-line captions | "*Heron* by Rai", then "€140 · 9 DAYS LEFT" in the mono voice | Pass on the development server |
| Data voice | Menu, buttons, footer and captions' data in Geist Mono, small and upper case | Pass on the development server |
| Footer | Only "Ghost Art House · 2026"; no student note | Pass on the development server |
| A fuller wall | Twenty demo artworks; the home page opens with Heron, Arch and Folded and scrolls to every artwork | Pass on the development server |
| Landscape works | Blue Piano, Calla Lilies and Heat take a wider place, no taller than their neighbours | Pass on the development server |
| The same on the live site, desktop and phone | As above; on a phone, one column | Superseded (30 December): on a phone the Drift is a zigzag, row 1375 and Review fixes |
| The ghost of a sold artwork | Knot shows as a blurred, veiled trace of itself, with "SOLD · €260" readable under it | Pass on the development server |
| As `collector-a`, open Hook's checkout and go to step 2 | "Test mode: pay with the card 4242 4242 4242 4242, any future date and any CVC." above the card fields | Pending |

### The story that opens the home page

The home page opens on one artwork's story in three full-screen steps, replacing the hero wall. Checked on the development server in a 1440 px wide browser (headless Chrome screenshots of the opening, and of the page without JavaScript).

| Action | Expected | Result |
| --- | --- | --- |
| Open http://127.0.0.1:8001/ as a visitor | Ring's grain fills the screen, with "01 · Made", the sentence and the menu in white, and a dark band with "Explore the works", "How it works", "Ring by Rai · €260 · 3 days left" and "Artists: sell your work" | Pass on the development server |
| Scroll slowly through the story | The close-up dissolves into the whole work on a plaster wall, then into the room; it stops when the scrolling stops | Pass on the development server, after the fix below |
| Sentences while the pictures dissolve | One sentence at a time: the old one fades out before the new one fades in | Pass on the development server (it failed first: two sentences overlapped mid-fade) |
| The same with reduced motion turned on in the system | The three steps stand one under the other; nothing fades | Pending |
| The page without JavaScript | The three steps stand one under the other | Pass on the development server |
| The first screen at a glance | A smaller sentence, a plain line saying what the site is, and the logo, sentence and links on one left edge | Pass on the development server (it failed first: the sentence was too large to read at once and started left of the logo) |
| Click "Explore the works" and "How it works" | The page moves to the artworks, and to the three facts | Pending |
| As `collector-a` (site), open the home page | The payment notice shows at the top and the menu is not laid over it | Pass on the development server (30 December) |
| As `rai` (site), open Arch's page | "Photo in a room" shows Arch on a wall, under the main image | Pass on the development server (30 December): the room photo under the main image, described "Shown in a room" |
| The same on the live site and a phone | As above, full screen on the phone | Pending |

### The collection on a dark wall

After the story, the home page hangs the collection on a dark wall with a moving light. Checked on the development server in a 1440 px wide browser (headless Chrome screenshot of the page with the story's steps made short).

| Action | Expected | Result |
| --- | --- | --- |
| Open http://127.0.0.1:8001/ as a visitor and scroll past the story | A dark graphite wall; a large "Live auctions" over "15 works open for bids", a "How it works +" button on the right, a fine rule; the works in thin pale frames, never three in a row, none of them sold | Pass on the development server (29 Dec) |
| Click "How it works +" | Three steps open side by side, numbered 01 to 03 and parted by fine rules; the plus turns into a cross | Pass on the development server (29 Dec) |
| The same at 520 px wide | The button sits under the rule; the steps stack | Pass on the development server (29 Dec) |
| Scroll to the end of the wall | "Recently sold": Pillar (Sold · €208) and Adam (Sold · €100), in full colour (faded to grey before 29 Dec, evening), then "See all auctions" | Pass on the development server (29 Dec) |
| Scroll slowly to the end | A broad shaft of light crosses the wall from left to right, eases behind the scroll and stops when the scrolling stops; no bands in the light | Pending |
| The same with reduced motion turned on in the system | The light stays still | Pending |
| Click "How it works" in the story's bar | The page moves to the collection and the facts open | Pending |
| Click an artist's name under a work | The artist's portfolio opens | Pass on the development server (30 December): the name links to the artist's page; on a phone the caption leaves the name out (decided 30 December) |
| Tab through the wall with the keyboard | Each work is one stop on its title, then one on the artist's name; the focus is visible on the dark wall | Pass with the keyboard only, live site (Rai, 30 December) |
| Logo, story words and "Live auctions" | All start on one left edge | Pass on the development server |
| The story's three steps (screenshot with the steps made short) | The artist at the table, then the hand with the brush, then the large portrait in a bright room (since 29 Dec, a large work in a calm, sunlit living room), each with its sentence; the bar reads "Ending first: Cairn by Rai · €180 · 10 hours left" | Pass on the development server |
| The same on the live site and a phone | One column on the phone, the wall still dark | Superseded (30 December): on a phone the Drift is a zigzag, row 1375 and Review fixes |

### The menu that stays and Recently sold in one row

Checked on the development server in headless Chrome screenshots at 1440 px, in Black and White.

| Action | Expected | Result |
| --- | --- | --- |
| Open http://127.0.0.1:8001/ and look at the menu over the story | White, a little bolder, on a steady dark band, readable over the photo, with no pale halo under it while the photos change | Pass on the development server (29 Dec) |
| Scroll down to the wall, in Black and in White | The menu stays at the top on the dark glass, white text readable over the pale wall | Pass on the development server (29 Dec) |
| Open an artwork page, for example http://127.0.0.1:8001/artworks/6/, and scroll, in Black and in White | A solid band in the theme's colour with a fine line under it; the page scrolls under a clear edge | Pass on the development server (29 Dec) |
| Open http://127.0.0.1:8001/auctions/ and scroll | The same solid band in the theme's colour | Pending |
| Click "How it works" in the story's bar | The facts open below the fixed menu, not hidden under it | Pending |
| Scroll to Recently sold | The sold works in one row, all the same size, captions under each | Pass on the development server (29 Dec) |
| The same on a phone | Two per row; the menu opens on its dark ground | Superseded (30 December): on a phone the Drift is a zigzag; see Review fixes |

### The artwork page: buy block, artist card and related works

Checked on the development server as `collector-b` (site), on Cairn's page, in a headless Chrome screenshot at 1440 px.

| Action | Expected | Result |
| --- | --- | --- |
| As `collector-b` (site), open Cairn's page from http://127.0.0.1:8001/auctions/ | One block: "Starting price €180", "Ends 14 hours left · ends 05:25", "No bids yet", the bid field with €, "You confirm it before it counts" and a large Place a bid button | Pass on the development server (29 Dec) |
| Look under the block | Size, Signature, Shipping and Fees as four labelled pairs | Pass on the development server (29 Dec) |
| Click "Rai (i)" | A card opens: the artist's words, "11 works · 1 sold", "Every work is approved by our team of curators", "See all works by Rai" | Pass on the development server (30 December): "14 works · 1 sold" (the count has grown), the curators line and "See all works by Rai" |
| Scroll under the work | More by Rai (Ring, Eclipse, Folded, Arch) and Similar works (Tide, Blue Portrait, Yellow Burst), each with price and time left | Pass on the development server (29 Dec) |
| Tab through the page with the keyboard | The card opens with Enter; each related work is one stop, on its title | Pass with the keyboard only, live site (Rai, 30 December) |
| The same on a phone | The block takes the full width; the rows show two per line | Pending |

### The door: Log in and Create an account

Checked on the development server in headless Chrome screenshots at 1440 px (Black and White) and 520 px.

| Action | Expected | Result |
| --- | --- | --- |
| Open http://127.0.0.1:8001/accounts/login/ as a visitor | One large card over the dark wall: the studio photo with "Every work here was made by hand.", and beside it "Log in", "New here? Create an account", the fields and a dark Log in button across the form | Pass on the development server (29 Dec) |
| Open http://127.0.0.1:8001/accounts/register/ | The same card with the photo of the hand and "Start a collection, or sell your own work." | Pass on the development server (29 Dec) |
| The same in White | The card on the pale page with a lighter shadow; fields and button unchanged | Pass on the development server (29 Dec) |
| The same at 520 px wide | The photo becomes a band above the form | Pass on the development server (29 Dec) |
| Log in with a wrong password | The error shows in the card, in red on the paper | Superseded (30 December): the error is a quiet note with a fine line, checked in both themes in Review fixes |
| Tab through the card with the keyboard | Each field, the link and the button show a visible focus on the paper | Pass with the keyboard only, live site (Rai, 30 December) |

### Sun through leaves and the time of day

Checked on the development server in headless Chrome screenshots at 1440 px in White, with the time of day set by hand on the page (morning, afternoon, evening).

| Action | Expected | Result |
| --- | --- | --- |
| Open http://127.0.0.1:8001/ in White and scroll past the story | Soft shadows of leaves and patches of sun on the pale wall, behind the works | Pass on the development server (29 Dec) |
| The same in the morning, afternoon and evening | Cool, neutral and amber light; the leaves stronger in the evening | Pass on the development server (29 Dec) |
| Scroll slowly | The leaves drift a little with the scroll and stop when the scrolling stops | Pending |
| The same with reduced motion turned on | The leaves stay still; the colour still follows the time of day | Pending |
| Open the home page in Black and scroll past the story | Faint moonlight through leaves on the dark wall, neutral grey, behind the works | Pass on the development server (29 Dec) |
| Small grey text over the brightest moonlit patch in Black | Readable, more than 4.5:1 (moonlight at 0.11 and the Black wall's grey lightened to #a8a8a4: 4.8:1) | Pass (computed) |
| The same after the moonlight was raised on 29 December | More than 4.5:1 (moonlight at 0.16 and the grey lightened to #b0b0ac: 4.9:1, measured on the brightest patch by day, morning and evening) | Pass (headless Chrome, 1440 px) |
| Small grey text over the deepest leaf shade in the evening | Readable, more than 4.5:1 (the White wall's grey darkened to #444442) | Pass (computed) |

### Black and White themes

Checked on the development server in a 1440 px wide browser (headless Chrome screenshots in Black of the artwork page and the log-in page).

| Action | Expected | Result |
| --- | --- | --- |
| Open http://127.0.0.1:8001/accounts/login/ as a visitor | Black: dark ground, light text, a light "Log in" button, dark fields; "Black / White" in the footer with Black underlined (on 30 December the choice moved to the menu, as Dark (Black) and Light (White): see Review fixes) | Pass on the development server |
| Open Ring's page, http://127.0.0.1:8001/artworks/25/ | Black: the details, lines and "Log in to bid" button readable on the dark ground | Pass on the development server |
| Choose Light (White) from the half-filled circle in the menu | The same page returns in White, with Light underlined | Pass on the development server |
| Close the browser, open the site again | It opens in the theme last chosen | Pass (30 December): the theme cookie is kept for a year (Max-Age 31536000), so it outlives the browser |
| As a visitor, open the home page in White and scroll past the story | A pale wall, dark grey frames, the sold works under the wall, a warm light | Pending |
| As `collector-a` (site), pay with the test card in Black | Stripe's card fields are dark and readable; the payment goes through | Pending |
| Tab to the switch with the keyboard | The focus is visible on each word; the screen reader says which is pressed | Superseded (30 December): the switch moved to the menu; see row 1379 |
| Both themes on a phone and on the live site | As above | Pending |

### Search and filters (#12)

Checked on the development server, logged out, after `seed_demo` added the tags to the 22 demo artworks ("added tags to 22 artworks"; run again: "nothing to do").

| Action | Expected | Result |
| --- | --- | --- |
| Open http://127.0.0.1:8001/ | No search in the header | Pass |
| Open http://127.0.0.1:8001/auctions/?q=blue | "4 auctions match your search": Tide, Blue Portrait, Violin in Blue, Blue Piano; Clear shown | Pass (headless Chrome, 1440 px) |
| Open http://127.0.0.1:8001/auctions/?mood=calm at 500 px wide | The fields wrap into rows with nothing cut off; "5 auctions match your search" | Pass (headless Chrome) |
| Choose Style "Line drawing" and select Show | Only Heron | Pass on the development server (30 December) |
| Search "volcano" | "No live auctions match your search." and a link to every auction | Pass on the development server (30 December) |
| Use the form with the keyboard only | Each field has a label; focus is visible; Enter submits | Pass with the keyboard only, live site (Rai, 30 December) |
| As `rai` (site), edit an artwork without a mood | The form asks for the mood | Pending |
| As `curator` (admin), filter artworks by colour | The list narrows; the tags can be corrected | Pending |
| Logged out, open https://ghost-art-house.onrender.com/auctions/?style=line | Only Heron: "1 auction matches your search" | Pass |
| Logged out, open https://ghost-art-house.onrender.com/auctions/?mood=calm | The calm works on sale: Violin in Blue, Calla Lilies, Heron, Tide, Ring (Hook is calm but waits for payment) | Pass |
| Logged out, open https://ghost-art-house.onrender.com/ | No search in the header | Pass |
| Read Render's build log for the deploy | "added tags to 22 artworks" | Pending |

### Review on 29 December: menu, frames, pale works, spec sheet, artist page

After Rai's review in the browser. Checked on the development server, logged out.

| Action | Expected | Result |
| --- | --- | --- |
| Scroll the home page's story | Each step changes after about half a screen of scroll, twice as fast as before | Superseded by #49 (a fifth of a screen) and, on a phone, by one picture per swipe (30 December) |
| Open http://127.0.0.1:8001/ | Three fine segments over the story's bar, the first full | Pass (headless Chrome, 1440 px) |
| Scroll through the story | The second and third segments fill in turn | Pending |
| With reduced motion, or without JavaScript, open http://127.0.0.1:8001/ | No segments: the steps stand one under the other under one fine line | Pending |
| Scroll any page, in Black and White | A shorter menu band ending on one sharp fine line, the home page included | Pass (headless Chrome, 1440 px) |
| Open http://127.0.0.1:8001/ and http://127.0.0.1:8001/auctions/ | Frames 30% darker; charcoal works on white paper softened, works in colour unchanged | Pass (headless Chrome, 1440 px) |
| Open http://127.0.0.1:8001/auctions/ at 2560 px wide | Four works a row, never more | Pass (headless Chrome) |
| Open http://127.0.0.1:8001/auctions/ at 1920 and 1280 px wide | Four smaller works a row, gathered in the centre with wide margins; the title and Filter keep the page's edges | Pass (headless Chrome) |
| Open http://127.0.0.1:8001/artworks/7/ and open both layers | Medium, year, dispatch and framing as labelled pairs, in smaller text than before | Pass (headless Chrome, 1440 px) |
| Open http://127.0.0.1:8001/accounts/artist/4/ | Name over "11 works on show", the bio, then the works in the shared Grid with prices, "Sold" or "Not at auction" | Pass (headless Chrome, 1440 px) |
| As `rai` (site), add a portrait at http://127.0.0.1:8001/accounts/artist/edit/, then open the artist page | The portrait in a framed circle beside the name | Superseded by #51: the circle has no frame; Rai and Edna's portraits shown on the live site (30 December) |
| W3C Nu on the artist, artwork and auctions pages | No errors | Pass |
| Open http://127.0.0.1:8001/artworks/7/ in White and Black | The soft room behind the page; the work in the thin frame; the bid block clear, set apart by its outline | Pass (headless Chrome, 1600 px) |
| Open the home, artwork and login pages | The logo 32 px from the window's left edge on all three | Pass (measured in headless Chrome) |
| Scroll 1500 px on the artwork, auctions and login pages | The menu stays at the top | Pass (measured in headless Chrome) |

### Footer and privacy page

| Action | Expected | Result |
| --- | --- | --- |
| Open http://127.0.0.1:8001/auctions/ logged out, in Black and White | The footer: the house, Sell your work, Explore / Account / House, Instagram and YouTube, the theme switch | Pass (headless Chrome, 1440 px) |
| Select Instagram or YouTube in the footer | The site opens in a new tab | Pass on the development server (30 December): both links carry target="_blank" and rel="noopener noreferrer" |
| From http://127.0.0.1:8001/auctions/, select How it works in the footer | The home page opens with How it works already open | Pending |
| Open http://127.0.0.1:8001/privacy/ | What is kept, payments, the cookies (four since the view cookie, #60) and how an account is closed | Pass (headless Chrome, 1440 px) |
| W3C Nu on the auctions and privacy pages | No errors | Pass |
| The full suite after the footer | 519 tests OK | Pass |

### The auctions page in the soft room

Rebuilt on 29 December from the shared components, after Rai's review of the old page. Checked on the development server, logged out, with the demo data.

| Action | Expected | Result |
| --- | --- | --- |
| Open http://127.0.0.1:8001/auctions/ in Black | "Auctions" over "15 live auctions" and a fine rule; a round Filter button on the title's line; every work in the same thin 4:5 frame; the room's light softer than on the home page | Pass (headless Chrome, 1440 px) |
| Same page in White | A pale wall with soft leaves; frames in dark grey | Pass (headless Chrome, 1440 px) |
| Open http://127.0.0.1:8001/auctions/?shape=vertical | The filter panel loads open with Shape "Vertical" chosen and Clear shown; "13 match your search" | Pass (headless Chrome, 1440 px) |
| Open http://127.0.0.1:8001/auctions/?shape=horizontal | Only the horizontal works: Calla Lilies, Blue Piano; "2 match your search" | Pass |
| Open http://127.0.0.1:8001/auctions/ at 390 px wide | One column; the Filter button under the title; nothing cut off | Pass (headless Chrome, 390 px frame) |
| Open and close Filter with the keyboard only | Enter or Space opens the panel; focus is visible on each field | Pass with the keyboard only, live site (Rai, 30 December) |
| A long title in the Grid | The caption wraps inside the work's width, never past it | Pending |
| Logged out, open https://ghost-art-house.onrender.com/auctions/ after the deploy | The same page as on the development server | Pass on the live site (30 December): the Drift, 21 live auctions |
| W3C Nu on the page, filtered and with no match | No errors | Pass |

### For artists page

Checked on the development server, logged out, with headless Chrome screenshots at 1440 px and 500 px wide.

| Action | Expected | Result |
| --- | --- | --- |
| Open http://127.0.0.1:8001/ and select Sell | The For artists page opens, with Sell underlined | Pass |
| Read the page at 1440 px | The studio photo with the heading, the charcoal stroke and two links; four facts in a row; four steps; the sold works as ghosts; the artists in frames; a last Start selling | Pass |
| Read the page at 500 px | Facts and steps one under another; nothing cut off | Pass |
| Check the page in the W3C Nu checker | No errors | Pass (vnu 20.6.30, run locally) |
| As `rai` (site), select Sell | The submit form opens directly | Pass on the development server (30 December) |
| As `collector-a` (site), select Sell, then Start selling | The For artists page, then the artist profile form | Pass on the development server (30 December): Start selling leads on to the artist profile form |
| Switch to White on this page | The photo's words stay light; frames dark grey; the stroke dark | Pending |
| Use the page with the keyboard | Links in order with visible focus; the FAQ opens with Enter; decorations are skipped | Pass with the keyboard only, live site (Rai, 30 December) |
| On the live site, after the deploy | Pillar and Heat under Already sold here; Rai and Edna Lima under The artists | Pass on the live site (30 December) |
| As `rai` (site), open the sale page of Pillar on the development server | "Final price €208 · Commission, 5% −€10.40 · Shipping €25 · You receive €222.60"; no errors in the W3C Nu checker | Pass |
| Open http://127.0.0.1:8001/for-artists/ at 1440 px | The covered work in an empty room, the words light and readable over it | Pass |
| Open http://127.0.0.1:8001/for-artists/ in Black and White (29 Dec, rebuilt from the shared components) | The room's light and leaves behind the page; How a sale works as four numbered steps under a fine rule; Questions on the title's line; sold works in thin frames; artist tiles with a circle | Pass on the development server |
| Select Questions | Four short answers open on a soft panel, apart from the steps; the plus turns into a cross | Pass on the development server |
| Check the page and the home page in the W3C Nu checker | No errors | Pass (vnu, run locally) |
| As `artist-a` (site), the artist shown as ghost-bw, with a portrait on the profile | Their tile's circle shows the portrait | Pass on the development server (30 December) |

### Submitting a work in a paper folder

Checked on the development server as `rai`, through a saved copy of the page in headless Chrome at 1440 px, and in the W3C Nu checker (vnu 20.6.30, run locally).

| Action | Expected | Result |
| --- | --- | --- |
| Open the submit page | The light paper folder with "Drag your work here, or choose a file"; The work and Shipping as groups; framing and a room photo folded | Pass |
| Check the page in the W3C Nu checker | No errors | Pass |
| As `rai` (site), drag an image onto the folder at http://127.0.0.1:8001/artworks/submit/ | The folder darkens while the file is held over it; then the preview and the file name appear | Pending |
| Choose the file with the keyboard: Tab to the folder, then Enter | The focus outline shows around the folder; the file picker opens | Pass with the keyboard only, live site (Rai, 30 December) |
| Submit with a negative framing price | The framing group opens with the error | Pending |
| On a phone | The folder fills the width; the size and tag fields stack | Pending |

### Approval notice

| Action | Expected | Result |
| --- | --- | --- |
| As `curator` (admin), approve a new work by `rai`; then as `rai` (site) open http://127.0.0.1:8001/ | "Title was approved. Start its auction" at the top; the link opens the start auction form | Pending |
| As `rai` (site), start that auction, then open any page | The notice is gone | Pending |

### Cards on every action page (29 December)

Checked on the development server in a 1440 px wide browser (headless Chrome screenshots), in both themes.

| Action | Expected | Result |
| --- | --- | --- |
| Scroll the story at http://127.0.0.1:8001/ | Each photo melts into the next; at the end one soft band of light crosses the last photo once, and the words keep their contrast | Pending |
| The same with reduced motion turned on in the system | The three steps stand one under the other; no light crosses | Pass (Rai, in the browser, 30 December) |
| As `collector-b` (site), open the purchase of Pillar at http://127.0.0.1:8001/checkout/10/purchase/ | The work whole in its frame beside the order and delivery; the certificate on a second sheet | Pass on the development server |
| As `rai` (site), open the same sale at http://127.0.0.1:8001/checkout/10/sale/ | The same card, with the shipping address, the earnings and the dispatch time | Pass on the development server |
| As `rai` (site), open http://127.0.0.1:8001/accounts/artist/edit/ | The door's card with the studio photo; the current portrait in a circle, no raw file path | Pending |
| As `rai` (site), open http://127.0.0.1:8001/artworks/mine/ | Title, count and Submit an artwork on one line; the works in the Grid with their status and actions | Pending |
| As `collector-a` (site), confirm a bid, then pay a won work | Confirm bid, delivery and payment all on the card with the work; Stripe's fields in their light look | Pending |
| Open a missing address with DEBUG off | The 404 card with the room photo and a link home | Pass on the live site (30 December), where DEBUG is off: "This page does not exist." and Back to the home page |
| Scroll the story quickly at http://127.0.0.1:8001/ ([#49](https://github.com/raigonlab/ghost-art-house/issues/49)) | About a fifth of a screen of scrolling moves on to the next photo | Pending |
| The third step on a large screen ([#48](https://github.com/raigonlab/ghost-art-house/issues/48)) | The room photo is sharp, re-exported from its PNG source | Pass on the development server (crop compared side by side) |
| Open http://127.0.0.1:8001/for-artists/ ([#51](https://github.com/raigonlab/ghost-art-house/issues/51)) | The artist tiles stand on their paper tone, without an outline; the photo starts right under the menu | Pass on the development server |
| In White, open any artwork page and tab to "Framing and dispatch" | Labels and notes in a softer grey, values firm, a fine focus line; no line under the menu | Pass with the keyboard only, live site (Rai, 30 December) |

### One fixed card for the doors (30 December, #53)

Checked on the development server with headless Chrome, measuring the card.

| Action | Expected | Result |
| --- | --- | --- |
| As a visitor (site), open http://127.0.0.1:8001/accounts/login/, then Create an account | The card and its photo keep one size (752 px tall at 1024 and 1440 px wide, 832 px at 820 px); only the words and the form change | Pass on the development server |
| The same on a phone (390 px) | Photo band above the form, the same height on both pages; the form keeps its own length | Superseded (30 December): on a phone Log in and Create an account are the form alone |
| Submit Create an account empty at http://127.0.0.1:8001/accounts/register/ | The error messages show and the card grows to hold them, nothing cut | Pass (Rai, in the browser, 30 December) |

### Review fixes (30 December)

Small changes from Rai's review, checked on the development server with headless Chrome screenshots, in both themes.

| Action | Expected | Result |
| --- | --- | --- |
| As a visitor (site), open The Bow at http://127.0.0.1:8001/artworks/16/ and open "by Edna Lima (i)" | The artist's card is clear, set apart by a fine outline only, like the buy block below it (#54) | Pass on the development server |
| As a visitor (site), open http://127.0.0.1:8001/auctions/ and press Filter | The search and the four lists are clear, with an outline that still shows each field; an open list keeps a solid ground (#55) | Pass on the development server; the open list: Pass (Rai, in the browser, 30 December) |
| As a visitor (site), scroll to the end of http://127.0.0.1:8001/ | See all auctions is a pill with an arrow on the left edge, under Recently sold, and leads to /auctions/ (#56) | Pass on the development server |
| As a visitor (site), open any page and press Contact in the footer, then open http://127.0.0.1:8001/privacy/ | The mail app opens a new email to create@raigonlab.com; the privacy page names the same address (#57) | Pass (Rai, in the browser, 30 December) |
| As a visitor (site), press the magnifier in the menu on any page | The auctions page opens with Filter open and the cursor in Search; on a phone the open menu shows the magnifier with the word Search (#58) | Pass on the development server |
| As a visitor (site), open http://127.0.0.1:8001/auctions/ | The works hang on the Drift, ending soonest first; Drift is filled in the view pill beside Filter (#59, #60) | Pass on the development server |
| Press Grid, then reload the page | The fill slides to Grid, the works line up in the Grid, and the Grid stays after the reload (#60) | Pass (Rai, in the browser, 30 December) |
| Search "tide", then press Drift | The search is kept in the new view (#60) | Pass on the development server |
| The same with reduced motion turned on in the system | Nothing slides; the view changes at once (#60) | Pass (Rai, in the browser, 30 December) |
| On a phone (390 px) | Filter and the view pill side by side under the rule, with room before the first work (#60) | Pass on the development server |
| As a visitor (site), look at the last line of any page's footer | "No buyer's fee · Shipped worldwide"; Stripe is named only on the payment page (#61) | Pass on the development server |
| The same footer, Contact | "Contact ↗"; a screen reader hears "Contact (opens your email app)" (#62) | Pass on the development server |
| As a visitor (site), open http://127.0.0.1:8001/auctions/?style=abstract and press Filter | No box around the fields, which start on the left edge; Abstract in full ink, the lists left on "Any …" in the muted voice (#63) | Pass on the development server |
| As a visitor (site), scroll to the story's third step at http://127.0.0.1:8001/ on a phone and on a wide screen | The room with Shield is sharp; the phone loads the 1280 px photo, the wide screen the 2560 px one (#64) | Pass (Rai, in the browser, 30 December) |
| As a visitor (site), open http://127.0.0.1:8001/accounts/register/ | The menu shows Auctions, Sell and one Log in, underlined as the current page; Create an account is reached from the card (#65) | Pass on the development server |
| As a visitor (site), open http://127.0.0.1:8001/auctions/ at 768 and 1024 px wide | The Drift's works keep their desktop size (about 168 px), in the same alternating pattern (#66) | Pass on the development server; Rai checked and approved on 30 December |
| As `collector-b` (site), open http://127.0.0.1:8001/checkout/10/purchase/ at 768 px wide | The work above the paper, each order line on one line; side by side again from 1024 px (#67) | Pass on the development server; Rai checked and approved on 30 December |
| As a visitor (site), open the main pages at 390 px wide: auctions, an artwork, log in, register, for artists, privacy, a purchase, my artworks | Nothing cut or overlapping; one column; menu folded; Filter and the view pill side by side | Pass on the development server (headless Chrome at 390 px, 30 December) |
| As a visitor (site), Black theme, open http://127.0.0.1:8001/accounts/login/ and log in with a wrong password | The error note reads in dark ink on the light paper, in a fine-lined box with no fill, as in White | Pass on the development server |
| As a visitor (site), open http://127.0.0.1:8001/ at 375 × 812 and 375 × 667 | The story's words stand above the bar at every step; nothing overlaps | Pass on the development server |
| The same, at 375 px wide | Only Live auctions (light button) and Sell your work in the bar; Ending first and Artists show from 768 px up | Pass on the development server; on Rai's iPhone, live site (30 December) |
| The same, press the menu button | Two fine lines with no box turn into a cross; Search, Auctions, Sell, Log in and Theme stand wide apart, on the logo's left edge | Pass on the development server; on Rai's iPhone, live site (30 December) |
| As a visitor (site), scroll to Live auctions at 375 px wide | A zigzag: one work at a time, left then right, wide apart; each caption two lines inside its work's width, the title then "€1,170 · 2 days left" | Pass on the development server; on Rai's iPhone, live site (30 December) |
| As a visitor (site), open http://127.0.0.1:8001/accounts/login/ and /accounts/register/ at 375 px, in Black and in Light, with and without a wrong password | No card and no photo; the form on the page's left edge fills the first screen with its button; fields with a clear edge; the error note readable in both themes | Pass on the development server; on Rai's iPhone, live site (30 December) |
| As a visitor (site), open http://127.0.0.1:8001/for-artists/ on a wide screen and at 375 px, press FAQ, then What does it cost? | The four steps first; FAQ under them opens four questions, one line each, parted by fine rules, no box and no numbers; the question opens its answer and its plus turns into a cross (#70) | Pass on the development server; on the live site the four questions are served (30 December) |
| As a visitor (site), on an iPhone, look at Contact in the footer | A thin drawn arrow in the text's colour, never a coloured emoji | Pass on Rai's iPhone, live site (30 December) |
| As a visitor (site), on a phone, swipe through the story at https://ghost-art-house.onrender.com/ | One swipe moves one picture, forward or back; after the third, the page stops at Live auctions and then scrolls freely | Pass on Rai's iPhone, live site (30 December) |
| The same with reduced motion turned on | No stops: the three steps stand one under the other | Pending |
| As a visitor (site), on a wide screen press the half-filled circle in the menu, then Light | A small panel shows Theme · Dark · Light, the current one underlined; Light reloads the same page in the light theme and the menu then marks Light | Pass on the development server; on Rai's iPhone, live site (30 December) |
| The same on a phone, in the open menu | Theme opens Dark · Light under it; the footer has no theme switch | Pass on the development server |
| With the keyboard only, Tab to the circle and press Enter, then Tab to Dark | The panel opens and closes with Enter; focus is visible on each choice | Pass with the keyboard only, live site (Rai, 30 December) |
| As a visitor (site), open http://127.0.0.1:8001/privacy/ | Four cookies: sessionid, csrftoken, theme (Dark or Light) and view (Drift or Grid) | Pass on the development server |

## User Story Testing

Each user story is verified against its acceptance criteria as it is completed, and recorded here.

| User story | Acceptance criteria | How it was verified | Result |
| --- | --- | --- | --- |
| Main navigation menu (#42) | Labelled navigation on every page; site name links home; links to Sell and Account; "Log in" and "Register" for visitors, "Account" and "Log out" for users; current page marked; keyboard access with visible focus; collapsible on mobile. The Auctions link arrives with the auctions list (#8) | Automated tests above and manual tests in the browser | Pass |
| V4: Create an account (#10) | A visitor can register with valid details; invalid details show a clear error next to the field; the page is not available to logged-in users | Automated tests above and manual tests in the browser | Pass |
| A1: Activate and edit an artist profile (#16) | Any logged-in user can activate an artist profile; an artist can edit only their own profile | Automated tests above, including one proving another artist's profile never changes, and manual tests in the browser | Pass |
| A2: Submit an artwork (#17) | Only users with an artist profile can submit; a valid submission is saved as Pending; missing or invalid details show a clear error | Automated tests above and manual tests in the browser | Pass |
| A4: See artwork review status (#19) | The artist sees the status of each of their artworks; a rejected artwork shows the reason | Automated tests above, including one proving other artists' artworks are never listed, and manual tests in the browser | Pass |
| A3: Edit or delete an artwork without bids (#18) | Only own artworks; deleting asks for confirmation; an edited approved artwork goes back to Pending. The bid rule is prepared in the model and completed in milestone 3 | Automated tests above and manual tests in the browser | Pass (bid rule pending milestone 3) |
| D1: Approve or reject artworks (#36) | Artworks can be approved or rejected in the admin panel; rejecting requires a reason | Automated tests above and manual tests in the admin panel | Pass |
| D4: Deactivate an abusive account (#39) | A deactivated user cannot log in; the user's history is kept | Automated tests above and manual tests in the admin panel and the site | Pass |
| A10: Offer optional framing (#40) | Every artwork has a dispatch time; framing needs both a price and extra days; the artwork page shows framing when available | Automated tests above and manual tests in the browser | Pass |
| V8: View an artwork enlarged (#14) | The image opens in a larger view; it closes with a mouse, touch or keyboard | Automated tests above and manual tests in the browser, including keyboard only | Pass |
| V5: View an artist's profile (#11) | The artwork page links to the artist's profile; the profile shows the artist's details and approved artworks only | Automated tests above and manual tests in the browser | Pass |
| V1: Understand the site from the home page (#7) | The home page explains the site in one short sentence; artworks are visible without logging in | Automated tests above and manual tests in the browser as a logged-out visitor | Pass |
| A5: Start an auction (#20) | Only the artist's own approved artworks; starting price above zero and an end in the future; never two live auctions of one artwork | Automated tests above, including the database constraint, and manual tests in the browser | Pass |
| V2: Browse current auctions (#8) | Live auctions visible without logging in; title, price and time left always visible; a clear message when there are none; an Auctions link in the menu | Automated tests above and manual tests in the browser | Pass |
| V3: View artwork price, bids and time left (#9) | The page shows the image, details, current price, bids and time left; the time left matches the end time on the server; a visitor is asked to log in to bid | Automated tests above and manual tests in the browser | Pass |
| B2: Place and confirm a bid (#26), with B3 (#27) and #43 | Bids confirmed before they count; checked on the server against the starting price and current bid; refused after the end and on own artworks; one bid at a time under a database lock; clear success and error messages; an artwork with bids is locked | Automated tests above and manual tests in the browser and the admin panel | Pass |
| B5: See that I won and the payment deadline (#29), with A8 (#23) | A notice on every page while a payment is pending, with the deadline; 48 hours from the end of the auction; an artwork can be relisted after an auction without bids or an expired order, never once sold. The Pay now button arrives with #30 | Automated tests above and manual tests in the browser and the admin panel | Pass |
| B4: See my bids and sales on the account page (#28), with A6 (#21) | The account page lists the auctions the user bid on, each as Winning, Outbid, Won or Lost; the artist sees the final price and result of their own auctions; an auction past its end is shown as closed | Automated tests above, including two proving other users' bids and sales never show, and manual tests in the browser | Pass |
| B1: Log in and out (#25) | A user can log in and out; errors are clear; the login page is for visitors only; the menu shows the right action | Automated tests above and manual tests in the browser | Pass |
| V9: Use the site with a keyboard or screen reader (#15) | Every page works with the keyboard only, with visible focus; semantic HTML, labels and alternative text for screen readers | Manual keyboard tests on the live site; screen reader support through the code, the automated tests and Lighthouse (see Screen readers) | Pass |

The menu grows with the site: each later feature adds its own link and test, so the site never shows a broken link.

## Validators

HTML (W3C), CSS (Jigsaw), JavaScript (JSHint) and Python (CI Python Linter) are checked for every page and file during milestone 6, Testing, and recorded here.

### Python

Checked on 23 December 2026 with `pycodestyle` 2.15, the PEP8 checker behind the CI Python Linter, on every Python file except migrations, which Django writes: `.venv/bin/pycodestyle --exclude=.venv,migrations,env.py .`

| Result | Fix |
| --- | --- |
| Five warnings: too many blank lines in `home/tests.py` and `checkout/tests.py`, a missing one in `home/tests.py`, and a blank last line in `accounts/tests.py` and `accounts/views.py` | Blank lines corrected. A second run reports nothing: Pass |

Checked again on 30 December 2026, after the review fixes, with the same command: no warnings, Pass.

Checked again on 30 December 2026, after the mentor's fixes and the self-renewing demo: no issues in 69 Python files, Pass.

![pycodestyle: no PEP8 issues in 69 Python files](documentation/validation/python.png)

### JavaScript

Checked on 23 December 2026 with JSHint 2 on the four scripts: `checkout.js`, `how-it-works.js`, `processing.js` and `wall-light.js`.

| Result | Fix |
| --- | --- |
| With the default settings, JSHint read `const` and `let` as errors, because it assumes old JavaScript | Each script now starts with `/* jshint esversion: 11 */`, and `checkout.js` also declares Stripe's global with `/* global Stripe */`. No warnings with the default settings: Pass |
| Stricter settings (undeclared and unused variables, browser globals) | No warnings: Pass |

Checked again on 30 December 2026 on all six scripts, now with `drop-zone.js` and `view-switch.js`, with the stricter settings: no warnings, Pass.

![JSHint: no problems found in 6 files](documentation/validation/js.png)

### HTML and CSS

Checked on 29 December 2026 with the W3C Nu checker (vnu 20.6.30, the engine behind validator.w3.org), run locally on saved copies of the home, auctions, artwork, For artists, account, submit, sale and checkout pages.

| Result | Fix |
| --- | --- |
| The end time's `datetime` carried microseconds | Written as `Y-m-d\TH:i:sO`, without them: Pass |
| The search field had `type="search"` twice | Django's own search widget, with no extra type: Pass |
| File inputs carried `autocomplete`, which HTML does not allow there | The form helper skips file inputs: Pass |

Checked again on 30 December 2026 with the same checker, on saved copies of twenty pages: home (Black and White), auctions (Drift, Grid and with search open), artwork, artwork as the buyer, artist, For artists, privacy, log in, register, account, purchase, my artworks, submit, sale, edit artist page, delete, and a page that does not exist.

| Result | Fix |
| --- | --- |
| Nineteen pages: no errors | None needed: Pass |
| The page that does not exist reported errors | The saved copy was Django's own debug page, shown locally because `DEBUG` is on, not our `404.html`. Our 404 was checked on the live site, where `DEBUG` is off, on 30 December: Pass |
| `style.css` through the same checker's CSS mode reported errors only for modern properties it does not know (`overflow-x: clip`, `margin-inline`, `padding-block`, `inset`, `backdrop-filter`, `text-underline-offset`) and for colours built from CSS variables | Not errors in the stylesheet: browsers support them. The official Jigsaw validator, by the live site's URL, gives the result recorded for the assessment: Pending |

The W3C's online validators have been offline since 20 December 2026, after an intrusion into W3C's systems through the HTML validator's code ([W3C status](https://status.w3.org/incidents/rldclvrkyfxb)); the CSS validator was suspended too. So the final check runs the same Nu checker locally, on the live site's pages.

Checked on 30 December 2026 with vnu 20.6.30 on fifteen pages downloaded from https://ghost-art-house.onrender.com: home, auctions (Drift and Grid), an artwork, an artist, For artists, privacy, log in, create an account and the 404 page as a visitor; the account page and checkout as `collector-a`; My artworks, Submit an artwork and the artist profile form as `rai`.

| Result | Fix |
| --- | --- |
| Fifteen pages: no errors | None needed: Pass |
| Two warnings, "Possible misuse of aria-label", on the Drift's list on the home and auctions pages | Kept: a list may carry a name ("Live auctions"), which tells a screen reader what the list holds; the checker warns only because some readers ignore names on lists |

![Nu Html Checker: no errors in fifteen live pages](documentation/validation/html.png)

`style.css` was checked on 30 December 2026 with the W3C CSS Validator itself (Jigsaw, `css-validator.jar`, its February 2025 release, the newest that runs on this computer's Java 8), profile CSS level 3 + SVG.

| Result | Fix |
| --- | --- |
| Five errors: `outline` and `border-left` written with a variable for the colour, in four places; a grid column worked out with `calc()` around a variable; the unprefixed `line-clamp` | The colour moved to its own property (`outline-color`, `border-left-color`); the grid's gap is written out in the column's sum; `line-clamp` dropped, as browsers use `-webkit-line-clamp`. Nothing changes on screen |
| After the fixes: "Congratulations! No Error Found." | Pass |
| 46 warnings: 35 "CSS variables are currently not statically checked", 11 vendor extensions (`-webkit-backdrop-filter`, `-webkit-mask-image`, `::-webkit-details-marker`, `-webkit-box`, `-webkit-line-clamp`, `-webkit-box-orient`) | Kept: the variables carry the two themes, and the prefixed properties are the ones Safari needs |

![W3C CSS Validator: no error found in style.css](documentation/validation/css.png)

## Lighthouse

Performance, accessibility, best practices and SEO are measured on the deployed site for each main page, on mobile and desktop.

Run on 30 December 2026 with Lighthouse 12 from the command line (`npx lighthouse`, headless Chrome) on https://ghost-art-house.onrender.com, logged out. Mobile is Lighthouse's own phone with a slow network and processor; desktop uses its desktop preset. The free server sleeps when unused, so a first visit can be slow and scores move a few points between runs.

| Page | Mobile, first run | Mobile, after the phone fixes | Mobile, after the image fixes | Desktop | Accessibility | Best practices | SEO |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Home | 71 | 83 | 88 | 98 | 100 | 100 | 100 |
| Auctions | 82 | 74 | 89 | 98 | 100 | 100 | 100 |
| Artwork (Cairn, `/artworks/3/`) | 71 | 91 | 88 | 99 | 100 | 100 | 100 |
| For artists | 84 | 87 | 87 | 99 | 100 | 100 | 100 |
| Log in | 86 | 86 | 90 | 98 | 100 | 100 | 100 |

| Finding | Fix |
| --- | --- |
| Home, mobile: the story's heading counted as painted only after 7.8 s, hidden under the bar | The words now stand above the bar's measured height (fixed for the phone layout): 4.1 s |
| Home: the studio and hand photos were JPEGs three times heavier than needed | WebP versions in a `<picture>`, with the JPEG kept for browsers without WebP (349 KB to 105 KB, 199 KB to 55 KB) |
| Auctions, mobile: the page shifted as pictures arrived (CLS 0.19) after the Drift became two columns, and each phone loaded 800 px files for 160 px places | Each picture carries the work's size in cm as `width` and `height`, so its place is kept before it arrives, and a phone loads a 400 px file through `srcset` |
| Bootstrap's stylesheet and the Google fonts delay the first paint by under a second | Kept: hosting them ourselves would change the whole set-up for a small gain |

The third run, after the image fixes were deployed (30 December): every page between 87 and 90 on a phone, with a layout shift of 0.015 at most; the auctions page went from CLS 0.19 to 0. The rest of the wait is Bootstrap's stylesheet and the fonts, kept as decided above.

A fourth run on 30 December found the artwork page at 70 on a phone, with a layout shift of 0.43: its main image had no size. With the fix deployed it scores 87, with no layout shift (see Bugs).

The reports below are from that day's runs, the artwork page on a phone after its fix.

| Page | Phone | Desktop |
| --- | --- | --- |
| Home | ![Lighthouse for Home, phone](documentation/lighthouse/home-mobile.jpg) | ![Lighthouse for Home, desktop](documentation/lighthouse/home-desktop.jpg) |
| Auctions | ![Lighthouse for Auctions, phone](documentation/lighthouse/auctions-mobile.jpg) | ![Lighthouse for Auctions, desktop](documentation/lighthouse/auctions-desktop.jpg) |
| Artwork (Cairn) | ![Lighthouse for Artwork (Cairn), phone](documentation/lighthouse/artwork-mobile.jpg) | ![Lighthouse for Artwork (Cairn), desktop](documentation/lighthouse/artwork-desktop.jpg) |
| For artists | ![Lighthouse for For artists, phone](documentation/lighthouse/for-artists-mobile.jpg) | ![Lighthouse for For artists, desktop](documentation/lighthouse/for-artists-desktop.jpg) |
| Log in | ![Lighthouse for Log in, phone](documentation/lighthouse/login-mobile.jpg) | ![Lighthouse for Log in, desktop](documentation/lighthouse/login-desktop.jpg) |

## Responsiveness and Browsers

Each main page is checked at phone, tablet and desktop widths. The responsive image at the top of the README shows the home page at all three.

| Device or browser | How | Result |
| --- | --- | --- |
| Desktop width, Chrome | Lighthouse's desktop run on every main page, and the screenshots for the README | Pass |
| Phone width, Chrome | Lighthouse's mobile run on every main page, and screenshots at 500 px wide | Pass |
| iPhone, Safari | Rai's own phone, on the live site (rows in Manual Tests, 30 December) | Pass |
| Tablet width, Chrome | The device toolbar at 768 and 1024 px, on the home, auctions and artwork pages | Pending |
| Safari on a Mac | The main pages on the live site | Pass (Rai, 30 December) |
| Firefox on a Mac | The main pages on the live site | Pass (Rai, 30 December) |

## Bugs

Bugs found while testing are recorded here, with their cause and fix.

| Bug | Cause | Fix |
| --- | --- | --- |
| An approved artwork kept its old rejection reason in the database, although the page hid it | The admin form saves whatever is in the reason field, and only the bulk action cleared it | The model clears the reason on every save unless the status is Rejected, whatever page or action saves it; covered by two tests |
| Deleting an artwork that had been at auction showed a server error (500) | Auctions protect their artwork from deletion (`PROTECT`), even auctions that never received a bid | The model deletes auctions without bids together with the artwork, in one transaction; an artwork with bids is still never deleted; covered by four tests |
| Editing an artwork at auction left the auction live but hidden | The edit sent the artwork back to review without touching its auction | Editing now warns the artist, requires a confirmation checked on the server, and cancels the live auction in the same transaction; covered by five tests |
| The curation list did not show waiting artworks first | The admin changelist applies its own ordering on top of the query | The ordering moved to the admin's `get_ordering`, covered by a test |
| `seed_demo` stopped at the first artwork with "File extension is not allowed" | The image was uploaded first and checked afterwards, and Cloudinary stores the file under a name without its extension. The tests keep files in memory, where the name keeps its extension, so only the real service showed it | The artwork is now checked while the image still has its local name, and uploaded only when it passes |
| After the ghost was added, the home page showed the oldest artworks first | Django drops the model's default ordering from queries that aggregate, and `with_sold_price()` uses `Max` | The home view gives the order again with `order_by('-created_at')`; caught by the existing test for the eight newest artworks |
| `seed_demo` stopped with "File extension is not allowed" when adding a room photo to an existing artwork | Saving the room photo checked the whole artwork again, and the main image, already on Cloudinary, has no extension in its stored name | The check leaves out the stored image (`full_clean(exclude=['image'])`); the room photo itself is still checked before upload |
| Two sentences overlapped while the story's pictures dissolved | Each sentence sat inside its picture's panel, so it faded with the picture and showed through the next one | The script fades the sentences on their own: one fades out before the next fades in, while the pictures still cross-fade |
| In Black, "Explore the works" in the story was light text on a light button | The button took its text colour from the theme's ink, which turns light in Black | The button over the story keeps dark text in both themes; found on a screenshot of the development server |
| An artwork with a transparent background showed grey behind its drawing, and pages were slow | Every page loaded the artist's original file (one was a 4961 × 7016 px PNG, 2 MB), and the frame's colour showed through the transparent parts | The `picture` filter asks Cloudinary for a copy sized for its place, laid on white, in the lightest format the browser takes: the home page's images went from 4.2 MB to 1.2 MB; covered by three tests |
| In White, the open How it works, Questions and Filter panels lay on a milky white box that cut the wall's light and leaves (found by Rai on 29 December) | The shared panel had its own half-white background, added to set the answers apart | The panel is now clear, set apart by its fine outline only, so the wall and its light show through, in both themes |
| A work whose auction had ended unsold still hung on the home wall, with no price | The wall left out sold works but not works with nothing to bid on | The wall now shows only works in a live auction; covered by a test |
| The home page failed its test for the full light: "page-soft" appeared in its HTML | An HTML comment in `base.html` named the class, and comments reach the browser | The note became a template comment, which never leaves the server |
| A strip of wall showed under the menu on the home and For artists pages | The new space above messages sat on their box, which is on every page even with no message | The space moved onto the message itself |
| On the home page the menu's glass leaked a pale, blurred halo from the bright window under it, and the photo seemed to move behind it ([#50](https://github.com/raigonlab/ghost-art-house/issues/50)) | A backdrop blur samples the image beyond the band's edge, and the glass was only 60% opaque | Over the story the band is 94% opaque and not blurred |
| Four new card tests failed in the full run | The tests looked for `class="door receipt"`, but some cards carried a third class with no styles left | The unused classes were removed; the error page test names its own card |
| The cookie names on the privacy page showed in pink | Bootstrap colours every `<code>` element pink | Code keeps the page's own ink |
| In Black, the Log in error was unreadable: light text on the light paper | The note used the wall's ink, which is light in Black, while the form keeps its paper light | The form sets its own wall colours, so its text is dark on the paper in both themes; on a phone the paper went and the form takes the theme's colours |
| On a phone, the story's words ran under the bar of buttons | The bar's height was a fixed 5.5rem, but on a narrow screen its buttons wrap onto two lines | The script measures the bar's real height and keeps it up to date with a `ResizeObserver` |
| In Black, the menu button on a phone was invisible | Bootstrap's icon is dark and was inverted twice, once by the theme and once by our rule | The icon became two fine lines drawn in the text's colour, which turn into a cross when the menu is open |
| On a phone, long captions ran past their work | The phone rule that lets captions wrap came before the general `nowrap` rule, so it lost | The phone rule is more specific (`.drift .drift-line`), and the price and the time left are kept whole in their own spans |
| On an iPhone, the arrow beside Contact showed as a coloured emoji | iOS draws the character ↗ (U+2197) as an emoji | The arrow is a small drawn SVG in the text's colour |
| Lighthouse measured a layout shift of 0.19 on the auctions page on a phone | The Drift's images had no size, so the page moved as each one loaded | Each image carries its width and height in centimetres, so the browser keeps its shape before it loads, with `srcset` for smaller files |
| Editing an artwork without choosing a new image was refused: "File extension is not allowed" (found by my mentor) | Cloudinary stores each file under a name without its extension, and every save checked that stored name again. The tests keep files in memory, where the name keeps its extension, so only the real service showed it | The extension is checked on new uploads only, in one shared validator for artworks, room photos and portraits; two tests store a name without extension, as Cloudinary does |
| Lighthouse measured a layout shift of 0.43 on the artwork page on a phone | The main image had no size, so the price and the bid moved down when it arrived | The image carries the work's size in cm, and its width is set from that ratio before it loads |
