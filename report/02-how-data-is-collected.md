# 2. How aggregators collect hackathon data

**Short answer:** almost nobody uses an official API, and nobody "crawls the web" continuously. A scheduled job (cron) wakes up every 4 to 24 hours, calls each platform once through the same **undocumented JSON or GraphQL endpoint the platform's own website uses**, converts the answers into one schema, merges duplicates and writes the result to a database. The website, API and bots then read from that database.

This was verified in the source code of six open-source aggregators (Hackmash, hackathons-ics, 0xarchit/hackathon-api, HackTrack-EU, hackathon-aggregator, EntrantHub). Closed-source hubs (Hackathon Radar, HackList, Brabble, AllHacks, Hacko) describe the same "ingest, normalise, score" pipeline on their own pages, but their per-source method cannot be seen from outside.

## 2.1 The pipeline

```
            ┌────────────── cron: every 4–24 h ──────────────┐
            ▼                                                │
 Platforms ──► one adapter per source ──► normalise ──► merge duplicates ──► database ──► website
 (Devpost,      (JSON / GraphQL /          (one schema:     (URL + fuzzy                 ├► REST API / MCP
  Luma, …)       embedded JSON / HTML)      title, dates,     title match)               ├► iCal feed
                                            prize, mode…)                                 └► Telegram / X / Discord bot
 Social channels (X, Telegram, Discord, LinkedIn) ──✕  not read by any hub (see report 3)
```

Step by step, with Hackmash (26 sources, `HACKMASH_REFRESH_HOURS=4`) as the reference implementation:

1. **Schedule.** A timer fires (Hackmash: every 4 h; hackathons-ics: `7 */6 * * *` in GitHub Actions; HackTrack-EU: weekdays at 10:00, 15:00, 19:00 CET and weekends twice; hackathon-aggregator: Mondays 09:00 UTC; EntrantHub: Pekko `scheduleHourly`).
2. **Fetch.** Each source has its own adapter file (`backend/hackmash/sources/<platform>.py`). An adapter makes a handful of requests, pages through the results and stops.
3. **Normalise.** Every record is mapped to the same fields. Hackmash's public API shows the schema: `source, title, url, kind, organizer, mode, location, starts_at, ends_at, registration_opens_at, registration_deadline, submission_deadline, timezone, tags, participants, team_size_min/max, registration_fee, themes, audience, first_seen_at, status`.
4. **Fix the data.** Most adapter code is not fetching but cleaning: MLH stores unknown times as the sentinel `T01:11:11Z`; Hackathon.com labels local wall-clock time as UTC; Hack2skill deadlines are IST written as 18:29Z; DoraHacks stores cities as numeric ids resolved through a JS lookup table.
5. **Merge duplicates.** The same event appears on MLH and Devpost, or on Luma and Devfolio. Hackmash merges by URL and title and shows "Also on" links; HackathonFeed/Dev-ScraperPipeLine uses URL plus fuzzy title matching; HackOdds keeps the record with the most filled fields.
6. **Store and publish.** PostgreSQL or Supabase in most cases; outputs are a website, a JSON API, an iCal feed and, for some, bots that post to Telegram, X or Discord.

**Consequence:** an event posted at 09:30 appears on a 4-hourly hub at 12:00 at the earliest, and on a daily hub up to 24 h later. A system that reads announcement channels in real time is ahead by that margin.

## 2.2 The six collection methods

Durability is how likely the method survives a redesign of the source site.

| Method | How it works | Example (from code) | Durability | Typical users |
|---|---|---|---|---|
| **Official API** | Documented endpoint, usually with a key; changes are announced | `GET https://hackathons.hackclub.com/api/events/upcoming` (credit required); `GET https://api.github.com/search/repositories?q=topic:hackathon` | High | Hack Club, GitHub, Kaggle (key) |
| **iCal / RSS feed** | Subscribe to a standard calendar or feed | Hack Events reads public Luma calendar `.ics` links; hackathon-aggregator reads `reddit.com/r/hackathon/top.rss` | High | Hack Events, hackathon-aggregator |
| **Hidden JSON endpoint** | The URL the site's own front end calls, found in the browser's network tab; no key | `GET https://devpost.com/api/hackathons?status[]=open&page=1`, `GET https://api.lu.ma/discover/get-paginated-events`, `GET https://dorahacks.io/api/v1/hub/hackathons` | Medium | most hubs, for most sources |
| **Hidden GraphQL** | Same idea; one endpoint, a query selects fields | `POST https://api.devfolio.co/v1/graphql`, `POST https://api.hackquest.io/graphql`, `POST https://api.taikai.network/api/graphql` | Medium | Hackmash |
| **Embedded JSON in the page** | Download the HTML but read the data blob inside it, not the layout | MLH: `<script data-page="app" type="application/json">`; Next.js `__NEXT_DATA__`; schema.org JSON-LD on DoraHacks, lablab, Coderspace | Medium–low | Hackmash, hackathons-ics, 0xarchit |
| **HTML scraping** | Parse visible cards with BeautifulSoup/goquery | ETHGlobal event cards (hackathons-ics), AngelHack, DrivenData, Reskilll, MLH (0xarchit) | Low | older or smaller adapters |

