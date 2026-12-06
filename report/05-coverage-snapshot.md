# 5. Coverage snapshot: no hub has everything

On 2026-12-06 we collected what seven hubs publish and merged it into one reference set of **714 events**. **38% of them (274) appeared on only one hub.** The widest hub covered 77% of the set. Anyone relying on a single hub misses a large share of events.

Script: [`scripts/coverage_snapshot.py`](../scripts/coverage_snapshot.py). Raw result, one row per event with a 0/1 column per hub: [`data/coverage-2026-12-06.csv`](../data/coverage-2026-12-06.csv).

## Method

- We read only what each hub publishes to everyone: Hackmash's public API (all 568 records), the hackathons-ics calendar, Brabble's RSS (latest 100), and the listing pages of HackList, HackOdds and AllHacks. Hackathon Radar is matched by title against the event slugs in its sitemap.
- **We did not call any hackathon platform.** Several forbid automated access (report 6).
- An event is identified by its original platform URL (for example `xyz.devpost.com`, `dorahacks.io/hackathon/<slug>`, `luma.com/<slug>`, Unstop's numeric id). Events a feed lists without a platform link are matched by fuzzy title.
- An event counts as listed by a hub if its URL key or a close title match appears in that hub's output.

## Result

| Hub | Events listed | Share of the 714 | Listed only here |
|---|---:|---:|---:|
| Hackmash | 550 | 77% | 141 |
| Hackathon Radar (upper bound) | 375 | 53% | — |
| hackathons-ics | 272 | 38% | 34 |
| HackOdds | 156 | 22% | 14 |
| Brabble | 92 | 13% | 48 |
| HackList | 68 | 10% | 3 |
| AllHacks | 44 | 6% | 34 |

How many hubs list each event: 1 hub 274, 2 hubs 136, 3 hubs 220, 4 hubs 66, 5 or more 17.

### By the platform the event comes from

| Platform | Events | Hackmash | hackathons-ics | Brabble | HackList | HackOdds | AllHacks | Radar |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Unstop | 228 | 100% | 80% | 8% | 3% | 6% | 0% | 93% |
| No platform link | 168 | 49% | 22% | 33% | 1% | 2% | 1% | 17% |
| Devpost | 154 | 93% | 8% | 9% | 15% | 49% | 3% | 51% |
| Devfolio | 45 | 49% | 44% | 0% | 4% | 62% | 29% | 22% |
| Luma | 38 | 74% | 0% | 0% | 37% | 37% | 0% | 29% |
| Kaggle | 24 | 100% | 0% | 0% | 33% | 33% | 0% | 62% |
| DoraHacks | 20 | 35% | 40% | 5% | 30% | 45% | 55% | 40% |
| ETHGlobal | 10 | 50% | 0% | 0% | 10% | 10% | 90% | 0% |
| Hack2skill | 10 | 50% | 90% | 10% | 0% | 0% | 0% | 60% |
| HackerEarth | 8 | 50% | 12% | 25% | 0% | 0% | 50% | 38% |

## What it shows

1. **Each hub has blind spots tied to its sources.** AllHacks has 90% of ETHGlobal events and almost no Unstop; hackathons-ics has no Luma at all; HackOdds is strong on Devfolio and Devpost but weak on Unstop.
2. **Luma is the weakest-covered platform.** Only 38 Luma hackathons appear in the whole set, and 15 of them on a single hub. Hubs see only the events Luma features on its city pages (report 2.4), so many city hackathons are invisible to all of them.
3. **Small hubs still add unique events.** AllHacks covers 6% of the set but 34 of its events appear nowhere else.
4. **Merging several hubs is cheap coverage.** Hackmash's API, the hackathons-ics feed and Brabble's RSS are open; together they cover most of the set before our own collectors run.

## Limitations

- The reference set is the union of these hubs, not every hackathon in existence. Hackmash supplies the largest part of it, which favours Hackmash's share.
- Listing pages may show only their first page, so HackList, HackOdds and AllHacks are probably undercounted.
- Radar's sitemap includes past events, and short generic titles ("AgentX", "Data Quest") can match the wrong event, so Radar's figure is an upper bound.
- Hacko and hackathons.space were left out: their public pages show only about 20 teaser events.
- One run on one day. Re-run the script to compare over time.
