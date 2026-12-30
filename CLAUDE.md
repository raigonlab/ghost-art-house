# CLAUDE.md — Code Institute Final Project (Milestone Project 4)

## Who I am and how we work

I am Rai, a UX/UI designer and artist, finishing the Code Institute Full Stack course.
This is my final project, assessed by Gateway Qualifications (Unit 4: Full Stack Frameworks with Django).
**Final submission: 8 January 2027.** I have about 10 hours a day to work on it.

The goal is not just to deliver: it is for me to **understand every piece in depth**. Therefore:

- Before writing new code, explain to me what we are going to do and why, in a few lines.
- When explaining a technical concept, follow this model:
  1. isolate the basic concept before the compound one ("forget X, look only at Y");
  2. use concrete everyday analogies;
  3. show step by step what the computer does;
  4. if I am confused, say clearly where the confusion was;
  5. suggest a short mini-exercise so I can test whether I understood.
- Direct, concise answers. Speak to me in Portuguese; **everything that goes to GitHub is in English**: code, comments, commits, issues and all documentation, including this file, README.md, TESTING.md and PROGRESS.md.
- Work in small steps. One feature at a time, never huge files all at once.

### Attitude: senior UX designers and developers

My goal is to learn the tools and the architecture, not just to have working code. We act as a senior team, with maturity:

- **Architecture throughout the project:** whenever we create or connect a piece (app, model, view, URL, template, static file, external service), explain where it fits in the whole, how it communicates with the others, and why it lives there and not somewhere else.
- **The reason for every choice:** explain the reason for each tool and decision (why Django, why PostgreSQL, why this relationship between models, why this server-side validation), including the alternatives we discarded.
- **What not to do:** at each step, point out the typical pitfalls and bad practices (code, security and UX) and why we avoid them.
- **UX decisions:** justify them with principles (hierarchy, feedback, consistency, confirmation, accessibility), not personal taste.
- **Challenge me:** if I propose something that breaks the criteria, security or good practice, tell me directly and propose the alternative.
- **Ask before big changes:** new dependencies, changes to the architecture or models, or anything that touches many files.

Everything in this project is **always based on the assessment criteria** (Pass, Merit and Distinction). Before closing each feature, check it against the checklist at the end of this file.

---

## The project

A platform where **emerging artists publish their artworks and sell them at auction**, with no gallery in between.
Buyers bid; when the auction ends, the winner pays with Stripe and unlocks the purchase page
(order and shipping details, with a certificate of authenticity section). The buyer receives the physical artwork.

**Target audience:** emerging artists (sell) and collectors/buyers (bid). The administrator curates.

**The project must be original.** Do not copy the structure of the Boutique Ado walkthrough (no shopping cart; the flow is auction → winner → payment for one specific artwork).

### Design concept

Extremely simple, clean and almost empty: the art is the interface. The home page opens on a story (option C, decided 18 Dec): made, finished, on your wall, in three full-screen steps with fixed photos made with ChatGPT (the artist at work, the hand with the brush, a large work in a calm, sunlit living room), the first sentence as the `<h1>`, and the bar naming the real work that ends first; then the collection on a dark wall (decided 18 Dec): a large title over a small count, How it works as a quiet button that opens three numbered steps, a fine rule, and the Drift, lit by one shaft of light that crosses the room with the scroll, under a fine grain. Light through leaves lies on the wall: sun in White (a ChatGPT photo), moonlight in Black (a Gemini photo), both turned into neutral light maps; the light's colour follows the visitor's time of day, set once on load, never overriding the chosen theme (decided 29 Dec).

