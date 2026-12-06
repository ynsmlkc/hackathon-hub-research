# 9. How hubs technically read the restricted platforms

Report 6 lists what Devpost, Kaggle, TAIKAI, Unstop, HackerRank and Luma allow. This report shows **how the hubs read them anyway**: which endpoint, which request, which quirks. Everything here is taken from the hubs' public source code (mainly Hackmash, `backend/hackmash/sources/*.py`, and 0xarchit/hackathon-api, `pkg/fetcher/*.go`) and from the platforms' own front-end code.

Purpose: understanding the mechanics. It is documentation of existing open-source code, not an instruction to scrape these sites. The rules in report 6 still apply whatever the use (commercial or not). We did not run these requests against platforms whose terms forbid it.

## 9.1 The general recipe

Every one of these "hidden APIs" is found the same way:

1. **Open the listing page with DevTools → Network → Fetch/XHR.** Scroll or change a filter; the request the page makes for its data appears (e.g. `api/hackathons?page=2`). "Copy as cURL" gives the exact URL, method, headers and body.
2. **If nothing shows up, the data is in the HTML.** Look for `<script id="__NEXT_DATA__">` (Next.js), `data-page="…"` (Inertia), `self.__next_f.push(...)` (React Server Components) or `<script type="application/ld+json">` (schema.org). Parse that block as JSON instead of the visible cards.
3. **If it is GraphQL with introspection off,** search the site's JS bundle for `query ` / `gql` strings; the queries the front end sends list the field names.
4. **If the API base URL is configured in JS,** search the bundle (`entry.*.js`, `main.*.js`) for `/api/`. This is how Hackmash found DoraHacks' `api/v1/hub/` and how we found Unstop's `legal/terms-of-use` route.
5. **Reproduce the request with a plain HTTP client,** check which headers are actually required (usually none, sometimes a cookie or CSRF token), then add paging.

The rest is the normal pipeline from report 2: cron → adapter → one schema → merge → database.

## 9.2 Platform by platform

### Devpost — public list JSON + JSON-LD per hackathon

```
GET https://devpost.com/api/hackathons?page=N&per_page=40&status[]=open&status[]=upcoming
→ {"hackathons":[{"id":…, "title":…, "url":"https://xyz.devpost.com/", "submission_period_dates":"Oct 01 - Nov 12, 2026",
                  "prize_amount":"$10,000", "registrations_count":…, "themes":[…], "displayed_location":{…}}],
   "meta":{"total_count":…, "per_page":40}}
```

- No key, no cookie. Max 40 per page; Hackmash stops at 30 pages.
- The list only has a human date string (`"Oct 01 - Nov 12, 2026"`, `"Dec 15, 2026 - Jan 20, 2027"`), so the adapter parses it, inferring a missing year from the end date.
- For exact times, venue and prize currency it opens each hackathon page and reads the `application/ld+json` block (schema.org `Event`: `startDate`, `endDate`, `location`, `eventAttendanceMode`). These page requests run with a concurrency limit of 8.
- **Prohibited by:** terms clause on "automated software … to access, scrape, crawl or spider the Site". robots.txt has no rule for `/api/hackathons`.

### Kaggle — internal RPC endpoint behind an XSRF cookie

```
1) GET  https://www.kaggle.com/competitions            → sets cookie XSRF-TOKEN
2) POST https://www.kaggle.com/api/i/competitions.CompetitionService/ListCompetitions
   header  x-xsrf-token: <cookie value>
   body    {"selector":{"listOption":"LIST_OPTION_ACTIVE","hostSegmentIdFilter":0},"pageToken":"","pageSize":100}
→ {"competitions":[…], "nextPageToken":"…"}
```

- Step 1 exists only to receive the XSRF cookie that the page itself would use; the client keeps a cookie jar and echoes the value in the header.
- `hostSegmentIdFilter`: `0` = Featured/Research/Playground/Getting Started, `10` = ~800 community competitions (mostly class assignments). Hackmash keeps community ones only with a cash prize ≥ 100, open participation and an end date within ~13 months.
- Paging via `nextPageToken`. All deadlines are 23:59 UTC. Image URLs are signed and expire within hours, so stable redirect URLs are stored instead.
- **The permitted alternative:** official API `GET https://www.kaggle.com/api/v1/competitions/list` with username + free key (`kaggle` CLI or HTTP basic auth). None of the hubs uses it.
- **Prohibited by:** terms clause on crawling/scraping/spidering and storing a significant portion of the content (applies to the site route, not the official API).

