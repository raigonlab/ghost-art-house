# Progress Log

## 2026-12-08

### Done
- Project board, 7 milestones, MoSCoW labels and 6 issues created on GitHub.
- Scope closed (issue 1).
- Initial README.
- 33 user stories written and added to the board (issue 2).
- Data schema designed and documented (issue 3).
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

Target: Distinction.

### Open
- Confirm the AI policy with the mentor before starting the code.
- Confirm with the mentor that the similarity to RaigonOS is acceptable.
- Check the plan against the official criteria document.

### Next step
- Create the wireframes in Figma (issue 4).
