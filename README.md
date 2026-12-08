# Ghost Art House

Ghost Art House is an online auction house where emerging artists sell their original artworks directly to collectors, without a gallery in between.

This is my Milestone Project 4 for the Code Institute Full Stack course. The project is currently in the planning stage.

- [Project board](https://github.com/users/raigonlab/projects/9)
- [Milestones](https://github.com/raigonlab/ghost-art-house/milestones)

## Target Audience

- **Emerging artists** who want to sell their work without depending on a gallery.
- **Collectors and buyers** who want to discover and bid on original artworks.
- **The administrator**, who curates the artworks shown on the site.

## How It Works

1. An artist submits an artwork.
2. The administrator approves or rejects it.
3. The artist puts the approved artwork up for auction.
4. Registered users place bids until the auction ends.
5. The highest bidder has 48 hours to pay.
6. Once the payment is confirmed, the buyer unlocks the purchase page.

## Scope

### Planned Features

- **One account for everyone:** any registered user can bid, and can activate an artist profile in order to sell.
- **Artwork management:** artists can create, view, edit and delete their own artworks. An artwork that has received bids can no longer be edited or deleted.
- **Curation:** every artwork needs approval before it can be auctioned. An approved artwork that is edited goes back to review.
- **Auctions and bidding:** all bids are validated on the server, and artists cannot bid on their own artworks.
- **Payment:** the winner pays on the site through the Stripe Payment Element, in test mode.
- **Purchase page:** after paying, the buyer sees the order and shipping details and a certificate of authenticity section.

### Out of Scope

| Feature | Reason |
| --- | --- |
| Automatic payouts to artists | Would require every artist to set up a Stripe account. Possible future improvement. |
| High-resolution downloads | The buyer receives the physical artwork. |
| PDF certificates | The purchase page already shows the certificate and can be printed from the browser. |
| Offering an unpaid artwork to the second-highest bidder | The artist can relist the artwork instead. |

## Planned Technologies

- Python and Django
- PostgreSQL, hosted on Neon
- HTML, CSS, Bootstrap 5 and JavaScript
- Stripe, in test mode
- Cloudinary for artwork images
- Render for deployment
- Git and GitHub

## AI Usage

This project is developed with Claude, an AI assistant by Anthropic.

- **My work:** the idea and strategy, the UX and interface design, the architecture and business decisions, the review of every block of code and the manual testing.
- **Claude's work:** proposing and explaining technical options, helping to plan the project and set up the project board, drafting this README, and generating the code under my direction. No code has been written yet.
