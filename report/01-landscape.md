# 1. The aggregator landscape: 15 hubs

We studied the 7 sites a teammate shared plus 8 more found through search and GitHub. All were opened between 2026-12-02 and 2026-12-06. "Verified by" says how we know: **code** means we read the source; **site** means the hub's own pages (about, pricing, `llms.txt`) and its page source.

| Hub | Type | Verified by | Refresh | Sources | Social inputs | Outputs |
|---|---|---|---|---|---|---|
| [Hackmash](https://hackmash.xyz) | open source | code | every 4 h | 26 | none | site, open API, iCal |
| [Hackathon Radar](https://www.hackathonradar.com) | commercial | site | daily | 40+ | none | site, API, MCP, webhooks, Sheets, Discord bot, email |
| [hackathons-ics](https://github.com/TerexitariusStomp/hackathons-ics) | open source | code | 4× daily | 13+ | none | iCal feed |
| [HackList](https://hacklist.io) | site | site | 5-min cache | 15+ incl. bug bounties | none | site, Telegram channel |
| [Brabble](https://brabble.ai) | site | site | daily | 12+ | none | site, RSS, iCal |
| [HackOdds](https://hackodds-live.vercel.app) | side project | site | not stated | 6 (one is HackList) | none | site |
| [AllHacks](https://www.allhacks.xyz) | site | site | not stated | 8+ | none | site |
| [Hacko](https://www.hacko.in) | site | site | not stated | 4 | none | site |
| [Hack Events](https://www.hackevents.net) | recruiter-funded | site | 2× daily | calendars | none | site, open API, MCP, iCal |
| [HackTrack-EU](https://github.com/lorenzopalaia/HackTrack-EU) | open source | code | 3×/weekday | 2 (Luma, lablab) | none | site, **Telegram, X, Discord bots** |
| [hackathon-aggregator](https://github.com/handyautomatization-commits/hackathon-aggregator) | open source bot | code | weekly | 11 | **Reddit (works), X via Nitter (dead)** | Telegram channel |
| [0xarchit/hackathon-api](https://github.com/0xarchit/hackathon-api) | open source | code | on request | 9 | none | REST API |
| [EntrantHub](https://entranthub.com) | open source | code | hourly jobs | 7 | none | site |
| [Hackamaps](https://hackamaps.com) | site | JS bundle | manual | form only | none | map site |
| [Hackathon.com](https://www.hackathon.com) | agency showcase | page source | manual | BeMyApp's own events | none | site, newsletter |

Full fields (source list, stack, revenue model, notes) are in [`data/hubs.csv`](../data/hubs.csv).

## Profiles

**Hackmash.** The widest source list we found: 26 platforms, including Indian ones few others read (TechGig, Reskilll, Devnovate), Google Developer Groups, Hackster, Zindi and DrivenData. Each source is a separate Python module with a long docstring explaining the endpoint and its quirks; this folder is the best technical reference available. Public `GET /api/hackathons` returned 568 events on 2026-12-06, each with `first_seen_at`.

**Hackathon Radar.** The largest commercial hub: "40+ platforms", ~1,300 upcoming events, daily refresh, a `data_quality_score` per event, a sitemap with over 4,000 event pages. It sells sponsor and organiser data to companies, and exposes REST, MCP (OAuth via Clerk), webhooks and a Discord bot. Method per source is not visible.

**hackathons-ics.** A small MIT project that turns sources into one subscribable calendar, rebuilt 4 times a day. It documents a method per source (JSON-LD for DoraHacks and lablab, Supabase REST for Encode, HTML cards for ETHGlobal) and reuses 0xarchit/hackathon-api for nine Indian and global platforms.

**HackList.** AI and Web3 focus, sorted by deadline, with bug-bounty programmes (YesWeHack, Cantina, Sherlock, HackenProof), foundation grants and jobs next to hackathons. Next.js pages cached for 5 minutes. Organisers can submit listings, reviewed within 12 hours.

**Brabble.** Hackathons plus case competitions, India-heavy (Unstop, Internshala), updated daily, no account needed. Offers RSS (`/rss/all.xml`, latest 100 items) and iCal.

**HackOdds.** Ranks events by `prize ÷ (reported rivals + 1)`. Reads six feeds, one of which is HackList, so hubs already feed each other. Shows "not reported" instead of zero when a feed has no participant count. Runs eligibility checks in the browser with Gemini Nano.

**Hack Events.** All tech events in Switzerland, Germany and Austria from Luma calendar feeds, Meetup, iCal, partner feeds, organiser submissions and hand research, refreshed twice a day. Free and open: REST API, MCP server and Markdown twins of every page, documented in `llms.txt`.

**HackTrack-EU.** 233-star GitHub project for European hackathons. Reads Luma's discover endpoint (tech, ai, crypto categories, Europe bounding box) and lablab, then posts new events with its own Telegram and X bots and to Discord.

**hackathon-aggregator.** A weekly Telegram digest. The only project that reads social channels: Reddit RSS from six subreddits (26 of 54 items in its 2026-10-19 snapshot) and X through Nitter mirrors (all down, zero items). Summarises with DeepSeek.

**0xarchit/hackathon-api.** Go REST service covering Devfolio, Unstop, Devpost, MLH, HackerEarth, Hack2Skill, ReSkill, WhereUElevate and Devnovate. MIT, and reused by other projects.

**EntrantHub.** Scala 3, Pekko, PostgreSQL and Kafka; covers Devpost, Kaggle, GSoC and four competitive-programming sites. AGPL-3.0, last commit December 2025.

**AllHacks, Hacko.** Smaller Next.js listing sites; AllHacks leans Web3 (ETHGlobal, DoraHacks), Hacko India (Unstop, Devfolio).

**Hackamaps.** Map of events entered through a form; no automated collection found in its JS bundle. Sells memberships (see report 4).

**Hackathon.com.** BeMyApp's showcase; almost every listing is a BeMyApp-run corporate event.

## Not reachable

`ushackathons.com`, `hackhunt.pages.dev` and `hackmap.io` did not answer on 2026-12-03. `hackathonturkiye.com` now serves a gambling site and must not be listed.