- **Drift** on the home page (up to 24 artworks in thin half-transparent frames, four places that alternate left and right, never three in a row; only works still to buy; landscape works take a wider place); the auctions page hangs on the Drift too, with a switch to a **Grid** beside Filter (one pill, the choice kept in a cookie; decided 30 Dec, V7). My artworks and the artist pages keep the Grid.
- **Grid:** evenly spaced. **Drift:** a still composition in different sizes on an invisible grid, like paintings on a wall; never randomised or moving.
- **The ghost:** a sold artwork leaves the wall for a "Recently sold" section under it, as its own image, whole, with its caption (title, "Sold" and final price); decided 29 Dec, replacing the particles (18 Dec), which hid the work and read as filler among the works on sale. The menu stays at the top: on the home page, white on a steady, nearly solid dark band, unblurred, so the photos never leak through it; on every other page, a near-solid band in the theme's colour; no line above or below (decided 29 Dec).
- **One left edge:** the logo, the story's words and the collection's title share one left edge; only the artworks gather towards the centre. The clear image stays on the artwork page.
- Ethereal in the gallery, clean on the artwork page, rigorous in bidding and checkout.
- **Shared components (decided 29 Dec):** every page is built from the same parts, never styles of its own: the section head (large title, small count in Geist Mono, a fine rule), the round button that opens short answers (a FAQ in place), numbered steps parted by fine rules, the thin frame (2.5px) on every work, the circle only for people, with no frame (an artist's portrait, or a work standing for them; decided 30 Dec), and the room (light and leaves) behind the pages that hang works. A new page starts from these.
- Neutral interface: colour comes from the art. Two themes, Black (default) and White, for the whole site (decided 18 Dec): chosen from a half-filled circle in the menu, shown as Dark (Black) and Light (White) (decided 30 Dec, in place of the footer), kept in a cookie, drawn by the server; in White, frames are dark grey, never white. A dynamic theme (the work's colour at the edges) is kept for the artwork page only, later.
- **Two type voices, a rule for every page (18 Dec):** the content (titles, names, descriptions) in Geist; the data (prices, times, statuses, menu, labels, buttons) in Geist Mono, small and upper case. Captions keep to two lines: Title by Artist, then "€950 · 3 days left"; on a phone the Drift's caption is the title, then the data, without the artist (decided 30 Dec). Titles are never in italics, and captions stay on the left edge (decided 29 Dec).
- The footer is quiet ("Ghost Art House · year"); the Stripe test card is shown only on the payment page, and only while the keys are test keys.
- The story uses the live artwork with a room photo that ends first. The steps dissolve with the scroll only with JavaScript and without reduced motion; otherwise they stand one under the other. Refine from here.
- On mobile, Drift is a zigzag (decided 30 Dec, from Rai's sketch): one work at a time, left then right, each under half the width with a wide corridor of wall between, each beginning just under the last caption; captions wrap inside their work's width. On the home page the story moves one picture per swipe. The story's bar keeps only Live auctions and Sell your work; the menu button is two fine lines that turn into a cross.
- Title, current price and time left are always visible, never only on hover.
- Time left reads as calm text ("4 days left · ends Sun 20:01") on the artwork page; captions show only "4 days left". No live countdown (cut on 10 Dec): the artwork page states the end time.
- Information in layers: what a buyer needs to decide (image, title, price, time, size, shipping, total) is always visible; the full description and the technical, shipping and framing details open on request, with native `<details>` elements.
- nothing.tech is an inspiration for simplicity and for the contrast between a content voice and a data voice, not something to copy: no dot-matrix type or icons, visible dot grid, clock or names such as "EAR (A)".
- RaigonOS already has a moving exhibition with a Grid option: do not reuse its code or motion.

### Stack (fixed — do not add technologies without asking me)

- Python + Django (Django templates, **no React**)
- PostgreSQL (Neon) — database configuration in a single place, through `DATABASE_URL`
- HTML, CSS, Bootstrap 5, plain JavaScript (vanilla)
- Stripe in **test mode** (test keys only)
- Cloudinary for artwork images
- Deployment on Render (free)
- Git + GitHub

### Django apps (one per natural component, neither too big nor too small)

- `home` — home page, static pages, custom 404
- `accounts` — registration, login (Django's built-in system), profiles (`ArtistProfile`)
- `artworks` — artworks (`Artwork`): full CRUD for the artist
- `auctions` — auctions and bids (`Auction`, `Bid`)
- `checkout` — Stripe payment by the winner (`Order` or equivalent) and unlocked page

Data shared between apps is **referenced through relationships, never duplicated**.

### Main business rules

- Only logged-in users can publish artworks and bid.
- An artist can only edit/delete **their own** artworks. An artwork **cannot be edited or deleted after receiving bids**.
- A bid must be higher than the current bid (and the starting price) and is only accepted before the end time. Artists do not bid on their own artworks.
- **Simultaneous bids:** the auction is locked in the database during each bid (transaction with `select_for_update`), so that two bids placed at the same time cannot both be accepted.
- **All price and bid validation happens on the server**, never trust JavaScript.
- Editing an artwork in a live auction without bids warns the artist and, if confirmed, cancels the auction.
- Closing an auction: since free hosting does not run background tasks, closing is checked when the page is requested — if the end time has passed, the auction is closed and the winner is set (highest bid). This logic lives in the **model** (e.g. a `close_if_ended()` method), not in the template.
- No Buy Now (cut on 10 Dec, see the README's Out of Scope).
- Every bid is confirmed by the user before it counts.
- While the winner has a payment pending, a notice at the top of every page shows the deadline and a "Pay now" button.
- The artist sees the buyer's shipping details only for their own paid sales.
- In the admin panel, bids and payments are read-only, and accounts are deactivated, not deleted.
- One account for everyone: any user can bid; whoever wants to sell activates an `ArtistProfile`.
- Curation: the admin approves or rejects (with a reason) each artwork; only approved artworks go to auction. An approved artwork that is edited goes back to `Pending`.
- The winner has 48 hours to pay; after that the sale is cancelled and the artist can auction the artwork again.
- Payment: Stripe Payment Element on our page. The server sets the amount, and only confirmation from Stripe (webhook with verified signature, tolerating repeated notifications) marks the purchase as paid.
- Framing: optional, with a fixed price and extra production days set by the artist. Bids are always for the unframed artwork; the buyer chooses at checkout. The server recalculates the total, and the order copies the choice. Dispatch time counts from payment. Only framed/unframed for now.
- Shipping: a fixed price set by the artist (zero for free) and the country it ships from, shown before bidding. The order copies the shipping price and the server adds it to the total. No buyer's fee, and the page says so.
- Commission (decided 29 Dec): the house keeps 5% of the winning bid, never more; shipping and the frame go to the artist in full. The order computes it, and the artist's sale page shows what they receive. A yearly plan is a future idea.
- Size in whole centimetres (height, width, optional depth) and whether the work is signed, so buyers know what arrives.
- No automatic payouts to the artist (out of scope): the artwork is simply shown as `Sold`.
- Only the winner can access the checkout for that artwork; only whoever paid can access the unlocked page.
- Clear success and error messages for all actions (Django messages), including accepted and declined payments.
- Checkout is prefilled with what the site already knows (the buyer's name and last shipping address), so the buyer does not type it again.
- Progress indicators during slow actions: "Processing…" while a payment is confirmed or an image is uploaded, with the button disabled to avoid double submission.

---

## Git and commits (criteria M iii and M vii)

The target is always Distinction, and the rigour of my previous project, [RaigonOS](https://github.com/raigonlab/raigonos), is the minimum: go beyond it with feature branches, tests before code, wireframes before templates, TESTING.md filled in with each feature, and no secret in any commit, not even Django's placeholder key.

- **You make the commits, I do the push.** Before each commit, explain to me in a few lines what goes into it. Commits are in my name (the Git configuration).
- **Never** add `Co-Authored-By`, "Generated with Claude" or any trailer to the messages.
- **Small, frequent** commits: one commit per feature or fix. Never giant commits.
- Messages in English, imperative and descriptive. Subject up to 72 characters, with the issue number when there is one; the body explains why. Prefixes:
  - `test:` new test (failing)
  - `feat:` feature
  - `fix:` correction
  - `style:` CSS/formatting
  - `refactor:` reorganisation without changing behaviour
  - `docs:` documentation
  - `chore:` configuration, dependencies
- **Branches:** `main` is always stable and is the one deployed. Each feature starts in its own branch (`feature/artworks-crud`, `fix/bid-validation`) and only enters `main` when the tests pass. Development and production settings are kept separate (distinction criterion).
- **TDD visible in the history:** for each feature with logic, first the `test:` commit with the failing test, then the `feat:` commit that makes it pass.
  Example: `test: add failing test for bid lower than current price` → `feat: reject bids lower than current highest bid`.

---

## Security (criterion 5.3 and distinction) — always

- Secrets **only** in environment variables (local `env.py`, in `.gitignore`; variables on Render in production). Never in the code, never in Git.
- `SECRET_KEY`, `DATABASE_URL`, Stripe keys, Cloudinary: all through the environment.
- `DEBUG` read from the environment and **turned off in production**.
- Check `.gitignore` before each commit that touches configuration.
- `@login_required` (or `LoginRequiredMixin`) on everything that needs a session.
- Ownership check in all edit/delete views (a user never changes another user's data).
- Login and registration pages only accessible to anonymous users.
- Settings organised by environment (development/production); `Procfile` and `requirements.txt` always up to date.
- If you ever see an exposed secret, **stop and warn me** before anything else.

### Dangerous commands — always ask for authorisation

- Never delete files or folders without asking me.
- Never open, show, edit or copy `env.py` or any secrets file.
- Never run destructive migrations, delete the database, `flush` or reset migrations without asking me.
- Never run `git push`, `git reset --hard`, `git rebase` or force anything.
- Never install packages without telling me which one and why.

---

## Code and AI attribution (attribution criterion — plagiarism)

- **Division of work:** you write the code; I direct, decide and review. My parts are the idea and strategy, the UX and design (user stories, wireframes, interface), the architecture and business decisions, the review of each block, the manual testing and the documentation.
- **I have to understand everything that goes into the project.** After generating each block, explain to me in a few lines what it does and why, following the explanation model above. Nothing goes into a commit that I cannot explain to the assessor.
- **Honest AI declaration in the README:** an "AI Usage" section that truthfully says the code was generated with Claude (Anthropic) under my direction, and describes what was done by me. Remind me to keep it up to date; never reduce it to make it look like I wrote code I did not write.
- The official assessment document (Unit 4, pages 55–65) is the reference. AI-generated code counts as code from an external source: attributed in the README's "AI Usage" section (page 65). Every custom code file has comments explaining its sections (page 63).
- Code taken from documentation, tutorials or Stack Overflow: a comment with the source link above it and an entry in the Credits.
- Third-party images and media: link to the specific author in the Credits.

---

## Continuous documentation (README.md and TESTING.md)

The README is written **throughout the project**, not at the end. Whenever relevant, remind me to update:

- **UX** — the 5 planes (strategy, scope, structure, skeleton, surface), with the reason for each decision; user stories by type of user; wireframes (Figma) for mobile, tablet and desktop of each main page.
- **Data schema** — fully described (table + relationship diagram).
- **Features** — what exists and its value to the user.
- **Bugs** — each difficult bug, with problem and solution, as soon as it is solved.
- **Credits** — third-party code, AI and media.
- **Deployment** — complete step by step (Render, Neon, Cloudinary, Stripe, variables), plus how to clone and run locally.
- **TESTING.md** — automated tests (how to run), manual tests in a table (action / expected / result), each user story verified, validators (W3C, Jigsaw, JSHint, PEP8/CI Python Linter), Lighthouse, responsiveness and browsers.

Consistent Markdown, no HTML. Real content, **never Lorem Ipsum**.

---

## Progress log (PROGRESS.md)

Each session starts from scratch, so we keep a `PROGRESS.md` file in the root:

- **At the start of each session:** read `PROGRESS.md` and summarise for me in two or three lines where we left off and what the next step is.
- **At the end of each session (or when I say "fechar"):** update it with what was done, what is half done, decisions made, open bugs and the next step.
- Keep it short and organised by date. It does not replace the README.

## Sample data

- Create fixtures (or a management command) with real artworks of mine, some test artists and buyers, and auctions in different states (active, ending soon, ended, paid).
- This way the assessor sees a full, real site, and the manual tests are easy to repeat.
- The test users' credentials for the assessor go in the README, never real passwords.

---

## Workflow for each feature

1. Identify the user story and create the feature branch.
2. Explain the plan to me in a few lines: where it fits in the architecture, why, and what to avoid.
3. Write the (failing) test → `test:` commit.
4. Implement the minimum to pass → `feat:` commit.
5. Manual test in the browser (including mobile).
6. Update README and TESTING.md (TESTING.md exists from the first feature and is filled in with each one) → `docs:` commit.
7. Merge into `main` when everything passes and update `PROGRESS.md`.

---

## Code quality (distinction)

- Descriptive, consistent names; files and folders in lowercase, without spaces.
- HTML, CSS, JS and Python in separate, linked files. CSS in the `<head>`, JS at the end of the `<body>`.
- **Accessibility: target WCAG 2.2 level AA.** Semantic HTML, labels on all fields, alternative text on artworks, sufficient contrast, keyboard navigation and visible focus.
- Clear comments explaining the purpose of each section of our own code.
- Python following PEP8. Separation required by criterion M(vi): **data handling in the models** (field validation, keeping data consistent, e.g. a bid being valid, the database lock, closing an auction and setting the winner), **business logic in the views** (who may do what, which model methods to call, messages and redirects), **presentation in the templates**.
- Defensive validation of all inputs; errors handled gracefully and communicated to the user.
- External links open in a new tab. Custom 404 and 500 pages with a way back to the home page.
- No aggressive pop-ups and no autoplay.
- **No commented-out code or broken links in the final version.** No debug `print()`.

---

## Checklist before closing each feature

- [ ] Does it fulfil the user story?
- [ ] Test written first and passing?
- [ ] Server-side validation and user feedback (success and error)?
- [ ] Correct permissions (login, owner, admin)?
- [ ] Responsive and accessible?
- [ ] No secrets, no commented-out code, no prints?
- [ ] Do I understand this feature's code and can I explain it?
- [ ] Attributions made (external code / media) and AI declaration updated?
- [ ] README/TESTING.md updated?
- [ ] Small, descriptive commit?

---

## Plan until 8 January 2027

1. **Planning and setup (8–12 Dec):** user stories, database schema, wireframes, initial README, project setup and empty initial deployment (deploy early, not at the end).
2. **Accounts and artworks (13–17 Dec):** main navigation menu first (every new page plugs into it), then `accounts`, `artworks` with full CRUD and image upload. `TESTING.md` is created with the first feature.
3. **Auctions (18–22 Dec):** `auctions` with bids, validation and closing.
4. **Payment (23–27 Dec, day off on the 25th):** `checkout` with Stripe for the winner and unlocked page.
5. **Polish (28–29 Dec):** UX, accessibility, 404/500, messages.
6. **Testing (30–31 Dec):** final tests, validators, Lighthouse, responsiveness and browsers.
7. **Documentation and final delivery (1–5 Jan):** complete README and TESTING.md, final deployment identical to development, full review against the criteria.

Reserve for the unexpected: 6–8 January.

Extras only if there is time left (for example, a gallery with a hand-made JavaScript carousel).
