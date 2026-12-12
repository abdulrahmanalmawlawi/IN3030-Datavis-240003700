"""
Builds worldcupUpsets.csv for research question 3.

Inputs (raw data, not submitted):
  - matches.csv         from github.com/jfjelstul/worldcup (data-csv folder)
  - fifa_mens_rank.csv  from kaggle.com/datasets/lucasyukioimafuko/fifa-mens-world-ranking

Rules (decided by the author):
  - Only the 32-team World Cups: 1998 to 2022.
  - Each team's ranking is taken from semester 1 of the World Cup year.
  - Matches decided on penalties count as a win for the team that went through.
  - Draws have no winner, so they are kept but marked as "draw" and left out of
    upset rates.
  - An upset is a win by the team with the worse (higher-numbered) ranking.
  - rankGap = winner's rank minus loser's rank, so a bigger positive number is a
    bigger upset and a negative number means the favourite won.

Usage: python3 build_worldcup.py matches.csv fifa_mens_rank.csv worldcupUpsets.csv
"""
import csv
import sys

YEARS = ["1998", "2002", "2006", "2010", "2014", "2018", "2022"]

# Team names differ between the two datasets: match name -> ranking name
NAME_FIX = {
    "Iran": "IR Iran",
    "South Korea": "Korea Republic",
    "North Korea": "Korea DPR",
    "United States": "USA",
    "China": "China PR",
    "Ivory Coast": "Côte d'Ivoire",
}

matches_file, ranks_file, out_file = sys.argv[1:4]

# Ranking lookup: (year, team) -> rank, using semester 1
ranks = {}
with open(ranks_file, encoding="utf-8") as f:
    for row in csv.DictReader(f):
        if row["date"] in YEARS and row["semester"] == "1":
            ranks[(row["date"], row["team"])] = int(row["rank"])


def rank_of(year, team):
    return ranks[(year, NAME_FIX.get(team, team))]


rows = []
with open(matches_file, encoding="utf-8") as f:
    for m in csv.DictReader(f):
        year = m["tournament_id"].replace("WC-", "")
        if year not in YEARS:
            continue
        home, away = m["home_team_name"], m["away_team_name"]
        home_rank, away_rank = rank_of(year, home), rank_of(year, away)

        if m["home_team_win"] == "1":
            winner, loser, w_rank, l_rank = home, away, home_rank, away_rank
        elif m["away_team_win"] == "1":
            winner, loser, w_rank, l_rank = away, home, away_rank, home_rank
        else:
            winner = loser = w_rank = l_rank = ""

        if winner == "":
            outcome, gap = "draw", ""
        else:
            gap = w_rank - l_rank
            outcome = "upset" if gap > 0 else "favourite won"

        rows.append({
            "year": year,
            "date": m["match_date"],
            "stage": m["stage_name"],
            "knockout": m["knockout_stage"],
            "homeTeam": home,
            "awayTeam": away,
            "homeRank": home_rank,
            "awayRank": away_rank,
            "score": m["score"].replace("–", "-"),
            "penalties": m["penalty_shootout"],
            "penaltyScore": m["score_penalties"].replace("–", "-") if m["penalty_shootout"] == "1" else "",
            "winner": winner,
            "loser": loser,
            "winnerRank": w_rank,
            "loserRank": l_rank,
            "rankGap": gap,
            "outcome": outcome,
        })

with open(out_file, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader()
    w.writerows(rows)

print(len(rows), "matches written to", out_file)
