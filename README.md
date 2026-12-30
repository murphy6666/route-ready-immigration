# RouteReady

**A Nigeria-to-anywhere travel-planning checklist prototype.** RouteReady helps travellers think through the entry, transit, baggage and connection details to verify before a trip. It is a planning aid, not a visa decision or a live database of immigration rules.

## What it does

- Builds a three-step checklist from passport nationality, Nigerian departure city, destination and travel date.
- Captures transit airports, number of connections, baggage arrangements, connection time and possible self-transfers.
- Highlights checks for destination entry permission, every transit stop and airline document requirements.
- Adds an optional ECOWAS mobility check for routes where it is relevant.
- Shares a completed route checklist through WhatsApp.
- Displays official immigration publications from connected feeds.
- Shows hand-checked rule changes in a separate **Verified rule changes to check** section, with each entry labelled **Official** or **Unconfirmed — secondary sources**.
- Adapts to mobile and desktop screens.

## Run locally

There is no build step or package dependency. The app is a standalone HTML page with its CSS and JavaScript included; the feed snapshot is a separate JSON file.

1. Clone the repository and open it in a terminal.
2. Start a local static server:

   ```bash
   python3 -m http.server 8000
   ```

3. Open [http://localhost:8000](http://localhost:8000).

You can also open `index.html` directly in a browser. For feed data, the page first loads the public GitHub snapshot, then falls back to the local `data/` file if needed.

## How to use it

1. Enter the traveller’s passport nationality, departure city, destination and (if known) travel date and airline.
2. Add connection, transit and baggage details.
3. Build the checklist, then verify each item with the relevant destination or transit authority and operating airline.
4. Select **Share via WhatsApp** to send the route details and checklist prompts.

## Project structure

```text
.
├── index.html    # Standalone app, styles, checklist builder and feed display
├── data/
│   ├── immigration-updates.json  # Cached posts from official feeds (refreshed automatically)
│   └── verified-notices.json     # Hand-curated rule changes (not overwritten by the feed refresh)
└── .github/
    ├── scripts/refresh-immigration-updates.py
    └── workflows/refresh-immigration-updates.yml
```

## Updates and maintenance

The update panel reads `data/immigration-updates.json`. A GitHub Actions workflow fetches official Atom/RSS feeds from UK Visas and Immigration, the UK Home Office, and Immigration, Refugees and Citizenship Canada every six hours. It commits the snapshot only when feed items or source availability change; you can also run it manually from the repository’s **Actions** tab.

The page loads the snapshot from the public GitHub raw URL first so new snapshots appear even when a static-site copy is cached; it falls back to the site’s `data/` folder. Keep the JSON file available alongside `index.html` when hosting the app. Ongoing automatic refresh depends on GitHub Actions being enabled and allowed to write to the repository’s default branch.

The **Verified rule changes to check** section reads `data/verified-notices.json` instead. That file is hand-curated and is not touched by the refresh script or workflow, so manual entries survive the six-hour feed refresh. Each entry records its region, effective date, checked date, status (`official` or `unconfirmed`), summary, action and source links. Entries marked **Official** come from government publications; entries marked **Unconfirmed — secondary sources** rely on secondary reporting and are shown with a visible unconfirmed label until an official gazette or portal is read. The page loads this file from the site’s `data/` folder first, then falls back to the GitHub raw URL. To add or change an entry, edit `data/verified-notices.json` by hand and update the checked date.

These are official publication feeds, not a comprehensive country-by-country database of visa or transit requirements. The checklist remains a set of prompts; it does not determine visa eligibility or look up rules for a specific passport and route. Confirm current requirements with the relevant government authority and operating airline.

The page uses browser-side JavaScript and a scheduled feed snapshot. It does not include a user account or store trip details; route entries are used in the current page to build the checklist.

## Important limitations

Immigration rules can change and depend on nationality, destination, purpose, travel dates and the exact route. Transit requirements may also depend on whether a traveller remains airside, changes terminals, collects baggage or travels on separate tickets. Confirm requirements with official government sources and the operating airline before booking and again before departure. RouteReady does not provide legal advice or guarantee boarding or entry.

## Hosting

`index.html` is at the repository root and can be served by a static web host. Include the `data/` directory alongside it. GitHub Pages may also be configured in the repository’s **Settings → Pages**, subject to the repository and account’s availability settings.