### TAIKAI — the site's own GraphQL API

```
POST https://api.taikai.network/api/graphql
{"query":"query($page:Int,$since:DateTime){ challenges(where:{publishInfo:{state:{equals:ACTIVE}},
            steps:{some:{startDate:{gte:$since}}}}, page:$page, orderBy:{order:desc})
          { id name slug prize prizeCurrency{name} organization{name country}
            startParticipantRegistrationDate endParticipantRegistrationDate
            maxMembersPerProject participantsCount steps(orderBy:{startDate:asc}){name startDate}
            tabs{title isEnabled content} }
          challengesPageInfo(where:{…same…}){ pageCount recordCount } }",
 "variables":{"page":0,"since":"2026-12-06T00:00:00Z"}}
```

- Introspection is disabled; the field names come from the queries in TAIKAI's front-end bundle.
- One query returns everything (timeline, registration window, team size, markdown tabs), so no per-item requests.
- A challenge has only "steps" with start dates: first step = start, last step = end. No venue field, so mode is guessed from the text.
- **Prohibited by:** terms clause on extracting a substantial part of the data with data-mining robots.

### Unstop — Laravel-style JSON list + detail

```
GET https://unstop.com/api/public/opportunity/search-new?opportunity=hackathons&oppstatus=open&per_page=100&page=N
→ {"data":{"data":[…], "current_page":N, "last_page":M}}
GET https://unstop.com/api/public/competition/<id>      (rounds with exact start/end, banner, prize text)
```

- `oppstatus=open` (registration open), `closed` (registration closed but not ended), `expired` (archive). Combining `sort=latest` with `closed` returns nothing.
- Paging until `page >= last_page`. Every timestamp has a `+05:30` offset.
- The "hackathons" section mixes CTFs, coding contests, case competitions and tech-fest events; `subtype` is nearly always `online_coding_challenge`, so the kind of event is derived from the title and round structure.
- 0xarchit/hackathon-api uses the older `search-result` endpoint (no `start_date`).
- **Restricted by:** robots.txt `Disallow: /api/*`. The terms have no scraping clause.

### HackerRank — REST list + `__NEXT_DATA__` landing pages

```
GET https://www.hackerrank.com/rest/contests/upcoming?offset=N&limit=50
GET https://www.hackerrank.com/<slug>   → <script id="__NEXT_DATA__"> props.pageProps (schedule, rewards, registrations)
```

- Despite the name the list returns every public contest ever (~380 rows), newest first; the adapter stops once rows are months old.
- Quirks: each page has `limit + 1` rows and repeats the newest one; a page containing a contest on a hidden track returns 404, so the adapter splits the page into smaller ones until it finds the bad row.
- **Restricted by:** robots.txt `Disallow: /rest/` and `/contests/`. Hackmash acknowledges this in its code and keeps `/rest/` calls to a minimum.

### Luma — Discover API, rate-limited

```
GET https://api.lu.ma/discover/bootstrap-page                                   → ~90 featured cities (place ids)
GET https://api.lu.ma/discover/get-paginated-events?discover_place_api_id=<place>&pagination_limit=50&pagination_cursor=<c>
```

- Search (`/search/get-results`) needs a login, so hubs walk the Discover city feeds and keep titles containing hackathon / buildathon / game jam.
- Bursts of ~50 quick requests get 403/429 for several minutes. Hackmash walks one city at a time, biggest first, within a time budget, and stops early if refused.
- Misses online-only events and anything Luma does not feature (report 5: Luma is the weakest-covered platform).
- HackTrack-EU uses categories (tech, ai, crypto) on `api.luma.com` and filters by a Europe bounding box; Hack Events uses public iCal calendar links instead (the permitted route).
- **Restricted by:** terms allow reuse only through "publicly supported interfaces"; robots.txt on `api.lu.ma` only disallows `/insights/`.

