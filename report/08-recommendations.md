# 8. Recommendations for our hub

What the research means for the system we are building, ordered by impact.

## 1. Add a seventh collector: platforms

The team covers Telegram, LinkedIn, Discord, the web, Reddit and X. The source every hub depends on, hackathon platforms, needs its own owner. Build it in this order:

1. **Open aggregator outputs first** (no scraping, attribution only): Hackmash API, hackathons-ics feed, Brabble RSS, Hack Events API. Together they cover most of the 714-event reference set (report 5).
2. **Official and permitted sources:** Hack Club API, Kaggle official API (free key), GitHub Search API.
3. **Structured public pages** that robots.txt allows and whose terms do not forbid it: Devfolio GraphQL, HackerEarth, Hack2skill, Commudle, Devnovate, AKINDO, MLH (embedded JSON), lablab, ETHGlobal, Coderspace, Techcareer.
4. **Ask before reading:** Devpost and TAIKAI (terms forbid scraping), Unstop and HackerRank (robots.txt disallows the API path). Until permission, take their events from step 1.

`data/sources.csv` has the endpoint, auth and rules for each.

## 2. Architecture (copy what works)

- **One adapter per source**, each returning the same schema; a failing adapter must not stop the others. Hackmash's `backend/hackmash/sources/` is the reference.
- **Schema:** reuse Hackmash's fields (`title, url, source, mode, location, starts_at, ends_at, registration_deadline, submission_deadline, timezone, prize, participants, team_size, first_seen_at, status`) and add `announced_at` and `announcement_url` for the social collectors.
- **Merge** by original platform URL first, then fuzzy title plus date. Keep every source URL ("Also on").
- **Unknown is not zero:** store missing prize or participant counts as unknown (HackOdds' rule).
- **Source health page:** run `scripts/check_sources.py` on a schedule and show which sources are failing.
- **Refresh:** platforms every 2–4 hours; social collectors continuously.

## 3. Make speed the product

No hub reads social channels, and the fastest verified refresh is 4 hours. Each social collector should:

1. detect a hackathon announcement (classifier on the message text),
2. extract name, dates, prize and link,
3. post it immediately as "announced",
4. link it to the platform listing when that appears later, and record the lead time.

The lead time per channel is the number to show users and sponsors.

## 4. Cover Turkey

No hub has Turkish sources (report 7). Coderspace and Techcareer first.

## 5. Business model, later

The pattern that works in this market: free list for participants; revenue from organisers (featured listings), sponsors (market data: who sponsors what) and partners. Do not use fake scarcity counters like Hackamaps.

## 6. Notes for each collector

| Channel | Finding | Suggestion |
|---|---|---|
| Telegram | No hub reads it; three post to it | Use TeleHarvest's `t.me/s/` mode for public channels; build the channel list and the announcement classifier |
| Reddit | 48% of one bot's items came from Reddit RSS | Use Reddit's authenticated API; anonymous RSS was refused from our machine |
| X | The only attempt (Nitter) is dead | Official API or a data provider; decide on cost first |
| Discord | No hub reads it | Bot in ecosystem servers' announcement channels, with server permission |
| LinkedIn | No hub reads it | Manual or alert-based; automated reading is restricted |
| Web | All hubs live here | Follow sections 1 and 2 above |
