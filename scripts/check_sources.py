#!/usr/bin/env python3
"""Health check for the endpoints in data/sources.csv.

Sends ONE request per source (at most), 1.5 s apart, and reports whether the
endpoint still answers with the data shape the aggregators rely on.

By default it skips sources whose terms forbid automated access, whose
robots.txt disallows the path, or which need a login or key. Pass --all to
include those anyway (your responsibility; read data/sources.csv first).

Usage:
    python3 scripts/check_sources.py            # polite default
    python3 scripts/check_sources.py --all      # include restricted sources
Writes data/source-health-YYYY-MM-DD.csv and prints a Markdown table.
Standard library only.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import pathlib
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
UA = "hackathon-hub-research/1.0 (source health check; one request per source)"

# id -> (probe URL, expected shape). Shapes: json | json:<key> | text:<marker>
PROBES = {
    "devpost": ("https://devpost.com/api/hackathons?status[]=open&page=1", "json:hackathons"),
    "dorahacks": ("https://dorahacks.io/api/v1/hub/hackathons?status=ongoing&page=1&page_size=5", "json"),
    "unstop": ("https://unstop.com/api/public/opportunity/search-result?opportunity=hackathons&page=1&per_page=5&oppstatus=open", "json:data"),
    "hackerearth": ("https://www.hackerearth.com/api/community/challenges/compete/", "json"),
    "hack2skill": ("https://hack2skill.com/api/v1/innovator/public/event/list?page=1&records=5", "json"),
    "commudle": ("https://json.commudle.com/api/v2/hackathons/public/all_hackathons?when=future", "json"),
    "devnovate": ("https://devnovate.co/api/v1/events", "json"),
    "akindo": ("https://api.akindo.io/public/hackathons?page=1", "json"),
    "hackclub": ("https://hackathons.hackclub.com/api/events/upcoming", "json"),
    "mlh": ("https://www.mlh.com/events", "text:data-page"),
    "lablab": ("https://lablab.ai/ai-hackathons", "text:hackathon"),
    "hackerrank": ("https://www.hackerrank.com/rest/contests/upcoming?offset=0&limit=5", "json"),
    "hackster": ("https://www.hackster.io/contests", "text:ContestsPage"),
    "reskilll": ("https://reskilll.com/allhacks", "text:hack"),
    "techgig": ("https://techgig.com/quizzes?per_page=5&contest_type=hackathon", "json"),
    "whereuelevate": ("https://api.whereuelevate.com/internity/api/v1/drills/search?drillCategory=HACKATHON&drillId=all&limit=5&mode=all&offset=0&order=DESC&status=all&type=all&isActive=true&hideFromUserListing=false", "json"),
    "angelhack": ("https://angelhack.com/events/", "text:event"),
    "hackathoncom": ("https://www.hackathon.com/", "text:/event/"),
    "luma_discover": ("https://api.lu.ma/discover/bootstrap-page", "json"),
    "kaggle_official": ("https://www.kaggle.com/api/v1/competitions/list", "json"),
    "zindi": ("https://api.zindi.world/v1/competitions?status=open&page=0&per_page=5", "json"),
    "drivendata": ("https://www.drivendata.org/competitions/", "text:competition"),
    "superteam": ("https://earn.superteam.fun/api/listings/", "json"),
    "gitcoin": ("https://gitcoin.co/api/v0.1/bounties/", "json"),
    "github_search": ("https://api.github.com/search/repositories?q=topic:hackathon&per_page=1", "json:items"),
    "reddit": ("https://www.reddit.com/r/hackathon/top.rss?t=week", "text:<entry"),
    "x_nitter": ("https://nitter.privacydev.net/search/rss?q=hackathon&f=tweets", "text:<item"),
    "agg_hackevents": ("https://www.hackevents.net/api/events?country=de&q=hackathon&limit=1", "json:events"),
    "agg_hackmash": ("https://hackmash.xyz/api/hackathons?page_size=1", "json:items"),
    "agg_hackathons_ics": ("https://terexitariusstomp.github.io/hackathons-ics/hackathons.ics", "text:BEGIN:VEVENT"),
    "agg_brabble": ("https://brabble.ai/rss/all.xml", "text:<item"),
    "tr_coderspace": ("https://coderspace.io/etkinlikler", "text:application/ld+json"),
    "tr_techcareer": ("https://www.techcareer.net/hackathon", "text:__NEXT_DATA__"),
    "tr_bilisimvadisi": ("https://www.bilisimvadisi.com.tr", "text:ackathon"),
    "tr_teknofest": ("https://www.teknofest.org/tr/yarismalar/", "text:TEKNOFEST"),
    "tr_kommunity": ("https://api.kommunity.com/api/v1/events", "json:data"),
}


def restricted(row: dict) -> str | None:
    if row["terms_on_automation"] == "prohibits_automation":
        return "terms prohibit automation"
    if row["terms_on_automation"] == "unreadable":
        return "terms behind bot protection"
    r = row["robots_txt"].lower()
    if r.startswith("disallows") and "only" not in r:
        return "robots.txt disallows the path"
    a = row["auth"].lower()
    if not a.startswith("none") and any(w in a for w in ("key", "login", "account", "paid")):
        return "needs a key or account"
    return None


def _get(url: str) -> tuple[int, str, str]:
    """GET with redirects (incl. 308). Falls back to curl when the local TLS stack is too old."""
    for _ in range(5):
        req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json, text/html;q=0.9, */*;q=0.5"})
        try:
            with urllib.request.urlopen(req, timeout=25) as r:
                return r.status, r.headers.get("Content-Type", ""), r.read(3_000_000).decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            if e.code in (301, 302, 303, 307, 308) and e.headers.get("Location"):
                url = urllib.parse.urljoin(url, e.headers["Location"])
                continue
            raise
        except urllib.error.URLError as e:
            if "SSL" not in str(e) or not shutil.which("curl"):
                raise
            out = subprocess.run(["curl", "-sL", "-m", "25", "-A", UA, "-w", "\n%{http_code} %{content_type}", url],
                                 capture_output=True, text=True, errors="replace")
            body, _, meta = out.stdout.rpartition("\n")
            code, _, ctype = meta.partition(" ")
            if not code.isdigit() or code == "000":
                raise
            if int(code) >= 400:
                raise urllib.error.HTTPError(url, int(code), "curl", {}, None)
            return int(code), ctype, body
    raise urllib.error.URLError("too many redirects")


def probe(url: str, shape: str) -> dict:
    t0 = time.monotonic()
    try:
        code, ctype, body = _get(url)
    except urllib.error.HTTPError as e:
        return {"http": e.code, "ok": False, "detail": f"HTTP {e.code}", "ms": int((time.monotonic() - t0) * 1000), "bytes": 0}
    except Exception as e:  # DNS, TLS, timeout
        return {"http": 0, "ok": False, "detail": type(e).__name__ + ": " + str(e)[:60], "ms": int((time.monotonic() - t0) * 1000), "bytes": 0}
    ms = int((time.monotonic() - t0) * 1000)
    ok, detail = True, "shape ok"
    if shape.startswith("json"):
        try:
            data = json.loads(body)
            key = shape.partition(":")[2]
            if key and not (isinstance(data, dict) and key in data):
                ok, detail = False, f"JSON without '{key}'"
        except ValueError:
            ok, detail = False, f"not JSON ({ctype.split(';')[0]})"
    else:
        marker = shape.partition(":")[2]
        if marker not in body:
            ok, detail = False, f"marker '{marker}' missing"
    return {"http": code, "ok": ok, "detail": detail, "ms": ms, "bytes": len(body)}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--all", action="store_true", help="also probe restricted sources")
    ap.add_argument("--out", default=str(ROOT / "data" / f"source-health-{dt.date.today().isoformat()}.csv"))
    args = ap.parse_args()

    rows = list(csv.DictReader(open(ROOT / "data" / "sources.csv", encoding="utf-8")))
    results = []
    for row in rows:
        sid = row["id"]
        if sid not in PROBES:
            results.append({"id": sid, "name": row["name"], "status": "no probe", "http": "", "ms": "", "bytes": "", "detail": "POST/GraphQL, templated URL or page-only source"})
            continue
        why = restricted(row)
        if why and not args.all:
            results.append({"id": sid, "name": row["name"], "status": "skipped", "http": "", "ms": "", "bytes": "", "detail": why})
            continue
        url, shape = PROBES[sid]
        r = probe(url, shape)
        results.append({"id": sid, "name": row["name"], "status": "up" if r["ok"] else "down", **{k: r[k] for k in ("http", "ms", "bytes", "detail")}})
        print(f"{sid:20} {results[-1]['status']:5} {r['http']} {r['detail']}", file=sys.stderr)
        time.sleep(1.5)

    with open(args.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["id", "name", "status", "http", "ms", "bytes", "detail"])
        w.writeheader()
        w.writerows(results)

    print("| Source | Status | HTTP | Detail |\n|---|---|---|---|")
    for r in results:
        print(f"| {r['name']} | {r['status']} | {r['http']} | {r['detail']} |")
    up = sum(r["status"] == "up" for r in results)
    down = sum(r["status"] == "down" for r in results)
    print(f"\n{up} up, {down} down, {len(results) - up - down} skipped or not probed. Wrote {args.out}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