### DoraHacks — hub API found in the Nuxt bundle

```
GET https://dorahacks.io/api/v1/hub/hackathons?status=ongoing|upcoming&page=N&page_size=50
GET https://dorahacks.io/api/v1/hub/hackathons/<id>
```

- Base URL found in `entry.*.js` (`ae.hub → https://dorahacks.io/api/v1/hub/`).
- Epoch-second timeline fields; venue country/city are numeric ids resolved through the site's `cdn.dorahacks.io/script/region.const.mjs`.
- The terms page sits behind bot protection (HTTP 403 / CAPTCHA); HackOdds notes the same for its feed. When that protection triggers, hubs drop the source for that run.

## 9.3 Minimal adapter shape

All of the above reduce to the same skeleton (Python, standard library only). Shown for a generic paged JSON endpoint:

```python
import json, time, urllib.request

UA = "OurHub/0.1 (+https://github.com/<org>/<repo>)"   # identify yourself

def get_json(url, data=None, headers=None, retries=3):
    for attempt in range(retries):
        req = urllib.request.Request(url, data=json.dumps(data).encode() if data else None,
                                     headers={"User-Agent": UA, "Accept": "application/json",
                                              **({"Content-Type": "application/json"} if data else {}),
                                              **(headers or {})})
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503) and attempt < retries - 1:
                time.sleep(2 ** attempt * 5)          # back off, never hammer
                continue
            raise

def fetch_all(list_url, max_pages=30, delay=1.5):
    items, page = [], 1
    while page <= max_pages:
        body = get_json(list_url.format(page=page))
        batch = body.get("items") or body.get("data") or []
        if not batch:
            break
        items += batch
        page += 1
        time.sleep(delay)                              # one request at a time
    return items

def normalise(raw):                                    # store facts only, link back
    return {"title": raw["title"], "url": raw["url"], "source": "example",
            "starts_at": raw.get("start"), "ends_at": raw.get("end"),
            "prize": raw.get("prize"), "first_seen_at": time.time()}
```

Platform-specific parts are small: Kaggle adds a cookie jar and the `x-xsrf-token` header; TAIKAI sends a `{"query","variables"}` body; Devpost and HackerRank add one HTML request per item and a regex for the JSON block; Luma adds a time budget and stops on 403/429.

## 9.4 What breaks these adapters

| Platform defence or change | Effect | How hubs react |
|---|---|---|
| Endpoint renamed or fields changed | adapter returns 0 items or crashes | one adapter per source so others keep running; health check (`scripts/check_sources.py`) |
| Rate limits (Luma 403/429) | partial data | sequential requests, time budget, stop early |
| CSRF/XSRF tokens (Kaggle) | 403 without the token | fetch the page first, reuse its cookie |
| Signed, expiring URLs (Kaggle images) | broken images | store stable URLs |
| Bot protection / CAPTCHA (DoraHacks, ETHGlobal terms page) | 403 | skip the source for that run |
| Hidden or archived rows (HackerRank) | whole page 404s | split the page |

We do not document ways around bot protection, CAPTCHAs or IP blocks (proxy rotation, browser fingerprint spoofing). Those go beyond reading public data and are where legal and ethical risk rises sharply.

## 9.5 Prohibited vs. done

| Platform | What the rule targets | What the hubs' code does | Lower-risk route |
|---|---|---|---|
| Devpost | automated access, scraping, crawling | list JSON + every hackathon page | aggregator outputs; ask Devpost for a feed |
| Kaggle | crawling/scraping, storing a significant portion | internal RPC with XSRF token | official API with a free key |
| TAIKAI | extracting a substantial part with data-mining robots | full GraphQL listing | aggregator outputs; ask |
| Unstop | robots.txt `/api/*` | list + detail API | aggregator outputs; ask |
| HackerRank | robots.txt `/rest/`, `/contests/` | REST list + landing pages | its only hackathon is monthly; manual entry |
| Luma | reuse beyond supported interfaces | Discover API | public iCal links of known calendars; official API for our own calendar |

For our project, the practical rules are the ones in report 6 §"What this means for our system": few requests, a clear User-Agent, facts only (title, dates, prize, link), always link back, no personal data, and permission where the terms require it.
