import pandas as pd
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent / "data"
matches = pd.read_csv(DATA_DIR / "premier_league_2025_2026.csv")

teams = sorted(set(matches["HomeTeam"]) | set(matches["AwayTeam"]))
team_statistics = []

for team in teams:
    home = matches[matches["HomeTeam"] == team]
    away = matches[matches["AwayTeam"] == team]

    played = len(home) + len(away)

    shots = home["HS"].sum() + away["AS"].sum()
    shots_on_target = home["HST"].sum() + away["AST"].sum()
    corners = home["HC"].sum() + away["AC"].sum()
    fouls = home["HF"].sum() + away["AF"].sum()
    yellow_cards = home["HY"].sum() + away["AY"].sum()
    red_cards = home["HR"].sum() + away["AR"].sum()
    goals = home["FTHG"].sum() + away["FTAG"].sum()

    wins = (home["FTR"] == "H").sum() + (away["FTR"] == "A").sum()

    team_statistics.append({
        "Team": team,
        "Played": played,
        "Shots": round(shots / played, 2),
        "ShotsOnTarget": round(shots_on_target / played, 2),
        "ShotAccuracy": round(shots_on_target / shots * 100, 2) if shots else 0,
        "Corners": round(corners / played, 2),
        "Fouls": round(fouls / played, 2),
        "YellowCards": round(yellow_cards / played, 2),
        "RedCards": int(red_cards),
        "Goals": round(goals / played, 2),
        "WinPercentage": round(wins / played * 100, 2)
    })

statistics = pd.DataFrame(team_statistics)

statistics = statistics.sort_values(
    by="Shots",
    ascending=False
).reset_index(drop=True)

print("=== PREMIER LEAGUE 2025/2026 STATISTICS ===")
print(statistics.to_string(index=False))

statistics.to_csv(
    DATA_DIR / "team_statistics_2025_2026.csv",
    index=False
)
