import pandas as pd
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent / "data"
matches = pd.read_csv(DATA_DIR / "premier_league_2025_2026.csv")

teams = sorted(set(matches["HomeTeam"]) | set(matches["AwayTeam"]))
standings = []

for team in teams:
    home = matches[matches["HomeTeam"] == team]
    away = matches[matches["AwayTeam"] == team]

    wins = (home["FTR"] == "H").sum() + (away["FTR"] == "A").sum()
    draws = (home["FTR"] == "D").sum() + (away["FTR"] == "D").sum()
    losses = (home["FTR"] == "A").sum() + (away["FTR"] == "H").sum()

    goals_for = home["FTHG"].sum() + away["FTAG"].sum()
    goals_against = home["FTAG"].sum() + away["FTHG"].sum()

    standings.append({
        "Team": team,
        "Played": len(home) + len(away),
        "Wins": int(wins),
        "Draws": int(draws),
        "Losses": int(losses),
        "GoalsFor": int(goals_for),
        "GoalsAgainst": int(goals_against),
        "GoalDifference": int(goals_for - goals_against),
        "Points": int(wins * 3 + draws)
    })

standings = pd.DataFrame(standings)

standings = standings.sort_values(
    by=["Points", "GoalDifference", "GoalsFor"],
    ascending=[False, False, False]
).reset_index(drop=True)

standings.insert(0, "Position", range(1, len(standings) + 1))

print("=== PREMIER LEAGUE 2025/2026 STANDINGS ===")
print(standings.to_string(index=False))

standings.to_csv(DATA_DIR / "standings_2025_2026.csv", index=False)