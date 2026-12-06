# Hackathon Hub Research

How existing hackathon aggregators ("hubs") collect their data, where they get it from, how they make money, and what that means for the hub our team is building.

This is the research part of a team project. Each teammate builds one collector (Telegram, LinkedIn, Discord, web, Reddit, X); this repository studies the 15 hubs that already exist so we know what they read, what they miss and what rules apply.

Observations were made 2026-12-02 → 2026-12-06. Every number can be reproduced with the scripts below.

**Visual summary:** [`diagram/index.html`](diagram/index.html) (open locally in a browser): pipeline, social channels, hub-by-hub source map and methods.

## Key findings

1. **No hub reads Telegram, Discord or LinkedIn.** One open-source bot reads Reddit RSS (26 of its 54 latest items) and tries X through Nitter mirrors, which are all dead. Telegram, X and Discord are used only to *post* listings. → [report 3](report/03-social-channels.md)
2. **Hubs do not crawl constantly.** A cron job runs every 4–24 hours and calls each platform once. Most read the undocumented JSON/GraphQL endpoints the platforms' own websites use; almost none use an official API. An announcement therefore reaches a hub hours after it is posted. → [report 2](report/02-how-data-is-collected.md)
3. **No hub has everything.** Merging the public output of seven hubs gave 714 events; **38% appeared on only one hub**, and the widest hub covered 77%. Luma is the weakest-covered platform. → [report 5](report/05-coverage-snapshot.md)
4. **Platform rules are strict.** Devpost, TAIKAI and Kaggle terms forbid scraping (Kaggle offers a free official API instead); Unstop and HackerRank disallow the exact API paths hubs call in `robots.txt`; Luma's official API is Luma Plus only and scoped to your own calendar. Hack Club is the only free, documented hackathon API. → [report 6](report/06-terms-and-robots.md)
5. **Turkey is a blind spot.** No hub reads a Turkish source. Coderspace and Techcareer expose structured data on public pages. → [report 7](report/07-turkey.md)
6. **Money comes from organisers and sponsors, not participants.** Freemium + featured listings + data/API (Hackathon Radar), subscriptions (Hackamaps), recruiting or agency showcase (Hack Events, Hackathon.com); most hubs earn nothing. → [report 4](report/04-business-models.md)

## Reports

| # | Report | Question it answers |
|---|---|---|
| 1 | [Landscape](report/01-landscape.md) | Which hubs exist, who runs them, what they read and publish |
| 2 | [How data is collected](report/02-how-data-is-collected.md) | API or scraping? Cron, methods, per-platform endpoints, Luma |
| 3 | [Social channels](report/03-social-channels.md) | Does anyone read Telegram, X, Discord, LinkedIn, Reddit? |
| 4 | [Business models](report/04-business-models.md) | How hubs make money |
| 5 | [Coverage snapshot](report/05-coverage-snapshot.md) | How much each hub misses |
| 6 | [Terms and robots.txt](report/06-terms-and-robots.md) | What platforms allow |
| 7 | [Turkey](report/07-turkey.md) | Turkish sources nobody aggregates |
| 8 | [Recommendations](report/08-recommendations.md) | What to build, in what order |
| 9 | [How restricted platforms are read](report/09-restricted-platforms-technical.md) | Exact endpoints, requests and quirks hubs use for Devpost, Kaggle, TAIKAI, Unstop, HackerRank, Luma, DoraHacks |
| – | [Methodology](report/methodology.md) | How each claim was checked, limitations |

## Repository layout

```
report/       the written analysis (Markdown)
diagram/      single-page visual map (HTML, no build step)
data/         hubs.csv, sources.csv (+ JSON), source health and coverage results
evidence/     robots.txt files as fetched, quoted terms-of-use clauses
scripts/      Python 3 scripts, standard library only
```

## Data

- [`data/hubs.csv`](data/hubs.csv): 15 hubs. Columns: `name, url, type, verified_by` (code or site statements), `refresh, source_count, sources, social_inputs, outputs, revenue_model, stack, notes`.
- [`data/sources.csv`](data/sources.csv): 50 sources hubs read (platforms, calendars, contest sites, Turkish sources). Columns: `id, name, category, region, listing_url, endpoint, method, auth, robots_txt, terms_on_automation, used_by, evidence, notes`.
  - `method`: `official_api`, `ical`, `rss`, `hidden_json`, `hidden_graphql`, `embedded_json`, `json_ld`, `html`, `aggregator_api`, `supabase_rest`.
  - `terms_on_automation`: `prohibits_automation`, `restricts_reuse`, `no_clause_found`, `allowed_official`, `allowed_with_credit`, `unreadable`, `not_checked`.
- [`data/source-health-2026-12-06.csv`](data/source-health-2026-12-06.csv): one probe per source (28 up, 3 down, 5 skipped for terms/robots, 14 without a simple probe).
- [`data/coverage-2026-12-06.csv`](data/coverage-2026-12-06.csv): 714 events × 7 hubs, 0/1 per hub.

## Running the scripts

Python 3.9+, no dependencies.

```bash
python3 scripts/build_data.py         # regenerate data/sources.* and data/hubs.* from the tables in the script
python3 scripts/check_sources.py      # probe each source once, 1.5 s apart; skips sources whose terms or robots.txt forbid it
python3 scripts/check_sources.py --all  # also probe restricted sources (use with care)
python3 scripts/coverage_snapshot.py  # read the public output of 7 hubs and write today's coverage CSV
```

`coverage_snapshot.py` reads only what the hubs publish (APIs, feeds, listing pages). It does not call any hackathon platform.

## Hubs studied

Hackathon Radar, HackList, HackOdds, Hack Events, EntrantHub, Hackamaps, Hackathon.com, Hackmash, Brabble, AllHacks, Hacko, HackTrack-EU, hackathons-ics, 0xarchit/hackathon-api, hackathon-aggregator. Six are open source and were verified in code; the rest from their own pages, feeds and page source.

## Ethics and limits

- No login, CAPTCHA solving or bot-protection bypass; no personal data collected.
- Platforms whose terms forbid automated access were not scraped; their endpoints come from the hubs' public code.
- Terms summaries are technical notes, not legal advice.
- Closed-source hubs: we know their sources, not their per-source method. See [methodology](report/methodology.md).

## Türkçe özet

Mevcut 15 hackathon hub'ını inceledik. Hiçbiri Telegram, Discord veya LinkedIn'den veri çekmiyor; X'i deneyen tek bot Nitter üzerinden gidiyor ve çalışmıyor, Reddit'i okuyan tek bir bot var. Hepsi 4–24 saatte bir çalışan cron ile platformların sitelerinin arka planda kullandığı JSON adreslerini çağırıyor. Yedi hub'ın çıktısını birleştirince 714 etkinlik çıktı; %38'i sadece bir hub'da var. Devpost ve TAIKAI otomatik çekmeyi yasaklıyor, Unstop ve HackerRank robots.txt ile API yolunu kapatıyor. Türkiye kaynaklarını (Coderspace, Techcareer) okuyan hub yok. Bizim için çıkarım: sosyal kanallardan anında yakalamak (hız) ve Türkiye kapsamı fark yaratır; platform verisi için önce açık aggregator çıktıları ve izinli API'ler kullanılmalı. Ayrıntılar `report/` klasöründe.

## License

Code and text: [MIT](LICENSE). Files in `evidence/` are copies of third-party robots.txt files and short quotations of terms of use, included for verification; they belong to their owners.
