# 3. Social channels: read by almost no one

Our team watches six channels: Telegram, LinkedIn, Discord, the web, Reddit and X. Of the 15 hubs, **none reads Telegram, Discord or LinkedIn**, one tries X and fails, and one reads Reddit. Social channels are used as **outputs** (where hubs post what they found), not as inputs.

| Channel | Hubs that read it | How | Hubs that only post to it |
|---|---|---|---|
| Web (platforms) | all 15 | hidden JSON, GraphQL, embedded JSON, HTML (report 2) | — |
| Reddit | 1: hackathon-aggregator | RSS of top weekly posts in r/hackathon, r/ethdev, r/web3, r/webdev, r/cryptocurrency, r/learnprogramming | none |
| X | 1 tries: hackathon-aggregator | RSS from 5 Nitter mirrors; all were down on 2026-12-06, 0 X items in its history | HackTrack-EU (X bot) |
| Telegram | none | — | HackList, HackTrack-EU, hackathon-aggregator |
| Discord | none | — | Hackathon Radar (bot), HackTrack-EU |
| LinkedIn | none | — | none |

## What this means for each channel

**Reddit.** The one social source with evidence of value: in hackathon-aggregator's 2026-10-19 snapshot, 26 of 54 items (48%) came from Reddit RSS, more than from Devpost (20). From our machine the same RSS URL answered 403/404 to a non-browser client, so a production reader should use Reddit's authenticated API rather than anonymous RSS.

**X.** The only attempt uses Nitter, third-party mirrors of X. Every listed instance was dead, so the code silently returns nothing. Reading X reliably means X's own developer API, whose read access is paid (check current pricing), or a third-party data provider. Nobody in this market does it, which is an opening if the cost is acceptable.

**Telegram.** Not read by any hub, but used by three of them to publish. Public channels can be read without an account through the `t.me/s/<channel>` web preview; groups and private channels need MTProto (Telethon), as our teammate's [TeleHarvest](https://github.com/SmtDcs/telegram-scraper) does. TeleHarvest is a general scraper; the hackathon-specific parts still to build are (1) a curated list of channels where hackathons are announced and (2) a classifier that decides whether a message is a hackathon announcement and extracts name, dates, prize and link.

**Discord.** Not read by any hub. Announcement channels in ecosystem servers (Solana, Ethereum, AI labs) are a common place for hackathon announcements; we did not measure how often they come first. Reading them needs a bot invited to each server, or a user account, which Discord's terms restrict.

**LinkedIn.** Not read by any hub. In our assessment its terms and technical protection make automated reading the hardest of all channels; treat it as a manual or alert-based source.

## Why this matters

The fastest refresh we could verify in code is every 4 hours (report 2.1), and no hub listens where announcements are made. A system that reads Telegram, Discord, X and Reddit and links each announcement to the platform listing that appears later would be the only one offering early warning. It would also catch events that never reach a platform at all, such as community hackathons announced only in a Telegram group.
