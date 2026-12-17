"""
Builds the embedded data block at the bottom of visual_story.md, so that the
visual story runs offline (interactive litvis charts cannot load local files).

It reads the three cleaned files made by the other build_*.py scripts:
  premierLeague.csv, players2025.csv, worldcupUpsets.csv
and writes Elm functions holding the data the charts need:
  q1Seasons      % of matches won by the favourite, one row per season
  q1Decades      the same for each decade, plus its first and last season
  q1Calibration  expected chance (from the odds, bookmaker margin removed)
                 vs how often the favourite actually won, in 10% groups per
                 decade; groups with fewer than 20 matches are left out
  q2Players      the 316 players with the columns the chart uses
  q3Matches      the World Cup matches that had a winner (draws are not used
                 by any chart)
  worldMap       the country outlines for the Q3 map, from world110m.json
                 (visionscarto-world-atlas, 110m countries), stored as text

Matches marked "no favourite" (equal odds) are left out of the Q1 summaries.

Usage: python3 build_embedded.py <folder with the three csv files> visual_story.md
The block between the EMBEDDED DATA START and END markers is replaced.
"""
import csv
import os
import sys
from collections import defaultdict

folder, story = sys.argv[1:3]
START = "<!-- EMBEDDED DATA START -->"
END = "<!-- EMBEDDED DATA END -->"


def read(name):
    with open(os.path.join(folder, name), encoding="utf-8") as f:
        return list(csv.DictReader(f))


def elm_str(v):
    return '"' + str(v).replace("\\", "\\\\").replace('"', '\\"') + '"'


def elm_num(v):
    v = float(v)
    return str(int(v)) if v == int(v) else repr(round(v, 4))


def elm_data(name, columns, rows):
    """columns: list of (columnName, 'num' or 'str')"""
    lines = [name + " : List DataColumn -> Data", name + " =", "    dataFromColumns []"]
    for col, kind in columns:
        if kind == "num":
            values = ", ".join(elm_num(r[col]) for r in rows)
            lines.append('        << dataColumn "%s" (nums [ %s ])' % (col, values))
        else:
            values = ", ".join(elm_str(r[col]) for r in rows)
            lines.append('        << dataColumn "%s" (strs [ %s ])' % (col, values))
    return "\n".join(lines)


# ---------- Q1 ----------
pl = [r for r in read("premierLeague.csv") if r["outcome"] != "no favourite"]

seasons = defaultdict(list)
decades = defaultdict(list)
for r in pl:
    won = 100 if r["outcome"] == "favourite won" else 0
    seasons[(r["season"], int(r["seasonStart"]), r["decade"])].append(won)
    decades[r["decade"]].append((won, int(r["seasonStart"])))

q1_seasons = [
    {"season": s, "seasonStart": y, "decade": d,
     "pctFavWon": sum(v) / len(v), "matches": len(v)}
    for (s, y, d), v in sorted(seasons.items(), key=lambda kv: kv[0][1])
]
q1_decades = [
    {"decade": d, "decadeAvg": sum(w for w, _ in v) / len(v),
     "first": min(y for _, y in v), "last": max(y for _, y in v)}
    for d, v in sorted(decades.items())
]

groups = defaultdict(list)
for r in pl:
    margin = 1 / float(r["avgHomeOdds"]) + 1 / float(r["avgDrawOdds"]) + 1 / float(r["avgAwayOdds"])
    expected = 100 * (1 / float(r["favouriteOdds"])) / margin
    group = int(expected // 10) * 10
    won = 100 if r["outcome"] == "favourite won" else 0
    groups[(r["decade"], group)].append((expected, won))

q1_calibration = [
    {"decade": d, "group": g,
     "meanExpected": sum(e for e, _ in v) / len(v),
     "actual": sum(w for _, w in v) / len(v),
     "matches": len(v)}
    for (d, g), v in sorted(groups.items())
    if len(v) >= 20
]

# ---------- Q2 ----------
q2_players = read("players2025.csv")

# ---------- Q3 ----------
q3_matches = [r for r in read("worldcupUpsets.csv") if r["outcome"] != "draw"]

block = "\n\n".join([
    elm_data("q1Seasons", [("season", "str"), ("seasonStart", "num"), ("decade", "str"),
                           ("pctFavWon", "num"), ("matches", "num")], q1_seasons),
    elm_data("q1Decades", [("decade", "str"), ("decadeAvg", "num"), ("first", "num"),
                           ("last", "num")], q1_decades),
    elm_data("q1Calibration", [("decade", "str"), ("meanExpected", "num"), ("actual", "num"),
                               ("matches", "num")], q1_calibration),
    elm_data("q2Players", [("player", "str"), ("club", "str"), ("position", "str"),
                           ("subPosition", "str"), ("minutes", "num"), ("goals", "num"),
                           ("assists", "num"), ("gaPer90", "num"), ("marketValueMillions", "num"),
                           ("expectedGaPer90", "num"), ("anomaly", "str")], q2_players),
    elm_data("q3Matches", [("year", "num"), ("date", "str"), ("stage", "str"), ("knockout", "num"),
                           ("score", "str"), ("penaltyScore", "str"), ("winner", "str"),
                           ("loser", "str"), ("winnerRank", "num"), ("loserRank", "num"),
                           ("rankGap", "num"), ("outcome", "str")], q3_matches),
])

with open(os.path.join(folder, "world110m.json"), encoding="utf-8") as f:
    world_json = f.read().strip()
block += (
    "\n\n\nworldMapJson : String\nworldMapJson =\n    \"\"\"" + world_json + "\"\"\""
    + "\n\n\nworldMap : Data\nworldMap =\n    dataFromJson\n"
    + "        (Json.Decode.decodeString Json.Decode.value worldMapJson |> Result.withDefault Json.Encode.null)\n"
    + "        [ topojsonFeature \"countries\" ]"
)

section = START + "\n\n```elm {l=hidden}\n" + block + "\n```\n\n" + END

with open(story, encoding="utf-8") as f:
    text = f.read()
if START in text:
    before = text.split(START)[0]
    after = text.split(END)[1]
    text = before + section + after
else:
    text = text.rstrip("\n") + "\n\n" + section + "\n"
with open(story, "w", encoding="utf-8") as f:
    f.write(text)

print("Q1:", len(q1_seasons), "seasons,", len(q1_decades), "decades,", len(q1_calibration), "calibration groups")
print("Q2:", len(q2_players), "players   Q3:", len(q3_matches), "matches with a winner")
