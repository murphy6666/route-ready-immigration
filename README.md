# RouteReady

**A Nigeria-to-anywhere travel-planning checklist prototype.** RouteReady helps travellers think through the entry, transit, baggage and connection details to verify before a trip. It is a planning aid, not a visa decision or a live database of immigration rules.

## What it does

- Builds a three-step checklist from passport nationality, Nigerian departure city, destination and travel date.
- Captures transit airports, number of connections, baggage arrangements, connection time and possible self-transfers.
- Highlights checks for destination entry permission, every transit stop and airline document requirements.
- Adds an optional ECOWAS mobility check for routes where it is relevant.
- Shows a dated collection of immigration developments with links to official sources.
- Adapts to mobile and desktop screens.

## Run locally

There is no build step, package manager or external dependency. The prototype is a standalone HTML file with its CSS and JavaScript included.

1. Clone the repository and open it in a terminal.
2. Start a local static server:

   ```bash
   python3 -m http.server 8000
   ```

3. Open [http://localhost:8000](http://localhost:8000).

You can also open `index.html` directly in a browser.

## How to use it

1. Enter the traveller’s passport nationality, departure city, destination and (if known) travel date and airline.
2. Add connection, transit and baggage details.
3. Build the checklist, then verify each item with the relevant destination or transit authority and operating airline.

## Project structure

```text
.
└── index.html    # Complete static prototype: markup, styles, script and update cards
```

## Updates and maintenance

The immigration update cards are curated content embedded in `index.html`; they are **not fetched from a live feed**. Before publishing or relying on them, review each linked official source and update the article dates and the page’s “checked” date. The checklist itself is a set of prompts and does not look up visa requirements for a specific passport and route.

The page currently uses browser-side JavaScript only. It does not include an account system, backend, or external API integration; the entered trip details are used to build the checklist in the current page and are not saved by the prototype.

## Important limitations

Immigration rules can change and depend on nationality, destination, purpose, travel dates and the exact route. Transit requirements may also depend on whether a traveller remains airside, changes terminals, collects baggage or travels on separate tickets. Confirm requirements with official government sources and the operating airline before booking and again before departure. RouteReady does not provide legal advice or guarantee boarding or entry.

## Hosting

`index.html` is at the repository root and can be served by a static web host. GitHub Pages may also be configured in the repository’s **Settings → Pages**, subject to the repository and account’s availability settings.
