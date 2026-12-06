# 4. Business models

Only one hub sells the hackathon list itself to participants. The ones that earn money mostly give the list away and charge **organisers, sponsors or recruiters**. No hub publishes revenue figures, so this is a map of models, not of their size.

| Model | Who pays | Hubs | Evidence |
|---|---|---|---|
| Sponsor and organiser data (B2B) | companies sponsoring or running hackathons | Hackathon Radar | Pro Plus adds organiser contacts; Enterprise adds the sponsorship dataset, sponsor contacts and API ([pricing](https://www.hackathonradar.com/pricing)); MCP tools `get_competitor_sponsors` (paid) and `get_sponsor_contacts` (enterprise) |
| Participant subscription (B2C) | hackers | Hackathon Radar (Dev Pro), Hackamaps | Radar's free plan shows only the next 7 days; full calendar, alerts and CSV export are paid. Hackamaps: Premium $10/month or $100/year, "Elite" lifetime $49 |
| Featured listings | organisers | Hackathon Radar, Brabble, Hackamaps; HackList free for now | "Feature your hackathon"; "sponsored/featured" markers in Brabble's page |
| Lead generation for another business | the owner's main business | Hack Events (Rockstar Recruiting AG), Hackathon.com (BeMyApp) | Hack Events: "financed by partnerships, never a paywall", with sponsored hiring slots; Hackathon.com links every event to BeMyApp's corporate services |
| API / integration access | developers, companies | Hackathon Radar | REST API, webhooks and Google Sheets sync on paid plans |
| Affiliate links | third-party brands | Hackathon Radar | NordVPN, Incogni, Interview Cake, CodeCrafters links on the page |
| Audience building first | — | HackList, Brabble | Free access with email capture, Telegram channel, organiser submissions |
| None | — | HackOdds, EntrantHub, Hackmash, Hacko, AllHacks (ad slot only), open-source bots | Side and open-source projects |

## Notes

- **Dark pattern at Hackamaps.** The upgrade box shows "Last spot taken N m ago"; in the shipped JS bundle that number is `Math.floor(Math.random()*9+8)`, i.e. random. The "early-pricing spots" counter comes from a Stripe stats function with a fallback. We should not copy this.
- **Data is the asset, not the list.** Radar's most expensive tiers sell what the list reveals about the market (who sponsors what, competitor sponsors, organiser contacts). The same data our system will collect has that value.
- **Free-to-reader is the norm.** Every hub except Hackamaps shows the core list for free. Charging participants for the list alone would be hard.
- **Recruiting and agencies subsidise listings.** Two hubs exist to feed a recruiting firm and an events agency. A hub can be a marketing channel for another service.