Two more inputs are not automated: **organiser forms** ("List my opportunity", "Feature your hackathon") and **manual research** (Hack Events re-checks flagship events by hand twice).

## 2.3 Per-platform method (verified in code)

| Platform | Endpoint used by aggregators | Method | Notes |
|---|---|---|---|
| Devpost | `devpost.com/api/hackathons?…&per_page=40` | hidden JSON | Event pages add JSON-LD; terms forbid scraping (report 6) |
| Devfolio | `api.devfolio.co/v1/graphql` (Hasura) | hidden GraphQL | REST search misses events whose applications closed |
| DoraHacks | `dorahacks.io/api/v1/hub/hackathons` | hidden JSON | Behind bot protection for some clients |
| Unstop | `unstop.com/api/public/opportunity/search-result` | hidden JSON | robots.txt disallows `/api/*` |
| Luma | `api.lu.ma/discover/bootstrap-page` → `get-paginated-events` | hidden JSON | See 2.4 |
| MLH | season page JSON in `data-page` | embedded JSON | 0xarchit parses HTML instead |
| ETHGlobal | RSC payload on `/events` | embedded JSON / HTML | No API; future event pages answer HTTP 500 while streaming data |
| HackerEarth | `/api/community/challenges/compete/` | hidden JSON | |
| Kaggle | `/api/i/competitions.CompetitionService/ListCompetitions` + XSRF cookie | hidden JSON | Kaggle's terms forbid scraping; the official API needs a free key and no hub uses it |
| Encode Club | Supabase REST with the site's public anon key | Supabase REST | |
| TAIKAI / HackQuest | GraphQL | hidden GraphQL | Both terms restrict automated extraction |
| Hack Club | `/api/events/upcoming` | **official API** | Free, documented, credit required |

All 50 sources, with endpoint, auth, robots.txt and terms status, are in [`data/sources.csv`](../data/sources.csv).

## 2.4 How they connect to Luma

Not through Luma's official API. The official API (`https://public-api.luma.com`) needs a **Luma Plus** subscription and an API key that is **scoped to one calendar you manage** ([docs.luma.com](https://docs.luma.com/reference/getting-started-with-your-api)). It cannot list other people's events.

Aggregators use three workarounds instead:

1. **Discover feed (Hackmash).** `GET api.lu.ma/discover/bootstrap-page` returns about 90 featured cities; for each, `GET api.lu.ma/discover/get-paginated-events?discover_place_api_id=…&pagination_cursor=…` returns Luma's curated upcoming events. Titles are filtered for "hackathon / buildathon / game jam". Hackmash's own comment: events Luma does not feature are missed.
2. **Category feed with a bounding box (HackTrack-EU).** Same endpoint on `api.luma.com`, using the `tech`, `ai` and `crypto` categories and keeping events inside Europe's coordinates.
3. **Calendar subscriptions (Hack Events).** Public iCal links of known community calendars. Reliable, but only for calendars someone already knows about.

Luma's terms allow reuse of site content only "through our publicly supported interfaces", so options 1 and 2 are a grey area; option 3 uses a supported interface.

## 2.5 Is it a bot that scans every time?

No. Between runs nothing happens. A run makes a bounded number of requests (one listing call plus paging, sometimes one detail call per new event) and then sleeps. Polite adapters add delays (Hackmash fetches GDG event pages 2 s apart because GDG's robots.txt asks for `Crawl-delay: 2`) and drop personal data they do not need (Hackmash drops Devnovate organiser contacts; it never reads the `current_user` object embedded in Hackster pages).

## 2.6 Freshness check you can run

`scripts/check_sources.py` sends one request per source and reports whether the endpoint still returns the expected shape. On 2026-12-06: 28 up, 3 down (Gitcoin's legacy API 404, Reddit refusing a non-browser client, every Nitter mirror down), 5 skipped on purpose because their terms or robots.txt forbid it, 14 not probeable with a single GET. Results: [`data/source-health-2026-12-06.csv`](../data/source-health-2026-12-06.csv).
