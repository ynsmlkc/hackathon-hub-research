# 6. Terms of use and robots.txt

Most hubs read platforms through undocumented endpoints. We checked what the platforms themselves allow, because our system will face the same rules. **Devpost, TAIKAI and Kaggle explicitly forbid automated scraping; Unstop, HackerRank and others disallow the exact API paths hubs call in robots.txt; Luma allows reuse only through its supported interfaces.** Only Hack Club offers a documented, free hackathon API.

This is a technical summary, not legal advice. Evidence: `evidence/robots/*.txt` (robots.txt files as fetched on 2026-12-06) and `evidence/tos_excerpts.json` (quoted clauses with URLs).

## Terms of use

| Platform | What the terms say about automated access or reuse | Status |
|---|---|---|
| Devpost | Users may not use "manual or automated software, devices, scripts robots, or other means or processes to access, 'scrape,' 'crawl' or 'spider' the Site" ([terms](https://info.devpost.com/terms)) | prohibits |
| Kaggle | The Services may not be used in a manner that "crawls," "scrapes," or "spiders" any page or data, or "copies or stores any significant portion of the Content" ([terms](https://www.kaggle.com/terms)); the official API is the permitted route | prohibits (site); official API allowed |
| TAIKAI | Prohibits "extracting or attempting to extract (notably using data mining robots or any other similar data collection tool) a substantial part of the data" ([terms](https://taikai.network/terms)) | prohibits |
| HackQuest | Lists "automated scraping, data mining" among prohibited acts, in a clause about inflating participation metrics ([terms](https://www.hackquest.io/terms-of-service)) | prohibits (context-specific) |
| Luma | No reuse of site content "without our express written permission, except … through our publicly supported interfaces" ([terms](https://luma.com/terms)) | restricts reuse |
| MLH | No publishing or reproducing site content beyond "personal non-commercial use, without our written consent" ([terms](https://www.mlh.com/terms)) | restricts reuse |
| HackerEarth | No using or displaying content that does not belong to you beyond viewing ([terms](https://www.hackerearth.com/terms-of-service/)) | restricts reuse |
| Devfolio, lablab | No clause about automated access found in the terms text | none found |
| Unstop | No scraping or automated-access clause in [terms of use](https://unstop.com/legal/terms-of-use); robots.txt still disallows `/api/*` (below) | none found; robots disallows |
| Hack2skill | The footer's "Terms of Service" link ([legacy/tnc](https://hack2skill.com/legacy/tnc)) holds hackathon participation rules only; no clause on automated access | none found |
| Hack Club | Official API; "if you use it, you must credit 'Hack Club Hackathons' with a link" | allowed with credit |
| Luma official API, Kaggle official API, GitHub API | Documented APIs with keys | allowed under their API terms |
| DoraHacks, ETHGlobal | Terms page sits behind bot protection (CAPTCHA / HTTP 403) | unreadable |
| Others | Not checked; see `terms_on_automation` in `data/sources.csv` | not checked |

## robots.txt rules for the paths hubs use

| Site | Rule for all agents | Path hubs call |
|---|---|---|
| unstop.com | `Disallow: /api/*` | `/api/public/opportunity/search-result` — disallowed |
| www.hackerrank.com | `Disallow: /rest/`, `/contests/` | `/rest/contests/upcoming` — disallowed |
| gdg.community.dev | `Disallow: /api/`, `/gql/`; `Crawl-delay: 2` | Hackmash reads public pages only, 2 s apart — compliant |
| www.hackquest.io | `Disallow: /api/` | GraphQL is on `api.hackquest.io`, a separate host |
| www.hackster.io | `Disallow: /api/graphql/*` | `/contests` page — allowed |
| reskilll.com | `Disallow: /api/` | `/allhacks` page — allowed |
| coderspace.io | `Disallow: /events/api/` | `/etkinlikler` page — allowed |
| api.lu.ma | `Disallow: /insights/` only | `/discover/...` — allowed by robots, restricted by terms |
| devpost.com, devfolio.co, luma.com | no rule for the path | allowed by robots, Devpost forbidden by terms |

Several sites also name AI crawlers (GPTBot, ClaudeBot, CCBot, Google-Extended) separately: Unstop, lablab, GDG, Reskilll.

## What this means for our system

1. **Prefer sources that allow it:** Hack Club's API, official APIs with keys (Kaggle, GitHub, Luma for calendars we run), iCal/RSS feeds, and open aggregator outputs (Hackmash API, hackathons-ics, Hack Events API, Brabble RSS) with attribution.
2. **For Devpost and TAIKAI, ask first; for Kaggle use the official API.** Request permission or a partner feed before reading them automatically; until then, take Devpost events from aggregators that already list them.
3. **Respect robots.txt** even where hubs do not (Unstop, HackerRank).
4. **Keep requests low and identifiable:** one request per source per run, a clear User-Agent, delays, and no personal data we do not need (several feeds carry organiser contacts).
5. **Always link back** to the original listing and name the source, as Hack Events and Hackmash do.
