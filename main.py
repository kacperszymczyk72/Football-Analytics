import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path

st.set_page_config(
    page_title="Football Analytics",
    page_icon="⚽",
    layout="wide"
)

DATA_DIR = Path(__file__).resolve().parent / "data"

@st.cache_data
def load_data():
    standings = pd.read_csv(DATA_DIR / "standings_2025_2026.csv")
    matches = pd.read_csv(DATA_DIR / "premier_league_2025_2026.csv")
    statistics = pd.read_csv(DATA_DIR / "team_statistics_2025_2026.csv")
    return standings, matches, statistics

standings, matches, statistics = load_data()

STAT_OPTIONS = {
    "Średnia liczba strzałów": "Shots",
    "Średnia liczba strzałów celnych": "ShotsOnTarget",
    "Celność strzałów (%)": "ShotAccuracy",
    "Średnia liczba rzutów rożnych": "Corners",
    "Średnia liczba fauli": "Fouls",
    "Średnia liczba żółtych kartek": "YellowCards",
    "Liczba czerwonych kartek": "RedCards",
    "Średnia liczba bramek": "Goals",
    "Procent zwycięstw (%)": "WinPercentage"
}

st.title("⚽ Football Analytics")
st.write("Interaktywny system analizy i porównywania statystyk piłkarskich.")
st.caption("Premier League | Sezon 2025/2026")

tab1, tab2, tab3, tab4 = st.tabs([
    "🏆 Przegląd ligi",
    "⚽ Analiza drużyny",
    "📊 Porównanie drużyn",
    "📈 Analiza statystyczna"
])

with tab1:
    st.header("Tabela ligowa")

    standings_labels = {
        "Position": "Poz.",
        "Team": "Drużyna",
        "Played": "M",
        "Wins": "Z",
        "Draws": "R",
        "Losses": "P",
        "GoalsFor": "BZ",
        "GoalsAgainst": "BS",
        "GoalDifference": "RB",
        "Points": "Pkt"
    }

    st.dataframe(
        standings.rename(columns=standings_labels),
        hide_index=True,
        width="stretch"
    )

    st.divider()
    st.subheader("Ranking statystyk drużyn")

    selected_stat = st.selectbox(
        "Wybierz statystykę:",
        list(STAT_OPTIONS.keys()),
        key="league_stat"
    )

    stat_column = STAT_OPTIONS[selected_stat]
    chart_data = statistics.sort_values(
        by=stat_column,
        ascending=False
    )

    fig = px.bar(
        chart_data,
        x="Team",
        y=stat_column,
        color=stat_column,
        color_continuous_scale="Greens",
        labels={
            "Team": "Drużyna",
            stat_column: selected_stat
        },
        title=selected_stat
    )

    fig.update_layout(
        xaxis_tickangle=-45,
        coloraxis_showscale=False,
        height=550
    )

    st.plotly_chart(fig, width="stretch")

with tab2:
    st.header("Analiza drużyny")

    selected_team = st.selectbox(
        "Wybierz drużynę:",
        sorted(standings["Team"].tolist()),
        key="team_selection"
    )

    team_data = standings[standings["Team"] == selected_team].iloc[0]
    team_stats = statistics[statistics["Team"] == selected_team].iloc[0]

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Punkty", int(team_data["Points"]))
    col2.metric("Zwycięstwa", int(team_data["Wins"]))
    col3.metric("Bramki zdobyte", int(team_data["GoalsFor"]))
    col4.metric("Bilans bramkowy", int(team_data["GoalDifference"]))

    st.subheader("Średnie statystyki meczowe")

    stats_display = pd.DataFrame({
        "Statystyka": [
            "Strzały",
            "Strzały celne",
            "Celność strzałów (%)",
            "Rzuty rożne",
            "Faule",
            "Żółte kartki",
            "Bramki"
        ],
        "Wartość": [
            team_stats["Shots"],
            team_stats["ShotsOnTarget"],
            team_stats["ShotAccuracy"],
            team_stats["Corners"],
            team_stats["Fouls"],
            team_stats["YellowCards"],
            team_stats["Goals"]
        ]
    })

    st.dataframe(
        stats_display,
        hide_index=True,
        width="stretch"
    )

    st.divider()
    st.subheader("Mecze drużyny")

    team_matches = matches[
        (matches["HomeTeam"] == selected_team) |
        (matches["AwayTeam"] == selected_team)
    ].copy()

    team_matches["Date"] = pd.to_datetime(
        team_matches["Date"],
        format="%d/%m/%Y"
    )

    team_matches = team_matches.sort_values("Date")

    match_columns = {
        "Date": "Data",
        "HomeTeam": "Gospodarze",
        "AwayTeam": "Goście",
        "FTHG": "Gole gospodarzy",
        "FTAG": "Gole gości"
    }

    st.dataframe(
        team_matches[list(match_columns.keys())].rename(columns=match_columns),
        hide_index=True,
        width="stretch",
        column_config={
            "Data": st.column_config.DateColumn(
                "Data",
                format="DD.MM.YYYY"
            )
        }
    )

