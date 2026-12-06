# Methodology and limitations

## Period

All observations were made between 2026-12-02 and 2026-12-06. Sites change; re-run the scripts before relying on a number.

## How each claim was checked

| Claim type | Method | Where to verify |
|---|---|---|
| What a hub reads and how (open source) | Read the adapter code in the repository | links in `data/hubs.csv`; endpoint per source in `data/sources.csv` |
| What a hub reads (closed source) | Its own pages (about, feeds, pricing, `llms.txt`), outbound links on its listing page, and its JS bundle | `data/hubs.csv` → `verified_by` |
| Tech stack | HTTP response headers (`server`, `x-powered-by`, `x-vercel-*`), page source and bundle | — |
| Revenue model | Pricing pages, page source, JS bundle (Hackamaps) | report 4 |
| Endpoint alive | One GET per source with `scripts/check_sources.py` | `data/source-health-2026-12-06.csv` |
| robots.txt | Fetched and parsed for the `*` group | `evidence/robots/` |
| Terms of use | Fetched the terms page and extracted clauses about automation, scraping and reuse | `evidence/tos_excerpts.json` |
| Coverage | `scripts/coverage_snapshot.py` on hub outputs only | report 5, `data/coverage-2026-12-06.csv` |
| Luma official API | docs.luma.com and help.luma.com | report 2.4 |

## What we did not do

- No scraping of hackathon platforms whose terms forbid it. Endpoints listed for Devpost and others come from the aggregators' public code; the few Devpost requests made during exploration (listing JSON and terms page) were single, manual calls.
- No login, no CAPTCHA solving, no bypassing of bot protection.
- No collection of personal data.

## Known limitations

- Closed-source hubs: we know their sources (they state them) but not their per-source method.
- Terms were read automatically and checked by hand for the quoted clauses. Pages rendered only by JavaScript (Unstop, Kaggle, Hack2skill) were rendered with headless Chrome (`--dump-dom`) and read the same way. Unstop's terms live at `/legal/terms-of-use`, a route found in its JS bundle.
- The coverage reference set is the union of seven hubs on one day (see report 5 for its biases).
- Business models are inferred from public pages; no hub publishes revenue.
- "Durability" of methods is a judgement from how each method breaks, not a measurement.
