"""
Builds players2025.csv for research question 2.

Inputs (from kaggle.com/datasets/davidcariboo/player-scores, not submitted
because they are too large): appearances.csv, games.csv, players.csv,
player_valuations.csv, clubs.csv

Rules (decided by the author):
  - Premier League season 25-26 only (competition GB1, season 2025).
  - Goals, assists and minutes are added up over the Premier League season
    games only, excluding European competitions or cup games
  - Only outfield players with at least 900 minutes.
  - gaPer90 = (goals + assists) / minutes * 90
  - The Market value is the player's latest Transfermarkt valuation on/before
    31 May 2026, which is the end of the season
  - A player who played for two PL clubs is listed with the club he played most for
  - Expected output: for each position the trend line is placed (least squares) 
    of gaPer90 against the natural log of market value. expectedGaPer90 is the prediciton 
    for the player's value, and then the is residual = gaPer90 - expectedGaPer90 
    (positive = delivered more than predicted). The log is used because a 
    few very expensive players would otherwise dominate the line.
  - The 6 largest positive residuals are labelled "over-performer" and the 6
    largest negative residuals "under-performer" in the anomaly column.

Usage: python3 build_players.py <folder with the Kaggle csv files> players2025.csv
"""
import csv
import os
import sys
from collections import defaultdict

SEASON, LEAGUE = "2025", "GB1"
VALUE_DATE = "2026-05-31"
MIN_MINUTES = 900

folder, out_file = sys.argv[1:3]


def read(name):
    return csv.DictReader(open(os.path.join(folder, name), encoding="utf-8"))


game_ids = {g["game_id"] for g in read("games.csv")
            if g["competition_id"] == LEAGUE and g["season"] == SEASON}

clubs = {c["club_id"]: c["name"] for c in read("clubs.csv")}

totals = defaultdict(lambda: {"goals": 0, "assists": 0, "minutes": 0, "apps": 0,
                              "clubMinutes": defaultdict(int)})
names = {}
for a in read("appearances.csv"):
    if a["game_id"] not in game_ids:
        continue
    t = totals[a["player_id"]]
    mins = int(a["minutes_played"] or 0)
    t["goals"] += int(a["goals"] or 0)
    t["assists"] += int(a["assists"] or 0)
    t["minutes"] += mins
    t["apps"] += 1
    t["clubMinutes"][a["player_club_id"]] += mins
    names[a["player_id"]] = a["player_name"]

info = {p["player_id"]: p for p in read("players.csv") if p["player_id"] in totals}

latest = {}
for v in read("player_valuations.csv"):
    pid = v["player_id"]
    if pid in totals and v["date"] <= VALUE_DATE:
        if pid not in latest or v["date"] > latest[pid][0]:
            latest[pid] = (v["date"], int(float(v["market_value_in_eur"])))

rows = []
for pid, t in totals.items():
    p = info.get(pid, {})
    if p.get("position") == "Goalkeeper" or t["minutes"] < MIN_MINUTES or pid not in latest:
        continue
    club_id = max(t["clubMinutes"], key=t["clubMinutes"].get)
    value_date, value = latest[pid]
    rows.append({
        "player": p.get("name") or names[pid],
        "club": clubs.get(club_id, club_id),
        "position": p.get("position", ""),
        "subPosition": p.get("sub_position", ""),
        "dateOfBirth": (p.get("date_of_birth") or "")[:10],
        "appearances": t["apps"],
        "minutes": t["minutes"],
        "goals": t["goals"],
        "assists": t["assists"],
        "goalsAssists": t["goals"] + t["assists"],
        "gaPer90": round((t["goals"] + t["assists"]) / t["minutes"] * 90, 3),
        "marketValueEur": value,
        "marketValueMillions": round(value / 1e6, 1),
        "valueDate": value_date,
    })

# Trend line per position: gaPer90 = a + b * ln(value in millions)
import math
for pos in {r["position"] for r in rows}:
    group = [r for r in rows if r["position"] == pos]
    xs = [math.log(r["marketValueMillions"]) for r in group]
    ys = [r["gaPer90"] for r in group]
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    b = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)
    a = my - b * mx
    for r, x in zip(group, xs):
        r["expectedGaPer90"] = round(a + b * x, 3)
        r["residual"] = round(r["gaPer90"] - (a + b * x), 3)

for r in rows:
    r["anomaly"] = ""
by_residual = sorted(rows, key=lambda r: r["residual"])
for r in by_residual[:6]:
    r["anomaly"] = "under-performer"
for r in by_residual[-6:]:
    r["anomaly"] = "over-performer"

rows.sort(key=lambda r: -r["marketValueEur"])
with open(out_file, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader()
    w.writerows(rows)

print(len(rows), "players written to", out_file)