with tab3:
    st.header("Porównanie dwóch drużyn")

    teams = sorted(standings["Team"].tolist())

    col1, col2 = st.columns(2)

    with col1:
        team_a = st.selectbox(
            "Pierwsza drużyna:",
            teams,
            index=teams.index("Arsenal"),
            key="compare_team_a"
        )

    with col2:
        team_b = st.selectbox(
            "Druga drużyna:",
            teams,
            index=teams.index("Man City"),
            key="compare_team_b"
        )

    if team_a == team_b:
        st.warning("Wybierz dwie różne drużyny.")
    else:
        stats_a = statistics[statistics["Team"] == team_a].iloc[0]
        stats_b = statistics[statistics["Team"] == team_b].iloc[0]

        standings_a = standings[standings["Team"] == team_a].iloc[0]
        standings_b = standings[standings["Team"] == team_b].iloc[0]

        st.subheader("Podsumowanie sezonu")

        col1, col2 = st.columns(2)

        with col1:
            st.markdown(f"### {team_a}")
            st.metric("Punkty", int(standings_a["Points"]))
            st.metric("Zwycięstwa", int(standings_a["Wins"]))

        with col2:
            st.markdown(f"### {team_b}")
            st.metric("Punkty", int(standings_b["Points"]))
            st.metric("Zwycięstwa", int(standings_b["Wins"]))

        st.divider()
        st.subheader("Tabela porównawcza")

        comparison = pd.DataFrame({
            "Statystyka": list(STAT_OPTIONS.keys()),
            team_a: [stats_a[col] for col in STAT_OPTIONS.values()],
            team_b: [stats_b[col] for col in STAT_OPTIONS.values()]
        })

        st.dataframe(
            comparison,
            hide_index=True,
            width="stretch"
        )

        st.divider()
        st.subheader("Wykres radarowy")

        radar_options = {
            "Strzały": "Shots",
            "Strzały celne": "ShotsOnTarget",
            "Celność strzałów": "ShotAccuracy",
            "Rzuty rożne": "Corners",
            "Bramki": "Goals",
            "Procent zwycięstw": "WinPercentage"
        }

        categories = list(radar_options.keys())

        #Normalizacja względem maksymalnych wartości w lidze
        max_values = statistics[list(radar_options.values())].max()

        values_a = [
            stats_a[col] / max_values[col] * 100
            if max_values[col] else 0
            for col in radar_options.values()
        ]

        values_b = [
            stats_b[col] / max_values[col] * 100
            if max_values[col] else 0
            for col in radar_options.values()
        ]

        radar = go.Figure()

        radar.add_trace(go.Scatterpolar(
            r=values_a,
            theta=categories,
            fill="toself",
            name=team_a,
            line_color="#22C55E"
        ))

        radar.add_trace(go.Scatterpolar(
            r=values_b,
            theta=categories,
            fill="toself",
            name=team_b,
            line_color="#3B82F6"
        ))

        radar.update_layout(
            polar=dict(
                bgcolor="rgba(0,0,0,0)",
                radialaxis=dict(
                    visible=True,
                    range=[0, 100]
                )
            ),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            showlegend=True,
            height=550
        )

        st.plotly_chart(radar, width="stretch")

        st.caption(
            "Wartości na wykresie zostały przeskalowane do 0–100 "
            "względem najwyższej wartości danej statystyki w lidze."
        )

        st.divider()
        st.subheader("Porównanie wybranej statystyki")

        selected_comparison = st.selectbox(
            "Wybierz statystykę:",
            list(STAT_OPTIONS.keys()),
            key="comparison_stat"
        )

        comparison_column = STAT_OPTIONS[selected_comparison]

        bar_data = pd.DataFrame({
            "Drużyna": [team_a, team_b],
            "Wartość": [
                stats_a[comparison_column],
                stats_b[comparison_column]
            ]
        })

        bar_fig = px.bar(
            bar_data,
            x="Drużyna",
            y="Wartość",
            color="Drużyna",
            title=selected_comparison,
            text="Wartość",
            color_discrete_sequence=["#22C55E", "#3B82F6"]
        )

        bar_fig.update_layout(
            height=450,
            showlegend=False
        )

        st.plotly_chart(bar_fig, width="stretch")

with tab4:
    st.header("Analiza statystyczna")
    st.info(
        "W tej sekcji przeprowadzimy analizę zależności "
        "pomiędzy statystykami meczowymi a wynikami drużyn."
    )

    st.write(
        "W kolejnych etapach dodamy wykresy korelacji, "
        "analizę wyników spotkań oraz weryfikację hipotez badawczych."
    )
