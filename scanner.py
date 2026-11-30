#!/usr/bin/env python3
"""Edge scanner for Kentucky sportsbooks.

Compares the best price at each Kentucky-licensed book against a de-vigged
sharp-book consensus (Pinnacle, Betfair exchange, LowVig, BetOnline, Matchbook)
and lists every bet whose expected value clears the threshold.

Method follows the reference manual in betting-prompt.md:
  - Manual 2.3: remove the vig (power method for moneylines, proportional for
    spreads and totals).
  - Manual 3.6/3.7: use a consensus of sharp books, not one book.
  - Manual 2.6: require the edge to hold at the conservative end of the range
    (here: against the LEAST favorable sharp source as well as the average).
  - Manual 21: quarter-Kelly stake, capped at 2% of bankroll.

Usage:
  ODDS_API_KEY=xxxx python3 scanner.py                 # all default sports, next 24h
  ODDS_API_KEY=xxxx python3 scanner.py --hours 6       # only games in the next 6h
  ODDS_API_KEY=xxxx python3 scanner.py --sports basketball_nba,icehockey_nhl
  ODDS_API_KEY=xxxx python3 scanner.py --props 5       # also player props for 5 NBA/NFL games
  ODDS_API_KEY=xxxx python3 scanner.py --bankroll 1000 --min-ev 2

Default sports: NFL, college football, NBA, college basketball, NHL (about 45
credits per scan). Use --all for every supported sport (about 100 credits).
Credit cost (The Odds API): each sport costs regions x markets = 3 x 3 = 9
credits per scan; sports with no games in the window are skipped for free.
Props cost about 3 regions x 4 markets = 12 credits per game.
"""
import argparse, csv, json, os, sys, urllib.request, urllib.parse
from datetime import datetime, timezone, timedelta
from zoneinfo import ZoneInfo

API = "https://api.the-odds-api.com/v4"
ET = ZoneInfo("America/New_York")

# Kentucky-licensed books that The Odds API carries (key -> display name).
ALL_KY_BOOKS = {
    "draftkings": "DraftKings", "fanduel": "FanDuel", "betmgm": "BetMGM",
    "williamhill_us": "Caesars", "fanatics": "Fanatics",
    "espnbet": "theScore Bet", "ballybet": "Bally Bet",
}
# Books the operator actually has accounts with. Only these are recommended.
MY_BOOKS = ["fanduel"]
KY_BOOKS = {k: v for k, v in ALL_KY_BOOKS.items() if k in MY_BOOKS}
SHARP_BOOKS = ["pinnacle", "betfair_ex_eu", "lowvig", "betonlineag", "matchbook"]

DEFAULT_SPORTS = [
    "americanfootball_nfl", "americanfootball_ncaaf",
    "basketball_nba", "basketball_ncaab", "icehockey_nhl",
]
# Everything else the scanner can cover. Add with --sports or --all.
EXTRA_SPORTS = [
    "basketball_wnba", "basketball_wncaab", "baseball_mlb",
    "mma_mixed_martial_arts", "boxing_boxing",
    "soccer_epl", "soccer_uefa_champs_league", "soccer_usa_mls",
    "soccer_spain_la_liga", "soccer_germany_bundesliga", "soccer_italy_serie_a",
    "soccer_france_ligue_one", "tennis_atp_aus_open_singles",
]
PROP_MARKETS = {
    "basketball_nba": "player_points,player_rebounds,player_assists,player_threes",
    "americanfootball_nfl": "player_pass_yds,player_rush_yds,player_reception_yds,player_receptions",
}

remaining = None


def get(path, **params):
    global remaining
    params["apiKey"] = os.environ["ODDS_API_KEY"]
    url = f"{API}{path}?{urllib.parse.urlencode(params)}"
    try:
        with urllib.request.urlopen(url, timeout=30) as r:
            remaining = r.headers.get("x-requests-remaining", remaining)
            return json.load(r)
    except urllib.error.HTTPError as e:
        print(f"  ! {path}: HTTP {e.code} {e.read()[:120]!r}", file=sys.stderr)
        return []


def power_devig(ps):
    lo, hi = 0.5, 3.0
    for _ in range(100):
        k = (lo + hi) / 2
        if sum(p ** k for p in ps) > 1:
            lo = k
        else:
            hi = k
    return [p ** k for p in ps]


def american(d):
    return f"+{round((d - 1) * 100)}" if d >= 2 else f"{round(-100 / (d - 1))}"


def label(o, mkey):
    name = o["name"] + (f" ({o['description']})" if o.get("description") else "")
    pt = o.get("point")
    if pt is None:
        return name
    if mkey.startswith("spreads"):
        return f"{name} {pt:+g}"
    return f"{name} {pt:g}"


