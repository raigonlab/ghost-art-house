# Progress Log

## 2026-12-08

### Done
- Project board, 7 milestones, MoSCoW labels and 6 issues created on GitHub.
- Scope closed (issue 1).
- Initial README.

### Decisions
1. The buyer receives the physical artwork and a purchase page with a certificate section. No download or PDF.
2. The winner has 48 hours to pay; after that the artist can auction the artwork again.
3. One account for everyone; whoever wants to sell activates an `ArtistProfile`.
4. The admin approves each artwork before auction (`status` and `rejection_reason`); if edited, it goes back to `Pending`.
5. No automatic payouts to the artist; the artwork is shown as `Sold`.
6. Django's built-in login. Password recovery by email is a `could-have`.
7. Stripe Payment Element on our page, with a webhook.

Target: Distinction.

### Open
- Confirm the AI policy with the mentor before starting the code.
- Check the plan against the official criteria document.

### Next step
- Write the user stories (issue 2).
