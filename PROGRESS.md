# Progress Log

## 2026-12-08

### Done
- Project board, 7 milestones, MoSCoW labels and 6 issues created on GitHub.
- Scope closed (issue 1).
- Initial README.
- User stories written and added to the board (issue 2).
- Data schema designed and documented (issue 3).
- 16 wireframes for mobile, tablet and desktop (issue 4), to be refined in Figma.
- Django project set up with five apps, separate development and production settings, and PostgreSQL on Neon (issue 5).
- First version live at https://ghost-art-house.onrender.com (issue 6). Milestone 1 complete, four days early.
- Market research and design concept added to the README.

### Decisions
1. The buyer receives the physical artwork and a purchase page with a certificate section. No download or PDF.
2. The winner has 48 hours to pay; after that the artist can auction the artwork again.
3. One account for everyone; whoever wants to sell activates an `ArtistProfile`.
4. The admin approves each artwork before auction (`status` and `rejection_reason`); if edited, it goes back to `Pending`.
5. No automatic payouts to the artist; the artwork is shown as `Sold`.
6. Django's built-in login. Password recovery by email is a `could-have`.
7. Stripe Payment Element on our page, with a webhook.
8. Optional Buy Now price, available only until the first bid.
9. Minimal design with two gallery layouts, Grid and Drift.
10. Home page opens in Drift (still composition); full auction list opens in Grid.
11. Sold artworks become an empty outline, the "ghost".
12. Editing an artwork in a live auction without bids cancels that auction.
13. RaigonOS is the minimum standard for commits and documentation.
14. Optional framing, chosen at checkout and not part of the bid (stories A10 and B12).
15. Site on Render and PostgreSQL on Neon, because Render's free database expires.
16. Separate Neon branches for development and production.

Target: Distinction.

### Open
- Confirm the AI policy with the mentor before starting the features, including whether comments in the code are needed (criteria, page 65).
- Confirm with the mentor that the similarity to RaigonOS is acceptable.

### Next step
- See 2026-12-09.

## 2026-12-09

### Decisions
17. The plan follows the official assessment criteria to the letter. Adjustments recorded in CLAUDE.md:
    - Data handling in the models, business logic in the views (criterion M(vi)).
    - Checkout prefilled with the buyer's known name and last address.
    - "Processing…" indicators during payment and image upload.
    - Main navigation menu built first in milestone 2.
    - TESTING.md created with the first feature and filled in with each one.
18. Artworks state what buyers need before bidding, after comparing with Catawiki: size in centimetres (height, width, optional depth), signed or not, a fixed shipping price and the country it ships from. Not copied: proxy bidding, reserve prices, estimates, weight and search attributes. More photos per artwork is a could-have.
19. Time left is calm text; a live countdown appears only in the last 24 hours.
20. Information in layers on the artwork page: essentials always visible, more details on request.

