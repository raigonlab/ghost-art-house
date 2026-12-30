# Ghost Art House

![Ghost Art House on a desktop, a tablet and a phone](documentation/screenshots/responsive.jpg)

Ghost Art House is an online auction house where emerging artists sell their original artworks directly to collectors, without a gallery in between.

This is my Milestone Project 4 for the Code Institute Full Stack course, built from December 2026 to January 2027.

- [Live site](https://ghost-art-house.onrender.com)
- [Project board](https://github.com/users/raigonlab/projects/9)
- [Milestones](https://github.com/raigonlab/ghost-art-house/milestones)

## For the Assessor

Everything can be tried at once on the [live site](https://ghost-art-house.onrender.com), without waiting for an auction to end. The demo accounts share the password `ghost-demo-2027`; the first visit after a quiet period can take about a minute.

1. **Pay for a won auction:** log in as `collector-a`. The notice at the top says Hook is waiting for payment; select **Pay now**, choose a frame or not, check the prefilled address and pay with Stripe's test card `4242 4242 4242 4242`, any future date and any CVC. The purchase page and its certificate open once Stripe confirms. The payment deadline renews itself, and within the hour after a payment Hook waits again, so the payment can be tried at any time.
2. **Bid:** log in as `collector-b`, open any live auction, enter more than the current bid and confirm it.
3. **Sell:** log in as `rai`. Under **My artworks**, submit, edit and delete a work; works with bids are locked. The `curator` admin account, whose password comes with the submission, approves works in the admin panel.

More accounts and what each one shows are in [Demo Accounts](#demo-accounts).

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

## Market Research

| Platform | What it shares with Ghost Art House | How Ghost Art House differs |
| --- | --- | --- |
| [Catawiki](https://www.catawiki.com/en/pages/p/sellart) | Artists can sell at auction, with expert review | Dedicated to art by emerging artists, rather than many kinds of objects |
| [Artbid](https://www.broadsheet.com.au/national/art-and-design/article/join-artbids-first-online-auction-and-get-your-hands-exclusive-local-artworks) | Auctions of works by emerging artists | Artists open their own auctions, presented as an exhibition |
| [Saatchi Art](https://www.saatchiart.com/whysell) | Artists sell online without a physical gallery | Built around auctions, rather than an online gallery |

Curated auctions are not new. What sets Ghost Art House apart is the combination: emerging artists only, a small and carefully chosen selection, and the experience of an exhibition.

## UX: The Five Planes

The design followed the five planes of user experience, from the abstract to the visible. Each plane points to the section that holds its detail.

1. **Strategy: why the site exists.** Emerging artists lack a place to sell originals without a gallery taking a large share; collectors want to discover new work and trust what they buy. The house answers both with curated auctions and a 5% commission, never more, and no buyer's fee. See [Target Audience](#target-audience) and [Market Research](#market-research).
2. **Scope: what it does, and what it does not.** The core flow is submit, curate, bid, win and pay for one specific work, with no shopping cart. User stories were ranked with MoSCoW, and the stories set aside are listed with their reasons. See [Scope](#scope) and [User Stories](#user-stories).
3. **Structure: how the parts fit together.** Five apps, one per natural part of the domain (home, accounts, artworks, auctions, checkout), and one account for everyone: anyone can bid, and an artist profile is added to sell. The menu offers the same few ways in on every page: search, Auctions, Sell, the account and the theme. See [How It Works](#how-it-works) and [Data Schema](#data-schema).
4. **Skeleton: where things sit on the page.** Wireframes for phone, tablet and desktop fixed the order of the content before any styling: what a buyer needs to decide (image, title, price, time left, size, shipping) is always visible, and the rest opens on request. See [Wireframes](#wireframes).
5. **Surface: how it looks and feels.** An almost empty interface where colour comes from the art: a dark or light wall, thin frames, two type voices (content and data), and the same few components on every page. See [Design Concept](#design-concept).

## Design Concept

The interface is deliberately simple and almost empty, so that the art takes centre stage.

- **The story:** the home page opens like a short film in three full-screen steps, each with one sentence: made (the artist at work in the studio), finished (the hand finishing with a brush) and on your wall (a large work in a calm, sunlit living room). The first screen also says plainly what the site is: "Original art, sold at auction." As the visitor scrolls, each photo melts into the next, the two briefly overlapping, and as the story ends one soft band of sunlight crosses the last photo once, a quiet close instead of a celebration; and three fine segments over the bar fill in turn, so the visitor knows there are three pictures and how far through they are; nothing moves unless they scroll, and with reduced motion or without JavaScript the steps simply stand one under the other. The ways in ("Explore the works", "How it works", "Artists: sell your work") stay at the bottom of the screen throughout, with the real work on sale whose auction ends first ("Ending first: Cairn by Rai · €180 · 10 hours left"), labelled so it is not taken for the work in the photos.
- **The collection on a dark wall:** after the story, the home page becomes a dark graphite room. One broad shaft of light crosses it from left to right as the visitor scrolls, under a fine grain that keeps the light free of bands; it moves only with the scroll, and stays still with reduced motion. Light falls through leaves on the wall and drifts a little with the scroll: moonlight on the dark wall in Black, sun on the pale wall in White. The light's colour follows the visitor's own clock, cool in the morning, warm in the afternoon and amber in the evening; it is set once when the page opens, so nothing changes while the visitor reads, and the visitor's choice of theme is never overridden. The collection opens with the title "Live auctions", which says at once that the works can be bid on, and a count ("18 works open for bids"); How it works (approved by a curator, 48 hours to pay, no buyer's fee) folds away under it and opens on request, so the wall is not crowded with words.
- **Drift:** up to 24 artworks in thin, half-transparent frames, like paintings hung by hand. The arrangement looks free but follows an invisible grid: four places that alternate left and right, gathered towards the centre with wide air between them, so a row never holds three works. It never moves. Only works that can still be bought hang here.
- **One left edge:** the logo, the story's words and the collection's title all start at the same distance from the window's edge; only the artworks gather towards the centre.
- **Drift or Grid on the auctions page (decided 30 December, [V7](https://github.com/raigonlab/ghost-art-house/issues/13)):** the auctions hang on the Drift, like Live auctions on the home page, so the list feels like a wall. Beside Filter, one pill switches to the Grid, to compare prices and times; the chosen side is filled, and with JavaScript the fill slides across before the page changes (never with reduced motion). The choice is kept in a cookie and survives the search and filters. Both layouts come from shared pieces: each Drift work from one include used by the home page too.
- **Grid:** the Grid is evenly spaced, every work in the same thin 4:5 frame, so that artworks are easy to compare; the whole image waits on the artwork page. Never more than four works in a row, gathered towards the centre with wide wall on both sides, while the titles keep the page's left edge. It hangs in the same room as the home page, with the light kept low, so many works side by side stay the brightest thing on the page.
- **Recently sold:** under the wall, the last four sold works in one row of equal places, each as its own image, with its title, "Sold" and the final price. Visitors see that works here find buyers, while the wall above shows only what is still for sale. The image is decorative for screen readers, since the caption says it in words. An earlier version turned sold works into a scatter of particles on the wall; it was dropped because it hid the work and read as filler among the works on sale.
- **How it works:** a quiet button beside the collection's title opens three numbered steps: curated originals, the highest bid wins, from the studio to you.
- **A menu that stays:** the menu stays at the top while the page scrolls. On the home page it is white on a steady, nearly solid dark band, in both themes, so it reads over the bright room photo and the pale wall alike. It is not blurred: a blur samples the photo beyond the band, and a bright window leaked under it as a pale halo. On every other page it is a calm band in the theme's own colour (light in White, dark in Black), with no line: the band's own tone parts it from the page.
- **A calm phone:** on a phone the menu button is two fine lines, with no box, that turn into a cross while the menu is open; the open menu's words are larger and wide apart. The story's bar keeps only two ways in, Live auctions and Sell your work, and the words always stand above it, however the bar wraps. The Drift becomes a zigzag, drawn first on paper: one work at a time, left then right, each under half the width with a wide corridor of wall between, so each work has its own moment; captions keep to two lines, the title and then the price with the time left, set a touch smaller so they share one line inside the work's width; the artist is named on the work's own page. The story moves one picture per swipe, forward or back, through CSS scroll snap: the browser does the moving, so nothing holds the visitor's scroll. Log in and Create an account are the form alone on a phone: no card and no photo, so the fields and the button fill the first screen, in the theme's own colours.
- **The door:** Log in and Create an account open on one card over the wall: a photo from the story, framed in the card with one sentence ("Every work here was made by hand."), beside the form on light paper. The other door is offered first ("New here? Create an account"), and one dark button closes the form. The card keeps one size from one door to the other, so only the words and the form change. On a phone the form stands alone (see A calm phone).
- **The same card for every action:** Become an artist opens on the door's card with the studio photo; confirming a bid, starting an auction, deleting a work, both checkout steps, the purchase and the sale use the same card with the work itself, whole in its thin frame, in place of the photo. The paper is light in both themes, so the forms read the same everywhere, and Stripe's card fields take their light look on it. The certificate of authenticity is a second sheet under the purchase, and the artwork form and the error pages lie on the same paper. Messages are quiet notes with a fine line instead of coloured blocks; they float just under the menu on a translucent ground in the theme's tone, so the page never moves. Good news leaves after ten seconds (the time pauses while the pointer or the keyboard focus is on it), while warnings and errors stay until closed, so no one loses what needs fixing.
- **A quieter secondary voice in White:** labels, notes and lines step back in a warm grey that still reads at 4.5:1 under the evening leaves, while titles and values stay firm; the keyboard focus is a fine line, still visible. The menu band has no line above or below it.
- **One set of components for every page:** pages are built from the same few parts instead of styles of their own, so the site reads as one place and a new page needs no new design. A *section head* is a large title over a small count in the data voice ("18 works open for bids"), closed by a fine rule. A *round button* on the title's line opens a layer of short answers, like a FAQ in place ("How it works", "FAQ"). *Numbered steps* (01, 02, 03…) stand side by side, parted by fine rules. Every work sits in a *thin frame* of 2.5 px, light in Black and dark grey in White. A *circle* is kept for people (an artist's portrait); a work shown as a work always keeps its rectangle. And *the room*, its light and leaves, lies behind the pages that hang works.
- **Neutral interface:** colour comes from the art.
- **Black or White:** the visitor chooses the theme from a half-filled circle in the menu (◐, the common sign for light and dark), shown as Dark (Black) and Light (White), for the whole site; on a phone it is a Theme item in the open menu. It left the footer, where two bare words did not say they change the site. Black is the default, so the art glows on a dark ground. In White, the home page becomes the same room by day, and the frames turn dark grey so each work keeps its edge. The choice is kept in a cookie and the server draws every page in it, so the page never flashes the wrong colours, and the switch works without JavaScript. Every colour is a variable that changes with the theme, and both themes keep text at WCAG AA contrast or better.
- **Two type voices, one rule for every page:** the content (titles, names, descriptions) speaks in [Geist](https://fonts.google.com/specimen/Geist); the data (prices, times, statuses, menu, labels and buttons) in Geist Mono, small and upper case. A caption keeps to two lines, "Title by Artist" (titles never in italics, so every caption follows one rule), then "€950 · 3 days left", and the two voices never compete with each other or with the art. Upper case has no letters that drop below the line, so the data stays legible when small.
- **Clear where it matters:** price and time left are always visible, and bidding and payment pages are plain and predictable.
- **The full cost before bidding:** the artwork page shows the size, whether it is signed, the shipping price and where it ships from, and states that there is no buyer's fee.
- **No false urgency:** time left reads as calm text ("4 days left · ends Mon 14 Dec, 20:01"), with no ticking countdown.
- **Pictures sized for their place:** artists upload their full-size files, but each page asks Cloudinary for a copy only as large as it needs (800 px in lists, 1600 px on the artwork page, 2400 px enlarged), in the lightest format the browser accepts and laid on white, so the site stays fast and a transparent drawing reads on paper, as the artist made it.
- **One block to bid:** on the artwork page, the price, the time left and the bid stand together on a quiet surface, with one large "Place a bid" button and the reassurance "You confirm it before it counts". The facts a buyer decides on (size, signature, shipping, fees) follow as labelled pairs.
- **About the artist:** "by Rai (i)" opens a short card: the artist's words, how many works they show here and how many have sold (real counts), that every work is approved by the house's team of curators, and a link to all their works.
- **More by the artist and Similar works:** under the artwork, up to four more works on sale by the same artist, then up to four by other artists that share its style or mood, from the tags each work carries.
- **Information in layers:** what is needed to decide is always visible; the full description and the technical, shipping and framing details open on request, with native `details` elements that work by keyboard and without JavaScript.

### Inspiration

[Nothing](https://ch.nothing.tech/products/ear-a?colour=White) inspired the use of empty space and scattered objects. My previous project, [RaigonOS](https://github.com/raigonlab/raigonos), also presents art in two layouts, one of them moving. Ghost Art House has a different purpose and is designed and built from scratch.

## Scope

### Main Features

- **One account for everyone:** any registered user can bid, and can activate an artist profile in order to sell.
- **Artwork management:** artists can create, view, edit and delete their own artworks. An artwork that has received bids can no longer be edited or deleted.
- **Curation:** every artwork needs approval before it can be auctioned. An approved artwork that is edited goes back to review.
- **Auctions and bidding:** all bids are validated on the server, and artists cannot bid on their own artworks.
- **Optional framing:** artists can offer framing at a fixed price, with extra production time. Bids are always for the unframed artwork, and the buyer chooses at checkout.
- **Two layouts:** the home page and the auctions page hang on the Drift; the auctions page can switch to a Grid, and My artworks and the artist pages use the Grid.
- **Search and filters:** the auctions page finds works by words and narrows them by style, colour, mood and shape (vertical, horizontal or square).
- **Payment:** the winner pays on the site through the Stripe Payment Element, in test mode.
- **Purchase page:** after paying, the buyer sees the order and shipping details and a certificate of authenticity section.

### Out of Scope

| Feature | Reason |
| --- | --- |
| Automatic payouts to artists | Would require every artist to set up a Stripe account. Possible future improvement. |
| High-resolution downloads | The buyer receives the physical artwork. |
| PDF certificates | The purchase page already shows the certificate and can be printed from the browser. |
| Offering an unpaid artwork to the second-highest bidder | The artist can relist the artwork instead. |
| A "View on a wall" preview, showing the artwork at scale in a room | Would need a drawn room and scale for every size. Possible future improvement, on the artwork page rather than on hover, which phones do not have. |
| A contact form | An email link in the footer and on the privacy page reaches the house without a new model or an email service. A form, saved to the database and read in the admin panel, is a possible future improvement; it would not ask a logged-in user for their email again. |
| Buy Now ([A9](https://github.com/raigonlab/ghost-art-house/issues/24), [B11](https://github.com/raigonlab/ghost-art-house/issues/35)) | A second way to buy, needing the same locking as bids. Set aside to focus on the core flow. Possible future improvement. |
| Cancelling an auction in the admin panel ([D2](https://github.com/raigonlab/ghost-art-house/issues/37)) | Deactivating the artist's account already removes their auctions from public view. |
| A live countdown in the last 24 hours | Calm text that states the end time is clear on its own, and avoids announcing every second to screen readers. |
| Watchlist ([B9](https://github.com/raigonlab/ghost-art-house/issues/33)) | A "Could have" story, set aside so that time goes to the core flow: bidding, closing and payment. Possible future improvement. |
| Password reset by email ([B10](https://github.com/raigonlab/ghost-art-house/issues/34)) | A "Could have" story that needs an email service, a new external dependency. The administrator can reset a password in the admin panel instead. Possible future improvement. |

### Known Limitations

- **Changing the frame while a payment is being confirmed.** Stripe takes a few seconds to confirm a payment. If, in those seconds, the buyer goes back and changes the framing choice, the order's total no longer matches what Stripe charged, so the order is not marked as paid. The amount check is deliberate: it stops an order from being marked paid for the wrong amount. The case is rare, and the administrator can see both the order and the payment. A future improvement would lock the choice as soon as the payment starts.

### Future Ideas

- **A choice of plans for artists:** a fixed yearly fee as an alternative to the 5% commission. It needs the artist to be charged, a subscription with renewals, so the one simple rule comes first.
- **Live Art ([#46](https://github.com/raigonlab/ghost-art-house/issues/46)):** collectors watch an artist paint a work live and bid on it while it takes shape; the auction closes when the artist finishes. It would need live video, a server that stays on and real-time bids, so it waits until after this project.
- **Verified artists:** a mark beside an artist's name once the house has checked who they are. The house curates each work but does not yet check identities, so showing the mark now would be a false claim.
- **An artist's track record:** a count such as "50 works sold" beside the name. It waits until there are real sales to show, so it never reads as empty or invented.
- **The curator team ([#47](https://github.com/raigonlab/ghost-art-house/issues/47)):** curators with a name and a portrait, each approval signed by its curator, and a short "Our curators" page. Today one administrator approves every work.
- **An artist's collections ([#68](https://github.com/raigonlab/ghost-art-house/issues/68)):** an artist groups their works into series, such as charcoal drawings and works in colour, so buyers see each body of work together, like the walls of an exhibition.
- **A quiet sign for auctions ending today ([#69](https://github.com/raigonlab/ghost-art-house/issues/69)):** "Ends today · 20:01" in the caption in place of "1 day left", perhaps with a small dot in the theme's ink; never a colour of its own, a blink or a countdown.
- **Sign in with Google or Apple:** quicker sign-in. It needs a new package, keys from each provider and its own tests, so the house's own accounts come first.

## User Stories

Each story links to its GitHub issue, which holds the acceptance criteria. Priorities follow the MoSCoW method.

### Visitor

| ID | User story | Priority |
| --- | --- | --- |
| [V1](https://github.com/raigonlab/ghost-art-house/issues/7) | As a visitor, I want to understand what the site offers on the home page, so that I can decide whether to explore it. | Must have |
| [V2](https://github.com/raigonlab/ghost-art-house/issues/8) | As a visitor, I want to browse current auctions, so that I can discover artworks. | Must have |
| [V3](https://github.com/raigonlab/ghost-art-house/issues/9) | As a visitor, I want to view an artwork's price, bids and time left, so that I can decide whether to bid. | Must have |
| [V4](https://github.com/raigonlab/ghost-art-house/issues/10) | As a visitor, I want to create an account, so that I can bid or sell. | Must have |
| [V5](https://github.com/raigonlab/ghost-art-house/issues/11) | As a visitor, I want to view an artist's profile, so that I can learn who made the work. | Should have |
| [V6](https://github.com/raigonlab/ghost-art-house/issues/12) | As a visitor, I want to search and filter auctions, so that I can find what I like faster. | Should have |
| [V7](https://github.com/raigonlab/ghost-art-house/issues/13) | As a visitor, I want to switch between two gallery layouts, so that I can explore art my own way. | Must have |
| [V8](https://github.com/raigonlab/ghost-art-house/issues/14) | As a visitor, I want to view an artwork enlarged, so that I can appreciate its details. | Should have |
| [V9](https://github.com/raigonlab/ghost-art-house/issues/15) | As a visitor, I want to use the site with a keyboard or screen reader, so that I can take part regardless of ability. | Must have |

### Artist

| ID | User story | Priority |
| --- | --- | --- |
| [A1](https://github.com/raigonlab/ghost-art-house/issues/16) | As an artist, I want to activate and edit my artist profile, so that buyers can get to know me. | Must have |
| [A2](https://github.com/raigonlab/ghost-art-house/issues/17) | As an artist, I want to submit an artwork with photo and details, so that it can be reviewed for auction. | Must have |
| [A3](https://github.com/raigonlab/ghost-art-house/issues/18) | As an artist, I want to edit or delete an artwork that has no bids, so that I can correct mistakes. | Must have |
| [A4](https://github.com/raigonlab/ghost-art-house/issues/19) | As an artist, I want to see whether my artwork was approved or rejected, and why, so that I know what to do next. | Must have |
| [A5](https://github.com/raigonlab/ghost-art-house/issues/20) | As an artist, I want to start an auction with a starting price and end time, so that I can sell my artwork. | Must have |
| [A6](https://github.com/raigonlab/ghost-art-house/issues/21) | As an artist, I want to see the results of my auctions, so that I know what sold and for how much. | Must have (merged into B4) |
| [A7](https://github.com/raigonlab/ghost-art-house/issues/22) | As an artist, I want to see the buyer's shipping details once they have paid, so that I can send the artwork. | Must have |
| [A8](https://github.com/raigonlab/ghost-art-house/issues/23) | As an artist, I want to relist an artwork that was not sold or paid for, so that I get another chance to sell it. | Should have (merged into B5) |
| [A9](https://github.com/raigonlab/ghost-art-house/issues/24) | As an artist, I want to set an optional Buy Now price, so that I can sell immediately to someone willing to pay it. | Should have (out of scope) |
| [A10](https://github.com/raigonlab/ghost-art-house/issues/40) | As an artist, I want to offer optional framing with its own price and production time, so that buyers can receive a ready-to-hang artwork. | Should have |

### Buyer

| ID | User story | Priority |
| --- | --- | --- |
| [B1](https://github.com/raigonlab/ghost-art-house/issues/25) | As a buyer, I want to log in and out securely, so that only I can use my account. | Must have |
| [B2](https://github.com/raigonlab/ghost-art-house/issues/26) | As a buyer, I want to place a bid and confirm it before it counts, so that I don't commit by mistake. | Must have |
| [B3](https://github.com/raigonlab/ghost-art-house/issues/27) | As a buyer, I want to know at once whether my bid was accepted, and why not, so that I can react in time. | Must have (merged into B2) |
| [B4](https://github.com/raigonlab/ghost-art-house/issues/28) | As a buyer, I want to see all my bids and whether I'm winning, so that I can decide whether to bid again. | Must have |
| [B5](https://github.com/raigonlab/ghost-art-house/issues/29) | As a buyer, I want to see clearly that I won and my payment deadline, so that I don't lose the artwork. | Must have |
| [B6](https://github.com/raigonlab/ghost-art-house/issues/30) | As a buyer, I want to enter my shipping address and pay on the site, so that I can complete my purchase. | Must have |
| [B7](https://github.com/raigonlab/ghost-art-house/issues/31) | As a buyer, I want to see why a payment failed and try again, so that I don't lose the artwork over a card error. | Must have (merged into B6) |
| [B8](https://github.com/raigonlab/ghost-art-house/issues/32) | As a buyer, I want to access my purchase page after paying, so that I have my order details and certificate. | Must have |
| [B9](https://github.com/raigonlab/ghost-art-house/issues/33) | As a buyer, I want to save auctions to a watchlist, so that I can follow them easily. | Could have (out of scope) |
| [B10](https://github.com/raigonlab/ghost-art-house/issues/34) | As a buyer, I want to reset my password by email, so that I can recover my account. | Could have (out of scope) |
| [B11](https://github.com/raigonlab/ghost-art-house/issues/35) | As a buyer, I want to buy an artwork immediately at its Buy Now price, so that I don't have to wait for the auction to end. | Should have (out of scope) |
| [B12](https://github.com/raigonlab/ghost-art-house/issues/41) | As a buyer, I want to choose framed or unframed at checkout and see the total and dispatch time, so that I can decide what suits me. | Should have |

### Administrator

| ID | User story | Priority |
| --- | --- | --- |
| [D1](https://github.com/raigonlab/ghost-art-house/issues/36) | As an administrator, I want to approve or reject submitted artworks with a reason, so that only suitable work goes to auction. | Must have |
| [D2](https://github.com/raigonlab/ghost-art-house/issues/37) | As an administrator, I want to cancel an auction that breaks the rules, so that buyers are protected. | Should have (out of scope) |
| [D3](https://github.com/raigonlab/ghost-art-house/issues/38) | As an administrator, I want to view all orders and their payment status, so that I can help with any problems. | Must have |
| [D4](https://github.com/raigonlab/ghost-art-house/issues/39) | As an administrator, I want to deactivate an abusive account, so that the platform stays safe. | Should have |

## Wireframes

Low-fidelity wireframes define the order, size and spacing of the content before any visual styling. These were first drafted with Claude from my brief and hand sketches, then adjusted by me in Figma (see AI Usage). They fixed the first layout; the design then grew during the build, and [Design Concept](#design-concept) records each change with its reason, such as the auctions moving from the Grid to the Drift.

### First sketches, by hand

The design began in my notebook: the home page's story in three steps ("History 3×"), the auctions as a room of works hung freely (the Drift), with a button beside Filter to change the view, the same auctions in a grid, and the login card with a picture beside the form.

![My hand-drawn sketches: Home, Auction room, Auction grid and Log in](documentation/wireframes/sketches/home-auctions-login.jpg)

### Artwork

| Mobile | Tablet | Desktop |
| --- | --- | --- |
| ![Artwork on mobile](documentation/wireframes/mobile/01-artwork.svg) | ![Artwork on tablet](documentation/wireframes/tablet/01-artwork.svg) | ![Artwork on desktop](documentation/wireframes/desktop/01-artwork.svg) |

The wireframe kept the bid panel fixed at the bottom on mobile while scrolling. The built page keeps the bid block in the page's flow, under the work's images and title, so nothing covers the art:

![Artwork on mobile, scrolled](documentation/wireframes/mobile/02-artwork-scrolled.svg)

### Home (Drift)

| Mobile | Tablet | Desktop |
| --- | --- | --- |
| ![Home (Drift) on mobile](documentation/wireframes/mobile/03-home-drift.svg) | ![Home (Drift) on tablet](documentation/wireframes/tablet/02-home-drift.svg) | ![Home (Drift) on desktop](documentation/wireframes/desktop/02-home-drift.svg) |

### Auctions (Grid)

| Mobile | Tablet | Desktop |
| --- | --- | --- |
| ![Auctions (Grid) on mobile](documentation/wireframes/mobile/04-auctions-grid.svg) | ![Auctions (Grid) on tablet](documentation/wireframes/tablet/03-auctions-grid.svg) | ![Auctions (Grid) on desktop](documentation/wireframes/desktop/03-auctions-grid.svg) |

### Checkout

| Mobile | Tablet | Desktop |
| --- | --- | --- |
| ![Checkout on mobile](documentation/wireframes/mobile/05-checkout.svg) | ![Checkout on tablet](documentation/wireframes/tablet/04-checkout.svg) | ![Checkout on desktop](documentation/wireframes/desktop/04-checkout.svg) |

### Account

| Mobile | Tablet | Desktop |
| --- | --- | --- |
| ![Account on mobile](documentation/wireframes/mobile/06-account.svg) | ![Account on tablet](documentation/wireframes/tablet/05-account.svg) | ![Account on desktop](documentation/wireframes/desktop/05-account.svg) |

## Data Schema

The project uses Django's built-in `User` model and five custom models. The tables below describe the schema as built.

```mermaid
erDiagram
    USER ||--o| ARTIST_PROFILE : activates
    ARTIST_PROFILE ||--o{ ARTWORK : creates
    ARTWORK ||--o{ AUCTION : "is offered in"
    AUCTION ||--o{ BID : receives
    USER ||--o{ BID : places
    AUCTION ||--o| ORDER : "results in"
    USER ||--o{ ORDER : buys

    ARTIST_PROFILE {
        int id PK
        int user_id FK
        string display_name
        text bio
        image portrait
    }
    ARTWORK {
        int id PK
        int artist_id FK
        string title
        text description
        string medium
        int height_cm
        int width_cm
        int depth_cm
        bool signed
        int year
        image image
        image room_image
        string alt_text
        string style
        string colour
        string mood
        string status
        text rejection_reason
        decimal shipping_price
        string ships_from
        int dispatch_days
        decimal framing_price
        int framing_days
        datetime created_at
    }
    AUCTION {
        int id PK
        int artwork_id FK
        decimal starting_price
        datetime starts_at
        datetime ends_at
        string status
    }
    BID {
        int id PK
        int auction_id FK
        int bidder_id FK
        decimal amount
        datetime created_at
    }
    ORDER {
        int id PK
        int auction_id FK
        int buyer_id FK
        decimal amount
        decimal shipping_price
        string status
        boolean framed
        decimal framing_price
        int dispatch_days
        datetime payment_due_at
        datetime paid_at
        string shipping_details
        string stripe_payment_intent_id
    }
```

### ArtistProfile

| Field | Type | Notes |
| --- | --- | --- |
| `user` | OneToOneField to `User` | Protected from deletion |
| `display_name` | CharField | Name shown to buyers |
| `bio` | TextField | Optional |
| `portrait` | ImageField | Optional; JPG, PNG or WebP up to 10 MB, stored on Cloudinary |

### Artwork

| Field | Type | Notes |
| --- | --- | --- |
| `artist` | ForeignKey to `ArtistProfile` | Protected from deletion |
| `title`, `medium` | CharField | |
| `height_cm`, `width_cm`, `depth_cm` | PositiveSmallIntegerField | Whole centimetres, at least 1; depth is optional for works on paper. Numbers give the gallery each artwork's real proportions |
| `signed` | BooleanField | Whether the artist signed the work, a sign of authenticity for buyers |
| `shipping_price` | DecimalField | Fixed by the artist, zero for free shipping, never negative; shown before bidding |
| `ships_from` | CharField | The country the artwork is sent from |
| `description` | TextField | |
| `year` | PositiveIntegerField | Validated range |
| `image` | Image | Stored on Cloudinary |
| `room_image` | Image | Optional photo of the artwork in a room, shown on its page and in the home page's story |
| `alt_text` | CharField | Describes the image for screen readers |
| `style`, `colour`, `mood` | CharField (choices) | Fixed lists for the auctions' filters; required in the artist's form, blank allowed in the database for older artworks; the curator can correct them |
| `status` | CharField (choices) | Pending, Approved or Rejected |
| `rejection_reason` | TextField | Required when rejected |
| `dispatch_days` | PositiveIntegerField | Days to dispatch the unframed artwork after payment |
| `framing_price`, `framing_days` | DecimalField, PositiveIntegerField | Optional; the price and extra production days for framing, set together |
| `created_at` | DateTimeField | Set on submission; the artist's list shows the newest first |

### Auction

| Field | Type | Notes |
| --- | --- | --- |
| `artwork` | ForeignKey to `Artwork` | Protected from deletion. Only approved artworks; an artwork can be relisted, but the database allows only one live auction at a time |
| `starting_price` | DecimalField | At least €1 |
| `starts_at` | DateTimeField | Set automatically when the auction starts |
| `ends_at` | DateTimeField | Set by the server from the duration the artist chooses (3, 5, 7, 10 or 14 days) |
| `status` | CharField (choices) | Live, Ended or Cancelled |

### Bid

| Field | Type | Notes |
| --- | --- | --- |
| `auction` | ForeignKey to `Auction` | Protected: an auction with bids cannot be deleted |
| `bidder` | ForeignKey to `User` | Protected from deletion |
| `amount` | DecimalField | Unique within each auction. At least the starting price, then at least €1 above the current bid; checked on the server while the auction is locked |
| `created_at` | DateTimeField | Set automatically |

### Order

| Field | Type | Notes |
| --- | --- | --- |
| `auction` | OneToOneField to `Auction` | Protected from deletion |
| `buyer` | ForeignKey to `User` | Protected from deletion |
| `amount` | DecimalField | The winning bid, fixed when the order is created |
| `framed` | BooleanField | The buyer's choice at checkout; only possible when the artist offers a frame |
| `framing_price` | DecimalField | Copied from the artwork, zero when unframed; added to the amount |
| `shipping_price` | DecimalField | Copied from the artwork when the order is created; added to the amount |
| `dispatch_days` | PositiveSmallIntegerField | Working days to dispatch after payment: the artwork's own, plus the frame's extra days when framed |
| `status` | CharField (choices) | Awaiting payment, Paid or Expired |
| `payment_due_at` | DateTimeField | 48 hours after the auction ends |
| `paid_at` | DateTimeField | Empty until Stripe confirms the payment |
| Shipping details | Several fields | Name and address, completed at checkout |
| `stripe_payment_intent_id` | CharField | Unique, links the order to its Stripe payment |

### Design Decisions

- **Prices and dates belong to the auction, not the artwork,** so the same artwork can be relisted on different terms.
- **The winner is stored only in the order,** which is created when an auction ends with bids. This avoids duplicated data.
- **The order keeps its own amount** because it acts as a receipt, which must never change.
- **Framing is not part of the bid,** so that all bids are for the same thing and can be compared. The order copies the chosen option and its price.
- **Money uses decimal fields,** because floating-point numbers cannot represent every amount exactly.
- **Bids and orders are protected from deletion,** which keeps the auction history trustworthy.
- **Auctions close when a page is requested,** because free hosting runs no background tasks. A small middleware asks the models, on every request, to close auctions past their end (creating the winner's order under a database lock) and to expire orders unpaid after 48 hours. The query is cheap: it looks only for live auctions already past their end.
- **Editing an artwork in a live auction without bids cancels that auction,** after a warning, because the artwork goes back to review.

## Features

### For everyone

- **Home page:** one artwork's story from the studio to the wall, then the collection on a dark wall, with How it works on request. Title, price and time left are always visible, never only on hover, and so is the artist on a larger screen; the artist's name leads to their portfolio.
- **Recently sold:** sold works gather under the wall with "Sold" and the final price. Visitors see that the art here finds buyers, and the wall shows only what is still available.
- **Auctions on the Drift or in a Grid:** every live auction with its image, current price and calm time left ("4 days left"); the artwork page adds the end ("4 days left · ends Sun 20:01").
- **Search and filters:** on the auctions page only, where the results are, so the header stays quiet. Words match the start of a word in the title, artist, medium or description ("rai" finds Rai, never "portrait"). Style, colour and mood come from fixed lists, so every work is described in the same words. Shape is worked out from each work's height and width, so it can never disagree with them. The filters fold behind one Filter button, so the works come first, and stay open while they narrow the list. The choices stay in the address, so a filtered list can be shared.
- **Artwork page:** what a buyer needs to decide is always visible (image, size, price, time left, shipping, total); the description and the technical, shipping and framing details open on request.
- **The artwork page in the room:** the work hangs in the same soft room as the lists, in the thin frame, beside a clear bid block; the whole image shows, never cropped.
- **Artist pages:** each artist's portrait in a circle, name, short bio and works on show, in the same Grid and room as the auctions, each caption saying where its sale stands (price and time left, sold, or not at auction).
- **For artists:** the page Sell leads visitors and buyers to. It opens on an empty room where a covered work waits on a plinth, like a ghost, with "This place is waiting for your work." It says why to sell here: a 5% commission, never more, the artist's own price, shipping and frame, payment within 48 hours, and curation. It then shows a sale in four numbered steps from the artist's side, always open, and under them a FAQ button that opens the terms as a plain list, one question per line, each opening its own answer (what it costs, who sets the price, what happens if the winner does not pay, who chooses the works), with no box and no numbers, so they never read as more steps, and proof from the real data: the works already sold, and the artists showing, each in a tile with where they ship from, how many works they have, a few words of their own and a circle with their portrait, or one of their works if they have none. The page lies in the same room as the home page, with its light and leaves. Artists who already have a profile go from Sell straight to submitting a work.
- **Clear errors:** custom 404 and 500 pages, each with a way back home.
- **Dark (Black) or Light (White):** a theme choice in the menu of every page, under a half-filled circle, remembered on the next visit. Stripe's card fields follow it.
- **Search from anywhere:** a magnifier in the menu, on every page, opens the auctions page with the search ready, the filters open and the cursor in the field. It reuses the one search the site has, so there is never a second box that looks for something else. Screen readers hear "Search auctions", and on a phone the word Search shows beside it.
- **The footer:** every page closes with the house in one line, one way to sell ("Sell your work"), the ways in by group (Explore, Account, House), a Contact link that opens an email to the house (create@raigonlab.com), and links to Instagram and YouTube that open in a new tab.
- **Privacy and cookies:** a short page that says what the house keeps, who sees a buyer's address (only the artist of that sale), that card details never reach the house, and the four cookies it sets (`sessionid`, `csrftoken`, `theme`, `view`). All four are needed for the site to work, so there is no cookie banner. It ends with the house's email, so visitors know whom to write to about their data.

### For buyers

- **Bidding with confirmation:** every bid is confirmed before it counts, and is checked on the server against the current price and end time.
- **Payment notice:** while a won artwork waits for payment, every page shows the deadline and a "Pay now" button.
- **Checkout:** the buyer chooses framing, gives a shipping address (prefilled with the last one) and pays with the Stripe Payment Element. No buyer's fee.
- **Purchase page:** the work beside the order and the shipping details, with the certificate of authenticity on a second sheet, open only to the buyer.
- **Account page:** every auction the buyer bid on, with its status (Winning, Outbid, Won, Lost) and a link to each purchase.

### For artists

- **Artist profile:** any account can start selling by adding a display name, a bio and a portrait.
- **My artworks:** the artist's works in the shared Grid, each with its review status in the caption and its actions (Start auction, Edit, Delete) under it, with Submit an artwork as the round button on the title's line.
- **Artwork management:** submit, edit and delete artworks, with size, signature, shipping, optional framing, and a style, colour and mood for the filters. An artwork with bids can no longer change.
- **Submitting a work:** the image is dropped in a folder of light paper, or chosen with a click or the keyboard, and a preview of the work appears at once. The details come in short groups, The work and Shipping; framing and a photo in a room fold away until needed, and open by themselves if they need correcting. The page ends with what happens next: the curator's decision, then the auction.
- **Approval notice:** when the curator approves a work, its artist sees it at the top of every page, with a link to start its auction; it stays until the auction starts. The site sends no email, so the news waits where the artist already is.
- **Auctions:** start an auction for an approved artwork, with a starting price and end time.
- **Sales:** see the result of each auction and, once paid, the buyer's shipping address and the earnings: the final price, the 5% commission, shipping, any frame, and what the artist receives.

### For the curator

- **Curation:** approve artworks, or reject them with a reason for the artist.
- **Read-only records:** bids and orders can be followed in the admin panel but never changed; accounts are deactivated, never deleted.

## Technologies Used

| Technology | Why it was chosen |
| --- | --- |
| Python 3.12 and Django 5.2 | A full-stack framework with built-in accounts, admin panel, forms and protection against common attacks. |
| PostgreSQL on Neon | A relational database fits the linked data (artworks, auctions, bids, orders) and supports row locking for simultaneous bids. |
| HTML, CSS, Bootstrap 5.3 and plain JavaScript | Django templates render the pages on the server; Bootstrap gives an accessible, responsive base that the custom CSS keeps quiet. |
| Stripe, in test mode | The Payment Element takes the card on our page, and the webhook confirms each payment. |
| Cloudinary | Stores the artwork images, since Render's disk is not kept between deploys. |
| WhiteNoise and Gunicorn | Serve the static files and run the site on Render. |
| Render | Free hosting that deploys `main` automatically. |
| Git, GitHub and GitHub Projects | Version control, issues for the user stories, and a board to track them. |

## Testing

The 573 automated tests (run with `python manage.py test`), the manual tests, user story verification, validators, Lighthouse and browser checks are documented in [TESTING.md](TESTING.md). The difficult bugs, with their problem and solution, are in its [Bugs](TESTING.md#bugs) section.

## Deployment

The site is live at [ghost-art-house.onrender.com](https://ghost-art-house.onrender.com). It uses free hosting, so the first visit after a quiet period can take about a minute.

### Environments

The same code runs in two separate environments, so testing never affects the live site.

| | Development | Production |
| --- | --- | --- |
| Runs on | Local computer | Render |
| Database | Neon `development` branch | Neon `production` branch |
| Secrets | `env.py`, excluded from Git | Render environment variables |
| Settings | `ghost_art_house.settings.development` | `ghost_art_house.settings.production` |
| `DEBUG` | Set in `env.py` | Always off |

### Database on Neon

1. Create a project on [Neon](https://neon.tech), in the region closest to the site.
2. Open the `production` branch, select **Connect** and turn off **Connection pooling**.
3. Copy the connection string, with the password visible. This is the production `DATABASE_URL`.
4. Create a child branch called `development`, with auto-delete set to **Never**, and copy its connection string in the same way for local use.

Neon was chosen because its free database does not expire.

### Live Site on Render

1. On [Render](https://render.com), select **New**, then **Web Service**, and connect the GitHub repository.
2. Choose Python 3, the `main` branch, the same region as the database and the free plan.
3. Set the build command:

   ```bash
   pip install -r requirements.txt && python manage.py collectstatic --noinput && python manage.py migrate && python manage.py seed_demo && python manage.py refresh_demo
   ```

   `seed_demo` fills the empty database with the demo data (see Demo Accounts below). It runs on every deploy, but only creates the data once: afterwards it says the data already exists and changes nothing.

   `refresh_demo` then gives the demo auctions new end dates, so the site never shows every auction over. Open auctions keep their bids and get a later end; demo artworks that ended unsold are auctioned again. Hook is always left waiting for `collector-a`'s payment, with a fresh 48 hours, so the payment can be tried at any time; once `collector-a` has paid for it, the demo purchase is removed and Hook waits again. Other paid sales, payments still within their 48 hours and other users' auctions are left as they are.

   A deploy is not enough on its own: the site may be assessed weeks after the last one, when every demo auction would be over and Hook's 48 hours long gone. Free hosting runs no scheduled tasks, so with `DEMO_AUTO_REFRESH` set to `True`, a visit does the work: at most once an hour, if Hook's payment has less than a day left, or `collector-a` has paid for it, the site runs `refresh_demo` itself. My mentor found the payment impossible to try, which led to this.

4. Set the start command:

   ```bash
   gunicorn ghost_art_house.wsgi:application
   ```

5. Add the environment variables:

   | Variable | Value |
   | --- | --- |
   | `SECRET_KEY` | Generated by Render |
   | `DATABASE_URL` | Connection string of the Neon `production` branch |
   | `DJANGO_SETTINGS_MODULE` | `ghost_art_house.settings.production` |
   | `ALLOWED_HOSTS` | Site address without `https://` |
   | `CSRF_TRUSTED_ORIGINS` | Site address with `https://` |
   | `CLOUDINARY_URL` | API environment variable from the Cloudinary dashboard |
   | `STRIPE_PUBLIC_KEY` | Publishable test key (`pk_test_…`) from the Stripe dashboard |
   | `STRIPE_SECRET_KEY` | Secret test key (`sk_test_…`) from the Stripe dashboard |
   | `STRIPE_WEBHOOK_SECRET` | Signing secret of the live site's webhook, see below |
   | `DEMO_PASSWORD` | Password of the demo artists and collectors, shared below |
   | `DEMO_ADMIN_PASSWORD` | Password of the `curator` admin account; different from `DEMO_PASSWORD`, strong, and never written in the repository |
   | `DEMO_AUTO_REFRESH` | `True` on the live site, so the demo renews itself between deploys (see below) |

6. Select **Deploy web service**. Render then publishes every push to `main`.

### Demo Accounts

The live site is filled with demo data by `python manage.py seed_demo`: two artists with their portraits, two collectors and twenty-five artworks, with auctions in every state. When artworks or portraits are added to the list later, `seed_demo` adds only the missing ones to an existing demo, and keeps a portrait an artist has already chosen. All demo accounts use the password `ghost-demo-2027`.

| Account | Role | What to try |
| --- | --- | --- |
| `rai` | Artist (Rai) | My artworks: a sold artwork, one waiting for curation, live auctions; the shipping details of the paid sale |
| `edna-lima` | Artist (Edna Lima) | Live auctions with and without bids; the paid sale of Heat and its shipping details |
| `collector-a` | Buyer | Won Hook and has 48 hours to pay: the "Pay now" notice, the framing choice and payment with the Stripe test card. Also bought Heat: its purchase page |
| `collector-b` | Buyer | Bought Pillar: the purchase page and certificate |

The `curator` admin account approves artworks in the admin panel. Its password is not published here, because the repository is public; it is sent to the assessor with the submission.

| Artwork | Artist | State |
| --- | --- | --- |
| Pillar | Rai | Sold and paid: under Recently sold |
| Heat | Edna Lima | Seeded as waiting for payment from `collector-a`, then paid in the live payment test: under Recently sold |
| Crossing, Green Eye, Violin in Blue, Eclipse, Delta | Rai, Edna Lima | Live, with bids |
| Cairn | Rai | Live, ending within a day |
| Hook | Rai | Auction ended, waiting for payment from `collector-a` |
| Blue Portrait, Calla Lilies | Edna Lima | Live, no bids yet |
| Standing, Arch, Blue Piano, Tide | Rai, Edna Lima | Live, with bids |
| Knot, Heron, Folded, Ring, Coil, Shield, Sensation, The Bow, Yellow Burst | Rai, Edna Lima | Live, no bids yet |
| Bust | Rai | Waiting for curation |

Until 21 December 2026 the demo sale was Knot. It moved to Pillar so that Knot, one of my favourite works, hangs as itself and not as a ghost. `refresh_demo` made the move once on the live site, removing only the demo sale, never a real one.

To pay, use Stripe's test card `4242 4242 4242 4242`, any future date and any CVC.

### Payments on Stripe

The site uses Stripe in test mode only, so no real money moves.

1. Create an account on [Stripe](https://stripe.com) and open a **sandbox** (test environment). A banner at the top of the dashboard confirms it.
2. In that sandbox, under **Developers**, then **API keys**, copy the publishable key (`pk_test_…`) and the secret key (`sk_test_…`) into Render.
3. In the same sandbox, under **Workbench**, then **Webhooks**, add a destination: a webhook endpoint with the address `https://ghost-art-house.onrender.com/checkout/webhook/` and the events `payment_intent.succeeded` and `payment_intent.payment_failed`.
4. Copy the destination's signing secret (`whsec_…`) into Render as `STRIPE_WEBHOOK_SECRET`.
5. Select **Send test events** on the destination's page. A delivery with status 200 confirms the signing secret.

The keys and the webhook must come from the **same** sandbox. Each Stripe environment keeps its own payments, so with keys from one and the webhook in another, a payment on the site would never reach the webhook, and the order would stay unpaid.

Only this signed notice from Stripe marks an order as paid. The buyer's return to the site only shows a message, because a browser can be closed or faked.

### Local Development

Python 3.12 and a Neon database are required.

1. Clone the repository and open its folder:

   ```bash
   git clone https://github.com/raigonlab/ghost-art-house.git
   cd ghost-art-house
   ```

2. Create a virtual environment and install the dependencies:

   ```bash
   python3.12 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

3. Copy the example secrets file, then fill in `SECRET_KEY`, `DATABASE_URL`, `CLOUDINARY_URL` and the two Stripe test keys in `env.py`:

   ```bash
   cp env.example.py env.py
   ```

4. Create the database tables and start the site:

   ```bash
   python manage.py migrate
   python manage.py runserver
   ```

5. Open `http://127.0.0.1:8000` in a browser.

6. To test payments locally, install the [Stripe CLI](https://docs.stripe.com/stripe-cli), log in with `stripe login`, then forward Stripe's notices to the local site:

   ```bash
   stripe listen --events payment_intent.succeeded,payment_intent.payment_failed --forward-to 127.0.0.1:8000/checkout/webhook/
   ```

   Copy the signing secret it prints into `env.py` as `STRIPE_WEBHOOK_SECRET` and keep the command running. Pay with Stripe's test card `4242 4242 4242 4242`, any future date and any CVC.

## Credits

### Code

- [Bootstrap 5.3](https://getbootstrap.com/docs/5.3/): layout, the collapsible navigation menu, alerts and form styling. Each use is marked with a comment linking to the documentation it came from.
- [Geist and Geist Mono](https://fonts.google.com/specimen/Geist) (SIL Open Font Licence), loaded from Google Fonts: the two type voices.
- [Bootstrap Icons](https://icons.getbootstrap.com/) (MIT licence): the Instagram and YouTube icons in the footer, copied as inline SVG, so no icon library is loaded.
- [Django documentation](https://docs.djangoproject.com/en/5.2/topics/auth/default/): the built-in authentication views used for logging in and out.
- [Stripe documentation](https://docs.stripe.com/payments/accept-a-payment?platform=web&ui=elements): creating the payment on the server and mounting the Payment Element in `checkout/payments.py` and `static/js/checkout.js`, both marked with a comment linking to it. Its [webhook guide](https://docs.stripe.com/webhooks) for checking the signature of Stripe's notices, in `checkout/payments.py` and the tests.

### Media

- Artworks by Rai (Raigon Lab): the fifteen digital charcoal and ink drawings in the demo data.
- Artworks by Edna Lima: the ten paintings in the demo data, used with the artist's written permission.
- Artist portraits: Rai's own photo, and Edna Lima's photo, used with her consent (confirmed on 29 December).

- The first two photos of the home page's story (the artist at a long table, the hand with the brush): images I made with ChatGPT, under my direction. The third (Shield, a large work of mine, in a calm, sunlit living room) I made with ChatGPT and finished in Photopea, under my direction, on 30 December, replacing two earlier room photos; it is served at 2560 and 1280 px wide, so phones load the smaller one. See AI Usage.
- The photo at the top of the For artists page (a covered work on a plinth in an empty room): an image I made with ChatGPT, under my direction. See AI Usage.
- The sunlight through leaves on the White wall of the home page (`wall-leaves.jpg`): an image I made with ChatGPT, under my direction, then turned into a soft light map. See AI Usage.
- The moonlight through leaves on the Black wall (`wall-leaves-night.jpg`): an image I made with Gemini, under my direction, then turned into a neutral light map so its warm brown does not tint the site's graphite. See AI Usage.

Demo images are small copies, without location or camera data.

## AI Usage

The code in this project was generated with Claude (Anthropic), working under my direction. I did not write it line by line; I directed it, reviewed every block and made sure I could explain it before it was committed.

### My work

- **Idea and strategy:** an auction house for emerging artists, without a gallery in between, and the flow from auction to winner to payment.
- **UX and design:** the user stories, the wireframes (my hand sketches, and the drafts made with Claude that I adjusted in Figma), the design concept (the Drift, the ghost, the dark wall, the two type voices) and every visual decision, often from my own sketches.
- **Architecture and business rules:** the apps, the models and their relationships, the 48-hour payment window, the 5% commission, curation, framing and shipping.
- **Review:** every block of code was explained to me before it was committed, and I approved each merge.
- **Manual testing:** in the browser, on my iPhone and with the keyboard, recorded in TESTING.md.
- **Content:** my own artworks in the demo data, and the permission from Edna Lima to use hers.

### Claude's work (Anthropic)

- Generating the Python, HTML, CSS and JavaScript code, and the automated tests, which were written before the code (test first, then the feature).
- Explaining each technical option and its alternatives, so I could decide.
- Running the validators, Lighthouse and the test suites, and helping to find and fix the bugs recorded in TESTING.md.
- Drafting the README, TESTING.md, the user stories and the data schema, which I reviewed and corrected.
- Drafting the first low-fidelity wireframes from my brief: the SVG files in `documentation/wireframes`, which I then adjusted in Figma.
- Researching comparable platforms and suggesting design ideas, such as the ghost outline.

### Other AI tools

- **ChatGPT (OpenAI):** the images I directed for the home page's story, the For artists page and the sunlit White wall (see Credits > Media); I finished the story's third photo in Photopea. Also used to help with debugging.
- **Gemini (Google):** the moonlight on the Black wall (see Credits > Media). Also used to help with debugging.

The AI images show an idea (an artist at work, a work at home, a place waiting for a work), never a real person or place.
