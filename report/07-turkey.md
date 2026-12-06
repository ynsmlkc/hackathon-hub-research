# 7. Turkey: a gap every hub leaves open

None of the 15 hubs reads a Turkish source. Across Hackmash's full API (568 records), the hackathons-ics feed and Brabble's RSS we found no event located in Turkey, only one Turkish-language online talk. The exceptions come through Luma: HackTrack-EU listed a Codex Community hackathon in Şişli, and Hackathon Radar's homepage showed one Istanbul event because it localises "near you" by the visitor's IP. Turkish hackathons are announced on local platforms that nobody aggregates.

All checks below were made on 2026-12-06.

| Source | What it lists | How the data is exposed | robots.txt | Status |
|---|---|---|---|---|
| [Coderspace](https://coderspace.io/etkinlikler) | Hackathons, coding contests, talent programmes | schema.org `Event` JSON-LD blocks on the listing page | allows `/etkinlikler`; disallows `/events/api/` | Live hackathons seen: ING Hubs Türkiye Agentic AI Hackathon, LEVEL UP AI ROKETSAN Yapay Zekâ Hackathonu, Mobven Young Talent AI Hackathon, FinTech Hackathon: Hack the Idea, Bi-ThonGO Web3 Hackathon |
| [Techcareer.net](https://www.techcareer.net/hackathon) | Hackathons and hiring challenges | Next.js `__NEXT_DATA__` with `openEvents` / `closedEvents` (Strapi-style `data/meta/pagination`); separate `sitemap-events.xml` | allows | 0 open, 64 past hackathons (e.g. AI Builder Challenge V2, Bursa Büyükşehir Belediyesi Akıllı Şehir Hackathonu) |
| [Patika.dev](https://www.patika.dev) | Employer-branded bootcamps and hackathons | pages | disallows `/api/` | e.g. Grid Up Hackathon |
| [Bilişim Vadisi](https://www.bilisimvadisi.com.tr) | Tech park hackathon series | WordPress pages, sitemap | allows all | news-style announcements |
| [TEKNOFEST](https://www.teknofest.org/tr/yarismalar/) | National technology competitions | pages, sitemap | allows | yearly cycle; needs a modern TLS client |
| [Kommunity](https://kommunity.com) | Community events | public JSON at `api.kommunity.com/api/v1/events` | self-documented | answers, but the search parameter seemed ignored; needs more work |
| [Luma Istanbul](https://luma.com/istanbul) | City tech events | Luma discover feed (report 2.4) | see Luma | HackTrack-EU listed a Codex Community hackathon in Şişli |
| [Eventbrite Turkey](https://www.eventbrite.com/d/turkey/hackathon/) | Events tagged hackathon | JSON-LD | not checked | mixed quality |

Checked and rejected:

- **Youthall** `/tr/hackathon/` returns 404; the site no longer has a hackathon section.
- **hackathonturkiye.com** now hosts a gambling site. Do not link to it.
- **Turkcell Geleceği Yazanlar** URL returned 404.

## Recommendation

Coderspace and Techcareer are the two most valuable Turkish sources and both expose structured data inside their public pages, which is the least intrusive method. Add Kommunity once its API is understood, and Luma Istanbul and Ankara through the discover feed. University club pages and Telegram/WhatsApp groups are where many student hackathons are announced; those belong to the social collectors.
