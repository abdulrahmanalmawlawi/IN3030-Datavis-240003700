"""
Builds premierLeague.csv for research question 1.

Input: the season files E0_2000.csv ... E0_2019.csv from
https://www.football-data.co.uk/englandm.php (each file named by the year the
season starts, so E0_2000.csv is 2000-01).

Rules (decided by the author):
  - Seasons 2000-01 to 2009-10 form the "2000s" and 2010-11 to 2019-20 the "2010s".
  - The pre-match favourite is decided from the betting odds. For each match the
    pre-match home-win and away-win odds of every bookmaker listed in the file
    are averaged, and the team with the lower average odds is the favourite.
    Draw odds are not used to pick the favourite.
  - Market summary columns (Avg, Max, BbAv, BbMx) and closing odds (columns
    ending in C, e.g. B365CH) are not used, so every season uses the same kind
    of odds.
  - outcome is "favourite won", "draw" or "underdog won". If both teams have
    exactly the same average odds there is no favourite, and outcome is
    "no favourite".

Usage: python3 build_premierleague.py <folder with E0_YYYY.csv files> premierLeague.csv
"""
import csv
import os
import sys
from datetime import datetime

BOOKMAKERS = ["B365", "BS", "BW", "GB", "IW", "LB", "PS", "SB", "SJ", "SO", "SY", "VC", "WH"]
FIRST, LAST = 2000, 2019

folder, out_file = sys.argv[1:3]


def parse_date(text):
    for fmt in ("%d/%m/%Y", "%d/%m/%y"):
        try:
            return datetime.strptime(text, fmt).date().isoformat()
        except ValueError:
            pass
    raise ValueError("Unknown date format: " + text)


def average_odds(row, side):
    values = []
    for b in BOOKMAKERS:
        v = (row.get(b + side) or "").strip()
        if v:
            values.append(float(v))
    return sum(values) / len(values) if values else None, len(values)


rows = []
for year in range(FIRST, LAST + 1):
    path = os.path.join(folder, "E0_%d.csv" % year)
    with open(path, encoding="utf-8-sig", errors="replace") as f:
        for m in csv.DictReader(f):
            if not m.get("HomeTeam"):
                continue  # skip blank lines
            home_odds, n = average_odds(m, "H")
            away_odds, _ = average_odds(m, "A")
            draw_odds, _ = average_odds(m, "D")

            if home_odds == away_odds:
                fav = fav_side = dog = ""
                fav_odds = dog_odds = home_odds
            elif home_odds < away_odds:
                fav, fav_side, fav_odds = m["HomeTeam"], "H", home_odds
                dog, dog_odds = m["AwayTeam"], away_odds
            else:
                fav, fav_side, fav_odds = m["AwayTeam"], "A", away_odds
                dog, dog_odds = m["HomeTeam"], home_odds

            result = m["FTR"]
            if fav_side == "":
                outcome = "no favourite"
            elif result == "D":
                outcome = "draw"
            elif result == fav_side:
                outcome = "favourite won"
            else:
                outcome = "underdog won"

            rows.append({
                "season": "%d-%02d" % (year, (year + 1) % 100),
                "seasonStart": year,
                "decade": "2000s" if year < 2010 else "2010s",
                "date": parse_date(m["Date"]),
                "homeTeam": m["HomeTeam"],
                "awayTeam": m["AwayTeam"],
                "homeGoals": m["FTHG"],
                "awayGoals": m["FTAG"],
                "result": result,
                "avgHomeOdds": round(home_odds, 3),
                "avgDrawOdds": round(draw_odds, 3),
                "avgAwayOdds": round(away_odds, 3),
                "bookmakers": n,
                "favourite": fav,
                "favouriteSide": fav_side,
                "favouriteOdds": round(fav_odds, 3),
                "underdog": dog,
                "underdogOdds": round(dog_odds, 3),
                "outcome": outcome,
            })

with open(out_file, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader()
    w.writerows(rows)

print(len(rows), "matches written to", out_file)
