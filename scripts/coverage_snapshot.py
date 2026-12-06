#!/usr/bin/env python3
"""Coverage snapshot: which aggregator lists which hackathon?

Reads only the aggregators' own public output (an API, an RSS/iCal feed or the
listing page they serve to every visitor). It never calls the underlying
hackathon platforms, several of which forbid automated access in their terms.

For every hub it collects:
  * the original event URLs it links to (normalised to a stable key), and
  * the event titles it shows.
The union of all hubs is the reference set. An event counts as "listed" by a
hub when its URL key or (fuzzy) title appears in that hub's output.

Limitations, also printed in the report:
  * Listing pages may show only their first page of results.
  * The union is not "every hackathon in the world"; it is everything at least
    one of these hubs shows today. A hub's score is its share of that union.
  * Hackathon Radar is matched by title against the slugs in its sitemap, which
    also includes past events, so its score is an upper bound.
  * Hubs whose public page shows only a short teaser list (Hacko,
    hackathons.space) are left out: a share would only measure page length.

Usage:  python3 scripts/coverage_snapshot.py [--out data/coverage-YYYY-MM-DD.csv]
Needs only the Python standard library.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import difflib
import html
import json
import re
import sys
import time
import urllib.parse
import urllib.request

UA = "hackathon-hub-research/1.0 (+https://github.com/; research snapshot, low volume)"
TIMEOUT = 30

# Hubs and how to read them. kind: api_hackmash | ics | rss | page | sitemap
HUBS = {
    "Hackmash": ("api_hackmash", "https://hackmash.xyz/api/hackathons?page_size=100&page={page}"),
    "hackathons-ics": ("ics", "https://terexitariusstomp.github.io/hackathons-ics/hackathons.ics"),
    "Brabble": ("rss", "https://brabble.ai/rss/all.xml"),
    "HackList": ("page", "https://hacklist.io/"),
    "HackOdds": ("page", "https://hackodds-live.vercel.app/"),
    "AllHacks": ("page", "https://www.allhacks.xyz/"),
    "Hackathon Radar": ("sitemap", "https://www.hackathonradar.com/sitemap.xml"),
}

# Platform URL patterns -> (platform, key). The key identifies one event.
PLATFORMS = [
    ("Devpost", re.compile(r"https?://([a-z0-9-]+)\.devpost\.com", re.I), lambda m: m.group(1).lower()),
    ("Devfolio", re.compile(r"https?://([a-z0-9-]+)\.devfolio\.co", re.I), lambda m: m.group(1).lower()),
    ("DoraHacks", re.compile(r"https?://dorahacks\.io/hackathon/([a-z0-9_-]+)", re.I), lambda m: m.group(1).lower()),
    ("Luma", re.compile(r"https?://(?:lu\.ma|luma\.com)/([a-z0-9_-]{4,})", re.I), lambda m: m.group(1).lower()),
    ("Unstop", re.compile(r"https?://unstop\.com/(?:hackathons|competitions|o)/[a-z0-9-]*?-?(\d{5,})", re.I), lambda m: m.group(1)),
    ("ETHGlobal", re.compile(r"https?://ethglobal\.com/events/([a-z0-9-]+)", re.I), lambda m: m.group(1).lower()),
    ("lablab", re.compile(r"https?://lablab\.(?:ai|build)/(?:event|ai-hackathons)/([a-z0-9-]+)", re.I), lambda m: m.group(1).lower()),
    ("HackQuest", re.compile(r"https?://(?:www\.)?hackquest\.io/hackathons/([a-z0-9_-]+)", re.I), lambda m: m.group(1).lower()),
    ("Kaggle", re.compile(r"https?://(?:www\.)?kaggle\.com/competitions/([a-z0-9-]+)", re.I), lambda m: m.group(1).lower()),
    ("MLH", re.compile(r"https?://(?:www\.)?mlh\.(?:io|com)/events/([a-z0-9-]+)", re.I), lambda m: m.group(1).lower()),
    ("HackerEarth", re.compile(r"https?://(?:www\.)?hackerearth\.com/challenges?/(?:hackathon|competitive|hiring)/([a-z0-9-]+)", re.I), lambda m: m.group(1).lower()),
    ("Superteam Earn", re.compile(r"https?://earn\.superteam\.fun/listing/([a-z0-9-]+)", re.I), lambda m: m.group(1).lower()),
    ("TAIKAI", re.compile(r"https?://taikai\.network/[a-z0-9_-]+/hackathons/([a-z0-9_-]+)", re.I), lambda m: m.group(1).lower()),
    ("Hack2skill", re.compile(r"https?://(?:vision\.)?hack2skill\.com/event/([a-z0-9_-]+)", re.I), lambda m: m.group(1).lower()),
]
SKIP_LUMA = {"discover", "signin", "create", "home", "user", "calendar", "pricing", "explore", "event", "terms", "privacy", "ios", "android"}

STOP = set("the a an of and for in on at to by with x hackathon hackathons hack 2026 2027 edition online global".split())


def fetch(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "*/*"})
    with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
        return r.read().decode("utf-8", "replace")


def norm_title(t: str) -> str:
    t = html.unescape(t).lower()
    t = re.sub(r"[^a-z0-9ğüşöçıİ]+", " ", t)
    return " ".join(w for w in t.split() if w not in STOP)


def url_keys(text: str) -> dict[str, str]:
    """Return {platform:key -> platform} for every platform event URL in text."""
    text = text.replace("\\/", "/").replace("\\u002F", "/")
    out: dict[str, str] = {}
    for name, rx, keyf in PLATFORMS:
        for m in rx.finditer(text):
            k = keyf(m)
            if name == "Luma" and k in SKIP_LUMA:
                continue
            if name == "Devpost" and k in {"www", "info", "help", "secure", "api", "blog", "d112y698adiu2z"}:
                continue
            if name == "Devfolio" and k in {"www", "api", "guide", "blog", "assets"}:
                continue
            out[f"{name}:{k}"] = name
    return out


def read_hub(name: str, kind: str, url: str) -> dict:
    """Return {'urls': {key: platform}, 'titles': set(), 'items': [(title, key|None)]}."""
    urls: dict[str, str] = {}
    titles: set[str] = set()
    items: list[tuple[str, str | None]] = []
    if kind == "api_hackmash":
        page = 1
        while True:
            d = json.loads(fetch(url.format(page=page)))
            for it in d.get("items", []):
                ks = url_keys(it.get("url") or "")
                k = next(iter(ks), None)
                urls.update(ks)
                titles.add(norm_title(it.get("title", "")))
                items.append((it.get("title", ""), k))
            if page * d.get("page_size", 100) >= d.get("total", 0) or not d.get("items"):
                break
            page += 1
            time.sleep(1)
    elif kind == "ics":
        text = fetch(url).replace("\r\n ", "").replace("\n ", "")
        for ev in text.split("BEGIN:VEVENT")[1:]:
            s = re.search(r"^SUMMARY[^:]*:(.*)$", ev, re.M)
            u = re.search(r"^URL[^:]*:(.*)$", ev, re.M)
            title = s.group(1).strip().replace("\\,", ",") if s else ""
            ks = url_keys(u.group(1) if u else ev)
            urls.update(ks)
            titles.add(norm_title(title))
            items.append((title, next(iter(ks), None)))
    elif kind == "rss":
        text = fetch(url)
        for it in re.findall(r"<item>(.*?)</item>", text, re.S):
            t = re.search(r"<title>(?:<!\[CDATA\[)?(.*?)(?:\]\]>)?</title>", it, re.S)
            title = html.unescape(t.group(1)).strip() if t else ""
            ks = url_keys(html.unescape(it))
            urls.update(ks)
            titles.add(norm_title(title))
            items.append((title, next(iter(ks), None)))
    elif kind == "page":
        text = fetch(url)
        urls.update(url_keys(text))
        for t in re.findall(r"<h[234][^>]*>([^<]{5,120})</h[234]>", text):
            titles.add(norm_title(t))
        for t in re.findall(r'"(?:title|name)":"([^"]{5,120})"', text.replace('\\"', '"')):
            titles.add(norm_title(t))
        items = [("", k) for k in urls]
    elif kind == "sitemap":
        text = fetch(url)
        subs = re.findall(r"<loc>([^<]+)</loc>", text)
        locs: list[str] = []
        for sm in [s for s in subs if s.endswith(".xml")][:20]:
            try:
                locs += re.findall(r"<loc>([^<]+)</loc>", fetch(sm))
                time.sleep(1)
            except Exception:
                pass
        locs += [s for s in subs if not s.endswith(".xml")]
        for loc in locs:
            m = re.search(r"/database/hackathon/([^/?#]+)", loc)
            if m:
                titles.add(norm_title(m.group(1).replace("-", " ")))
    titles.discard("")
    return {"urls": urls, "titles": titles, "items": items}


def title_hit(t: str, pool: set[str]) -> bool:
    if not t or len(t) < 4:
        return False
    if t in pool:
        return True
    toks = set(t.split())
    for p in pool:
        if not p:
            continue
        if t in p or p in t and len(p) > 8:
            return True
        pt = set(p.split())
        if toks and pt and len(toks & pt) / max(len(toks), len(pt)) >= 0.8:
            return True
    return difflib.get_close_matches(t, list(pool), n=1, cutoff=0.88) != []


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=f"data/coverage-{dt.date.today().isoformat()}.csv")
    args = ap.parse_args()

    hubs: dict[str, dict] = {}
    for name, (kind, url) in HUBS.items():
        try:
            hubs[name] = read_hub(name, kind, url)
            print(f"{name:18} {len(hubs[name]['urls']):5} event URLs  {len(hubs[name]['titles']):5} titles", file=sys.stderr)
        except Exception as e:  # keep going: one broken hub must not stop the snapshot
            print(f"{name:18} FAILED: {e}", file=sys.stderr)
        time.sleep(1)

    # Reference set: every platform event URL any hub links to, with a title when known.
    ref: dict[str, dict] = {}
    for name, h in hubs.items():
        for title, k in h["items"]:
            if k and k not in ref:
                ref[k] = {"platform": k.split(":", 1)[0], "title": title}
            elif k and title and not ref[k]["title"]:
                ref[k]["title"] = title
        for k, plat in h["urls"].items():
            ref.setdefault(k, {"platform": plat, "title": ""})
    # Items a feed lists without a platform URL (RSS/iCal/API only; page headings are too noisy):
    # merge into an existing event by title, else add as their own event.
    for name, (kind, _) in HUBS.items():
        if name not in hubs or kind not in ("api_hackmash", "ics", "rss"):
            continue
        for title, k in hubs[name]["items"]:
            nt = norm_title(title)
            if k or not nt:
                continue
            pool = {norm_title(r["title"]) for r in ref.values() if r["title"]}
            if not title_hit(nt, pool):
                ref[f"title:{nt}"] = {"platform": "unknown (no platform link)", "title": title}

    names = list(hubs)
    rows = []
    for k, r in sorted(ref.items()):
        nt = norm_title(r["title"])
        row = {"key": k, "platform": r["platform"], "title": r["title"]}
        for n in names:
            h = hubs[n]
            row[n] = int(k in h["urls"] or title_hit(nt, h["titles"]))
        row["listed_by"] = sum(row[n] for n in names)
        rows.append(row)

    with open(args.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["key", "platform", "title", *names, "listed_by"])
        w.writeheader()
        w.writerows(rows)

    total = len(rows)
    print(f"\nReference set: {total} events (union of all hubs)\n")
    print(f"{'hub':18} {'listed':>7} {'share':>6}")
    for n in sorted(names, key=lambda n: -sum(r[n] for r in rows)):
        c = sum(r[n] for r in rows)
        print(f"{n:18} {c:7} {c / total:6.0%}")
    only1 = sum(1 for r in rows if r["listed_by"] == 1)
    print(f"\nEvents listed by only one hub: {only1} ({only1 / total:.0%})")
    by_plat: dict[str, int] = {}
    for r in rows:
        by_plat[r["platform"]] = by_plat.get(r["platform"], 0) + 1
    print("By platform:", ", ".join(f"{p} {c}" for p, c in sorted(by_plat.items(), key=lambda x: -x[1])))
    print("\nShare per platform (rows: platform of the event, columns: hubs)")
    plats = [p for p, _ in sorted(by_plat.items(), key=lambda x: -x[1])]
    print(f"{'platform':26}{'n':>5} " + " ".join(f"{n[:10]:>10}" for n in names))
    for p in plats:
        sub = [r for r in rows if r["platform"] == p]
        print(f"{p[:26]:26}{len(sub):5} " + " ".join(f"{sum(r[n] for r in sub) / len(sub):10.0%}" for n in names))
    print(f"\nWrote {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