### Done
- Criteria adjustments recorded in CLAUDE.md (decision 17).
- Main navigation menu, first version (#42, stays open until all its links exist).
- Log in and out (#25), registration with a unique email (#10), artist profiles (#16).
- Cloudinary set up for uploaded images, with its own API key; `CLOUDINARY_URL` in env.py and on Render.
- Artwork submission (#17), with numeric size, signature and shipping added after comparing with Catawiki.
- "My artworks" with review status (#19), editing and deleting (#18), curation desk in the admin panel (#36).
- TESTING.md created and filled in with every feature: 100 automated tests, all passing; first two bugs recorded.
- README gains Testing and Credits sections; schema updated.
- Bootstrap 5.3.9 from its CDN with integrity checks; every Bootstrap snippet credited in a comment.
- Live site deployed with all migrations; production creates tables on each deploy.
- 13 of 43 issues closed (30%).

### Half done
- #42 menu: Auctions and an Account page still to come.
- #43 (milestone 3): lock artworks that have bids; `Artwork.can_be_changed()` is ready for it.

### Open
- Confirm the AI policy with the mentor (still waiting).
- Revisit the positioning copy: "emerging artists" may put off established artists (option: "sold by the artists themselves"). Planned for milestone 5.
- Artist portrait: add with V5 (#11), reusing the Cloudinary setup.
- Images are served at full size; add Cloudinary thumbnails before Lighthouse testing.
- Later, outside this project: a personal Claude setup (global CLAUDE.md, a /feature skill, hooks) that follows this workflow.
- The user's real artworks and a second artist (with written permission and credits) for the sample data.

### Next step
- D4 (#39): deactivate an abusive account. Then the public artwork page (approved artworks only, information in layers), which also closes A10 (#40) and V8 (#14), followed by V5 (#11) and V1 (#7).

## 2026-12-10

### Decisions
21. The official assessment document (Unit 4, pages 55–65) is the reference for AI use: AI-generated code is attributed as an external source (page 65). Kept outside the repository, as it is copyrighted.
22. Could-have stories B9 watchlist (#33) and B10 password reset (#34) moved out of scope; Should-have stories wait until payment (milestone 4) is done.
23. Auctions use fixed durations (3, 5, 7, 10 or 14 days); the server sets the end time. One live auction per artwork, enforced by a database constraint.
24. Manual tests are done in batches: a feature may merge on passing automated tests, but its manual rows enter TESTING.md only after the user has run them.

25. Scope cut to protect the core flow (start → browse → bid → close → pay → purchase page): out of scope V6 #12, V7 #13, Buy Now A9 #24 and B11 #35, D2 #37 and the live countdown. Merged: B3 #27 and #43 into B2 #26; B7 #31 into B6 #30; A8 #23 into B5 #29; A6 #21 into B4 #28 (account page: Bids and Sales). B12 #41 framing at checkout kept.

### Half done
- Nothing: the scope cut and starting an auction (#20) were merged.

## 2026-12-11

### Done
- Auction list in Grid and the auction panel on the artwork page (#8, #9).
- Bidding with confirmation, server validation and a database lock (#26).
- Closing auctions on request, creating the winner's order, and 48-hour expiry (#29).
- Account page with Bids and Sales (#28).
- Fix: artworks with bids can no longer be edited or deleted.

## 2026-12-14

### Done
- Checkout in two steps: shipping address, then Stripe's Payment Element (#30).
- Stripe webhook with three checks: signature, confirmation with Stripe itself, and the amount matching the order. Repeated notices change nothing.
- Stripe CLI set up for local webhook tests.

### Decisions
26. A webhook notice is trusted only after asking Stripe whether the payment succeeded, so a leaked webhook secret cannot mark an order paid.

## 2026-12-15

### Done
- Purchase page with the certificate of authenticity (#32).
- Shipping details for the artist, only for their own paid sales (#22).
- Orders listed read-only in the admin panel (#38).
- Fix: shipping text leaves out an empty country.
- Framing chosen at checkout (#41): each option shows its total and dispatch time; the order copies the choice; the amount on Stripe is updated when the total changes.
- README: order fields and a Known Limitations section. TESTING.md: 323 tests, all passing.
- 30 of 31 in-scope issues closed (97%). Only V9 #15 (accessibility) remains, for the polish phase.

### Decisions
27. Other AI tools used in the project (ChatGPT, Gemini for images and debugging, and Figma) are declared in the README's AI Usage section.
28. Changing the frame while Stripe confirms a payment is recorded as a known limitation, not solved in code.

### Half done
- Stripe on Render: the three variables are set, but the live webhook endpoint was not yet created in Stripe's test mode (the dashboard was in live mode). `STRIPE_WEBHOOK_SECRET` on Render must then be replaced with that endpoint's signing secret.

### Open
- Confirm that the keys on Render start with `pk_test_` and `sk_test_`.
- Add ChatGPT, Gemini and Figma to the README's AI Usage section.
- Screenshots for the documentation, redone in the polish phase with an invented address and Stripe in English.

### Next step
1. Finish Stripe on Render and test with `stripe trigger payment_intent.succeeded` (expect 200).
2. `seed_demo` with real artworks and auctions in every state, for the demo on Friday 18 December. Waiting for the artwork details, the second artist's name and written permission, and the watermark decision.
3. Then UX and front-end polish, including V9 #15.

## 2026-12-16

### Done
- Progress log brought up to date (11 to 15 December).
- Stripe on Render: a webhook destination created in the Stripe sandbox, its signing secret set on Render, and a test event delivered with status 200.
- Fix found while checking: the keys on Render came from a different Stripe environment than the webhook, so live payments would never have been confirmed. Both keys were replaced with the sandbox's keys; the deploy is live.
- README: the Stripe deployment steps now say that keys and webhook must come from the same sandbox, and how to test the destination.

### Decisions
29. Local development and the live site use separate Stripe test environments: locally, the Stripe CLI forwards events; on the live site, the sandbox's webhook destination does.

### Open
- Full payment test on the live site, once `seed_demo` creates an order awaiting payment.
- Add ChatGPT, Gemini and Figma to the README's AI Usage section.
- Screenshots for the documentation, redone in the polish phase with an invented address and Stripe in English.

### Next step
1. `seed_demo` with real artworks and auctions in every state, for the demo on Friday 18 December. Waiting for the artwork details, the second artist's name and written permission, and the watermark decision.
2. Then UX and front-end polish, including V9 #15.

## 2026-12-17

### Done
- `seed_demo` command: demo accounts, ten artworks and auctions in every state, built through the models' own methods; 13 tests, run on the development database and checked by hand.
- Bug found on the real service: Cloudinary drops the file extension, so artworks are now checked before the image is uploaded.
- Edna Lima gave written permission; the demo images are committed.
- README: Demo Accounts, the demo variables on Render, `seed_demo` in the build command, and Media credits.
- The demo is live on Render: `seed_demo` runs in the build command, with the demo passwords set on Render. The public demo password is in the README.
- Full payment on the live site passed: Heat paid by `collector-a`, confirmed by Stripe's webhook.
- The ghost of a sold artwork is not built yet: a manual test row wrongly marked it Pass and was corrected; it is now #44.
- #44 ghost built, tested and closed; the home view now orders artworks explicitly (bug caught by an older test).
- Prices group thousands ("€1,170"); bid fields keep a plain number.
- #15 contrast: links and help text raised to WCAG AA; form fields get the dark focus outline.
- Custom 404 and 500 pages; long Python lines wrapped to 79 characters.
- README: a Features section by type of user. 350 tests, all passing.
- UX heuristic review: nine fixes (price and time on the home page, "Sold for" on the artwork page, readable width, one heading scale, square corners, link to all auctions, footer, favicon, title separators). 358 tests, all passing.

### Decisions
30. Demo images are small copies (1600 px, no EXIF) without a watermark.
31. The curator's password (`DEMO_ADMIN_PASSWORD`) stays out of the public README and is sent to the assessor with the submission.

### Open
- Manual checks pending (marked Pending in TESTING.md): thousands separator, error pages and the UX polish, on the live site.
- The W3C validator refuses automated requests: HTML and CSS validation is done by hand in the browser.
- Refresh the demo dates before the assessment (done on 18 December: `refresh_demo`).

### Next step
1. By hand: keyboard and screen reader pass for #15, Lighthouse, W3C and Jigsaw validators, the pending manual checks.
2. Before the assessment: a way to refresh the demo dates, since Heat is now paid and live auctions end between 21 and 25 December.

## 2026-12-18

### Done
- README: "Technologies Used" with the reason for each tool; plan headings now describe what is built; link to the Bugs section.
- `refresh_demo`: gives the demo auctions new end dates and relists demo artworks that ended unsold; paid sales and other users stay as they are. 12 tests.
- Hook is always left waiting for `collector-a`'s payment, with a fresh 48 hours on each run, so the assessor can try "Pay now". 6 tests.
- `refresh_demo` added to Render's build command and checked on the live site. 376 tests, all passing.
- A message for the assessor drafted (live site, admin login, where the demo accounts are).

### Decisions
32. The demo is refreshed on every deploy; a last deploy on submission day sets the dates for the assessment.
33. Hook keeps the 48-hour rule like any sale: if the assessor comes later, it lapses, and the rest of the demo still works.

### Open
- Manual checks pending (marked Pending in TESTING.md): thousands separator, error pages, the UX polish, Hook's payment.
- #15: keyboard and screen reader pass.

### Next step
1. By hand: the UX polish walk on the live site, then keyboard and screen reader, Lighthouse, W3C, Jigsaw and the CI Python Linter.
2. README AI Usage: details of ChatGPT, Gemini and Figma.
3. Deploy on submission day.

## 2026-12-18 (later) to 2026-12-23

### Done
- The collection on a dark wall: a moving shaft of light, a fine grain, a title and count, How it works in a `<details>`.
- The ghost became particles drawn from the image by an SVG filter. Each artist's name links to their portfolio.
- Black and White themes for the whole site, chosen in the footer and kept in a cookie. Black is the default.
- The story opens with three fixed photos made with ChatGPT and names the work that ends first. Declared in Credits and AI Usage.
- Fix: the story's light button was unreadable in Black.
- Live Art went into the backlog as issue #46.
- The demo sale moved from Knot to Pillar. `refresh_demo` made the move once on the live site, removing only the demo sale.
- Search and filters (#12): search from the start of words, only on the auctions page. Style, colour and mood come from fixed lists, and the 22 demo artworks were tagged.
- Every change above was checked on the live site. 448 tests, all passing.

### Decisions
34. Black and White themes for the whole site, Black by default. A dynamic theme comes later, on the artwork page only.
35. The demo sale is Pillar, so Knot hangs as itself.
36. Search lives only on the auctions page, where the results are; the header stays quiet.

### Open
- Rai's manual checks marked Pending in TESTING.md: the themes, the filters with keyboard and phone, the build log lines, and `collector-b`'s purchase of Pillar.
- Final place of the theme switch.
- Upscaled (about 3000 px) versions of the three story photos.

### Next step
1. Validators: W3C, Jigsaw, JSHint and the CI Python Linter. Then Lighthouse.
2. The pending manual checks.
3. README AI Usage: details of Gemini and Figma.

## 2026-12-29

### Done
- A 5% commission, shown to the artist on their sale page; a For artists page, where Sell leads visitors and buyers.
- The upload form: the image dropped in a paper folder, the fields in short groups. A drawn icon for each step of a sale. A notice on every page when an artwork is approved.
- W3C fixes: end times, the search field and file inputs. 474 tests, all passing, before the design work below.
- Sold works left the wall for a "Recently sold" section under it, whole and in colour; the particles filter was removed. The collection header now has a title, a count and How it works as three numbered steps.
- Log in and register open on a card with a story photo.
- The menu stays at the top: dark dissolving glass on the home page, a solid band in the theme's colour on every other page.
- Light through leaves on the home wall: sun in White (ChatGPT photo), moonlight in Black (Gemini photo), both turned into neutral light maps. The light's colour follows the visitor's time of day.
- The artwork page: one buy block, an artist card that opens on request, the facts in a short list, and "More by the artist" and "Similar works" under it.
- The story's third photo is now a work in a living room (Gemini).
- Issue #47: the curator team, shown on the site (future).

### Decisions
37. The house keeps 5% of the winning bid, never more; shipping and the frame go to the artist in full. No buyer's fee.
38. Sold works do not hang among works for sale: they gather under "Recently sold", four at most.
39. No watchlist (out of scope). No automatic theme by time of day: only the light's colour follows it.
40. "Verified artist" is not claimed; the artist card says every work is approved by our curators. Verified artists, a track record and Google or Apple sign-in are Future Ideas.
41. The menu: dark dissolving glass on the home page in both themes; a solid band in the theme's colour elsewhere.
42. Small grey text on the lit wall keeps AA contrast: White's grey is #444442, Black's is #a8a8a4 under moonlight at 0.11.

### Open
- Photos for the log in and register cards (Rai has some ready).
- Pending manual checks in TESTING.md: the menu on the auctions page, phones, keyboard and reduced motion on the new pages.

### Next step
1. Preview a quiet progress mark for the story ("01 / 03"), moved only by the scroll.
2. Full test suite, then Jigsaw, Lighthouse and W3C on the new pages.
3. Rai's manual checks, wireframes in Figma, README review against the Distinction criteria.

## 2026-12-29 (later): closing the UX of every page

### Done
- Story: a three-segment progress bar; the photos blend into each other on a shorter scroll (140vh, #49); one band of sunlight crosses the last photo; a sharper room photo (#48).
- Home: the collection is titled "Live auctions" ("15 works open for bids"); the menu over the story is a steady band without blur (#50); sold works gather in the centre.
- Every page hangs in the soft room by default. One shared card for every action: log in, register, become an artist, confirm a bid, start an auction, delete a work, both checkout steps, the purchase (with the certificate on a second sheet) and the sale. The artwork form and the 404 and 500 pages lie on the same paper.
- Auctions page: a shape filter, the shared head and a Filter pill; a smaller Grid, four at most in a row, gathered in the centre.
- Artwork page: the room behind it, a spec sheet in layers, a quieter secondary voice in White (AA measured), a fine focus ring.
- Artist page and My artworks on the shared head and Grid; the current portrait shown instead of a raw path; artist tiles without an outline (#51).
- Footer with Explore, Account and House, Instagram and YouTube, and a Privacy and cookies page.
- Messages are quiet notes with a fine line; no line around the menu band; code in the page's own ink.
- Titles never in italics, in every caption (#52).
- 535 tests, all passing; W3C, PEP8 and JSHint clean on the changed pages.

### Decisions
43. The menu band has no line above or below; over the story it is nearly solid and unblurred.
44. Every action happens on one card: the work (or a story photo) beside light paper, in both themes. Stripe's fields always take their light look on it.
45. Titles are never in italics; captions stay on the left edge, and only the works gather in the centre.
46. In White, labels and notes use #55534e and lines are translucent, so they keep 4.5:1 under the evening leaves.

### Open
- Rai to review #48 to #52 one at a time tomorrow before pushing them further; anything refused is reverted.
- Rai: fix ghost-bw's bio ("A ghost artist"); on the live site, upload the portraits and rename rai-ghost to ghost-bw.
- Ring and Eclipse need originals of at least 1600 px (the Ring mockup gives only about 800 px).
- Start an auction was not seen in a browser: no approved work without an auction in the local data.

### Next step
1. Review #48 to #52 with Rai, one at a time.
2. Three new works by Rai in `seed_demo` (test first): Coil (365), Delta (360) and Shield (327), from `railso.art - 12/13/17.jpeg` (4961 × 7016), same medium and size as the others, a similar price.
3. Phone and iPad checks, then the Pending manual tests in TESTING.md.
4. During work, run only the changed app's tests; the full suite once, before each push.

## 2026-12-30: phones, speed, the mentor's review and the validators

### Done
- Demo data: Rai's and Edna Lima's portraits added by `seed_demo`, also to an existing demo; seen on the live site.
- Phone: the menu button is two fine lines that turn into a cross; the story's bar keeps Live auctions and Sell your work; the story moves one picture per swipe (scroll snap); the Drift is a zigzag, one work at a time, left then right; captions keep to the title and the data; Log in and Create an account are the form alone. Checked on Rai's iPhone.
- Theme: chosen from a half-filled circle in the menu, shown as Dark and Light; the footer switch went. The privacy page names four cookies, `view` included.
- Speed: story photos as WebP; the Drift's and the artwork page's images carry their size, so nothing jumps. Lighthouse on a phone 84 to 89 on every page (the artwork page went from 70 to 87), desktop 98 to 99, the rest 100. Ten reports in TESTING.md.
- Contact's arrow is a drawn SVG, never an iPhone emoji. For artists: the four steps first, then a quiet FAQ (#70).
- The mentor's review (email, about 19 Dec): sold works already shown whole under Recently sold; editing without a new image fixed for artworks and portraits (Cloudinary names have no extension), checked on the live site; the demo now renews itself (`DEMO_AUTO_REFRESH` on Render) so the payment can be tried at any time; a "For the Assessor" section opens the README.
- Messages float under the menu on a translucent ground; good news leaves after ten seconds, errors stay.
- Validators, with prints in TESTING.md: W3C's online validators are offline since 20 Dec (intrusion), so the W3C checkers ran locally. HTML: 15 live pages, no errors. CSS: five errors fixed, no errors. JSHint and PEP8 clean.
- README: up to date with the site, the five planes of UX, a responsive screenshot, the AI Usage expanded (the SVG wireframes drafted with Claude, adjusted in Figma), and Rai's hand-drawn sketch.
- TESTING.md: Pending checks verified, obsolete rows marked Superseded, today's bugs recorded.
- Issues #68, #69 and #71 (a 3D gallery room) as future ideas; #46 (live painting room) noted again.
- Hook waits for payment again after collector-a's demo purchase, so the mentor and the assessor can both pay. Renewal checked on the development server.
- Final review of the README and TESTING.md against the criteria; keyboard, Safari and Firefox passed (Rai); screen readers covered by the code and Lighthouse.
- 573 tests, all passing.

### Decisions
47. The theme lives in the menu as a half-filled circle; the words are Dark (Black) and Light (White).
48. On a phone the Drift is a zigzag from Rai's sketch, and the story moves one picture per swipe.
49. On a phone the caption leaves out the artist: the title, then the price and time left.
50. On a phone, Log in and Create an account are the form alone, on the theme's own ground.
51. Design freeze after #70: from now on only errors (broken, illegible, inaccessible); new ideas go to the backlog.
52. The live demo renews itself on visits, at most once an hour, only with `DEMO_AUTO_REFRESH`. Hook can be paid only once: nobody pays it before the assessment.
53. Messages: info and success leave after ten seconds, warnings and errors stay; the time pauses on hover and focus.
54. Only the real photo of the hand sketch goes in the README; ChatGPT's redrawn version is not used.
55. Screen readers are covered by the code, the automated tests and Lighthouse, not by a manual VoiceOver pass; the keyboard is tested by hand (passed 30 December).
56. Hook waits for payment again after collector-a's demo purchase, so the mentor and the assessor can both pay; a real buyer's purchase is never touched.

### Open
- Rai's manual checks: reduced motion (story, light, messages), payment in both themes (not on Hook), the curator's approval notice, Safari and Firefox.
- In two days: as `collector-a` on the live site, Hook still waits for payment (the renewal works).
- The curator's password for the assessor, given privately, never in the README.
- The mentor's email is drafted; send it after the deploy.

### Next step
31 December is the day for the last fixes and debugging; the hand-in comes later, calmly, before 8 January.
1. Rai pushes `main`; after the deploy, send the mentor's email and pay for Hook on the live site as `collector-a` (it should wait again within the hour).
2. Rai's remaining manual checks (about 40 rows: reduced motion, story and light, themes, artist forms, curator notice, payment, tablet), recorded as Pass or Fail.
3. Fix whatever fails, then a final deployment check.
