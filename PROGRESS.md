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
- Start milestone 2, Accounts & Artworks: main navigation menu, then registration and login (V4 and B1).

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
