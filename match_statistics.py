import pandas as pd
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent / "data"

matches = pd.read_csv(DATA_DIR / "premier_league_2025_2026.csv")

match_statistics = []

for match_id, match in matches.iterrows():
    for is_home in [True, False]:
        team = match["HomeTeam"] if is_home else match["AwayTeam"]
        opponent = match["AwayTeam"] if is_home else match["HomeTeam"]

        goals_for = match["FTHG"] if is_home else match["FTAG"]
        goals_against = match["FTAG"] if is_home else match["FTHG"]

        if goals_for > goals_against:
            result = "W"
            points = 3
        elif goals_for == goals_against:
            result = "D"
            points = 1
        else:
            result = "L"
            points = 0

        shots = match["HS"] if is_home else match["AS"]
        shots_on_target = match["HST"] if is_home else match["AST"]

        match_statistics.append({
            "MatchID": match_id + 1,
            "Date": match["Date"],
            "Team": team,
            "Opponent": opponent,
            "Venue": "Home" if is_home else "Away",
            "Shots": shots,
            "ShotsOnTarget": shots_on_target,
            "ShotAccuracy": (
                shots_on_target / shots * 100 if shots > 0 else 0
            ),
            "Corners": match["HC"] if is_home else match["AC"],
            "Fouls": match["HF"] if is_home else match["AF"],
            "YellowCards": match["HY"] if is_home else match["AY"],
            "RedCards": match["HR"] if is_home else match["AR"],
            "GoalsFor": goals_for,
            "GoalsAgainst": goals_against,
            "GoalDifference": goals_for - goals_against,
            "Result": result,
            "Points": points
        })

statistics = pd.DataFrame(match_statistics)

statistics["Date"] = pd.to_datetime(
    statistics["Date"],
    format="%d/%m/%Y"
)

statistics = statistics.sort_values(
    by=["Date", "MatchID", "Venue"]
).reset_index(drop=True)

output_path = DATA_DIR / "match_statistics_2025_2026.csv"

statistics.to_csv(output_path, index=False)

print("=== MATCH STATISTICS 2025/2026 ===")
print(f"Number of matches: {len(matches)}")
print(f"Number of team performances: {len(statistics)}")
print(f"Number of teams: {statistics['Team'].nunique()}")

print("\nFirst 10 rows:")
print(statistics.head(10).to_string(index=False))

print("\nMissing values:")
print(statistics.isnull().sum())

print(f"\nSaved file: {output_path}")