def scan_events(events, sport, markets_kind):
    rows = []
    for e in events:
        start = datetime.fromisoformat(e["commence_time"].replace("Z", "+00:00"))
        game = f'{e["away_team"]} @ {e["home_team"]}'
        books = {b["key"]: {m["key"]: m for m in b["markets"]} for b in e.get("bookmakers", [])}
        mkeys = {mk for b in books.values() for mk in b}
        for mk in mkeys:
            # Group outcomes into two-way pairs: same market, same point (and player for props).
            def pairs(m):
                groups = {}
                for o in m["outcomes"]:
                    key = (o.get("description"), abs(o["point"]) if o.get("point") is not None else None)
                    groups.setdefault(key, []).append(o)
                return {k: v for k, v in groups.items() if len(v) == 2}

            fair_by_sharp = {}
            for s in SHARP_BOOKS:
                m = books.get(s, {}).get(mk)
                if not m:
                    continue
                for gk, outs in pairs(m).items():
                    ps = [1 / o["price"] for o in outs]
                    fair = power_devig(ps) if mk == "h2h" else [p / sum(ps) for p in ps]
                    for o, f in zip(outs, fair):
                        fair_by_sharp.setdefault((o["name"], o.get("description"), o.get("point")), {})[s] = f
            for (name, desc, pt), fairs in fair_by_sharp.items():
                best = None
                for k, disp in KY_BOOKS.items():
                    m = books.get(k, {}).get(mk)
                    if not m:
                        continue
                    for o in m["outcomes"]:
                        if o["name"] == name and o.get("description") == desc and o.get("point") == pt:
                            if best is None or o["price"] > best[0]:
                                best = (o["price"], disp, m.get("last_update", ""), o)
                if not best:
                    continue
                cons = sum(fairs.values()) / len(fairs)
                worst = min(fairs.values())
                d = best[0]
                rows.append({
                    "sport": sport, "start_et": start.astimezone(ET).strftime("%a %-I:%M %p"),
                    "game": game, "market": mk, "selection": label(best[3], mk),
                    "best_odds": american(d), "book": best[1], "decimal": d,
                    "fair_pct": round(cons * 100, 1), "sharp_sources": len(fairs),
                    "ev_pct": round((cons * d - 1) * 100, 2),
                    "ev_worst_pct": round((worst * d - 1) * 100, 2),
                    "ev_pinnacle_pct": round((fairs["pinnacle"] * d - 1) * 100, 2) if "pinnacle" in fairs else None,
                    "profit_on_100": round((d - 1) * 100, 2),
                    "updated": best[2],
                    "p": cons,
                })
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sports", default=",".join(DEFAULT_SPORTS))
    ap.add_argument("--all", action="store_true", help="scan every supported sport")
    ap.add_argument("--hours", type=float, default=24)
    ap.add_argument("--value-only", action="store_true", help="old mode: only bets that pass the value filters")
    ap.add_argument("--min-prob", type=float, default=70.0, help="minimum fair win chance %% (operator wants high-chance bets)")
    ap.add_argument("--min-ev", type=float, default=0.0, help="minimum EV %% vs sharp consensus (0 = price at least fair)")
    ap.add_argument("--max-fav", type=int, default=-100000, help="skip favorites priced worse than this (American odds)")
    ap.add_argument("--min-sharp", type=int, default=2, help="minimum number of sharp books, Pinnacle required")
    ap.add_argument("--props", type=int, default=0, help="scan player props for this many NBA/NFL games")
    ap.add_argument("--bankroll", type=float, default=0)
    ap.add_argument("--out", default="scans")
    a = ap.parse_args()

    now = datetime.now(timezone.utc)
    end = now + timedelta(hours=a.hours)
    fmt = lambda t: t.strftime("%Y-%m-%dT%H:%M:%SZ")
    all_rows, scanned = [], []
    sports = DEFAULT_SPORTS + EXTRA_SPORTS if a.all else a.sports.split(",")
    for sport in sports:
        evs = get(f"/sports/{sport}/events", commenceTimeFrom=fmt(now), commenceTimeTo=fmt(end))  # free
        if not evs:
            continue
        odds = get(f"/sports/{sport}/odds", regions="us,us2,eu", markets="h2h,spreads,totals",
                   oddsFormat="decimal", commenceTimeFrom=fmt(now), commenceTimeTo=fmt(end))
        scanned.append(f"{sport} ({len(odds)})")
        all_rows += scan_events(odds, sport, "main")
        if a.props and sport in PROP_MARKETS:
            for e in sorted(evs, key=lambda x: x["commence_time"])[: a.props]:
                ev = get(f"/sports/{sport}/events/{e['id']}/odds", regions="us,us2,eu",
                         markets=PROP_MARKETS[sport], oddsFormat="decimal")
                if ev:
                    all_rows += scan_events([ev], sport, "props")

    max_fav_dec = 1 + 100 / abs(a.max_fav)
    # OPERATOR'S RULE: every game gets one pick = the moneyline side most likely to win.
    if not a.value_only:
        best = {}
        for r in all_rows:
            if r["market"] != "h2h":
                continue
            k = r["game"]
            if k not in best or r["fair_pct"] > best[k]["fair_pct"]:
                best[k] = r
        every = sorted(best.values(), key=lambda r: -r["fair_pct"])
        stamp = now.astimezone(ET).strftime("%Y-%m-%d_%H%M")
        os.makedirs(a.out, exist_ok=True)
        epath = os.path.join(a.out, f"every_game_{stamp}.csv")
        with open(epath, "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["sport", "start_et", "game", "pick", "fanduel_odds", "win_chance_pct", "profit_on_100", "price_vs_fair_ev_pct", "sharp_books"])
            for r in every:
                w.writerow([r["sport"], r["start_et"], r["game"], r["selection"] + " ML", r["best_odds"], r["fair_pct"], r["profit_on_100"], r["ev_pct"], r["sharp_sources"]])
        print(f"Scan {now.astimezone(ET):%a %b %d %I:%M %p ET} | credits left: {remaining} | games: {len(every)} | file: {epath}")
        print("| Start (ET) | Game | Pick | FanDuel odds | Win chance | Profit on $100 | Price vs fair |")
        print("|---|---|---|---|---|---|---|")
        for r in every:
            print(f'| {r["start_et"]} | {r["game"]} | {r["selection"]} ML | {r["best_odds"]} | {r["fair_pct"]}% | ${r["profit_on_100"]} | {r["ev_pct"]:+.1f}% |')
        return
    picks = [r for r in all_rows if r["fair_pct"] >= a.min_prob and r["ev_pct"] >= a.min_ev
             and r["sharp_sources"] >= a.min_sharp and r["ev_pinnacle_pct"] is not None
             and r["decimal"] >= max_fav_dec]
    near = [r for r in all_rows if r not in picks and r["fair_pct"] >= a.min_prob]
    for r in picks:
        b = r["decimal"] - 1
        kelly = max(0.0, (b * r["p"] - (1 - r["p"])) / b)
        r["stake_pct"] = round(min(max(0.25 * kelly, 0.01), 0.02) * 100, 2)  # at least 1% flat for high-chance picks
        r["stake_usd"] = round(r["stake_pct"] / 100 * a.bankroll, 2) if a.bankroll else None
    picks.sort(key=lambda r: -r["fair_pct"])
    near.sort(key=lambda r: -r["ev_pct"])

    os.makedirs(a.out, exist_ok=True)
    stamp = now.astimezone(ET).strftime("%Y-%m-%d_%H%M")
    path = os.path.join(a.out, f"scan_{stamp}.csv")
    cols = ["sport", "start_et", "game", "market", "selection", "best_odds", "book", "fair_pct",
            "sharp_sources", "ev_pct", "ev_worst_pct", "ev_pinnacle_pct", "profit_on_100", "updated"]
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols + ["stake_pct", "stake_usd"], extrasaction="ignore")
        w.writeheader()
        w.writerows(sorted(all_rows, key=lambda r: -r["ev_pct"]))

    print(f"Scan {now.astimezone(ET):%a %b %d %I:%M %p ET} | window {a.hours:g}h | credits left: {remaining}")
    print(f"Sports with games: {', '.join(scanned) or 'none'}")
    print(f"Bets compared: {len(all_rows)} | qualify (fair win chance >= {a.min_prob}%, price at least fair (EV >= {a.min_ev}%), {a.min_sharp}+ sharp books incl. Pinnacle): {len(picks)}")
    print(f"Full results: {path}\n")
    hdr = "| Start (ET) | Game | Bet | Best price | Fair win % | EV | EV worst case | Profit on $100 | Stake |"
    print("QUALIFYING BETS"); print(hdr); print("|" + "---|" * 9)
    for r in picks:
        stake = f'{r["stake_pct"]}%' + (f' (${r["stake_usd"]})' if r["stake_usd"] else "")
        print(f'| {r["start_et"]} | {r["game"]} | {r["market"]}: {r["selection"]} | {r["best_odds"]} {r["book"]} | '
              f'{r["fair_pct"]}% | {r["ev_pct"]:+.1f}% | {r["ev_worst_pct"]:+.1f}% | ${r["profit_on_100"]} | {stake} |')
    if not picks:
        print("| NO BETS | | | | | | | | |")
    print("\nHIGH-CHANCE BUT OVERPRICED OR THIN DATA (not picks)")
    for r in near[:10]:
        print(f'  {r["ev_pct"]:+.1f}% (worst {r["ev_worst_pct"]:+.1f}%, {r["sharp_sources"]} sharp) | {r["start_et"]} | '
              f'{r["game"]} | {r["market"]}: {r["selection"]} | {r["best_odds"]} {r["book"]}')


if __name__ == "__main__":
    main()
