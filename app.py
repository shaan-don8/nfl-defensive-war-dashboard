import pandas as pd
import numpy as np
import plotly.express as px
import streamlit as st
from pathlib import Path

# ============================================================
# Page setup
# ============================================================

st.set_page_config(
    page_title="NFL Defensive WAR Dashboard",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

DATA_PATH = Path("data/defensive_war_by_player_season_with_tiers_2022_2025.csv")
EPA_PER_WIN = 37.5

# ============================================================
# Styling
# ============================================================

st.markdown(
    """
    <style>
    :root {
        --bg-main: #060A12;
        --bg-card: rgba(18, 26, 43, 0.84);
        --bg-card-2: rgba(24, 35, 57, 0.86);
        --border: rgba(119, 145, 190, 0.24);
        --text-main: #F4F7FB;
        --text-muted: #AAB6CA;
        --accent: #5EEAD4;
        --accent-2: #60A5FA;
        --accent-3: #FBBF24;
        --danger: #FB7185;
    }

    html, body, [data-testid="stAppViewContainer"] {
        background:
            radial-gradient(circle at 8% 8%, rgba(96, 165, 250, 0.18), transparent 34%),
            radial-gradient(circle at 92% 2%, rgba(94, 234, 212, 0.14), transparent 30%),
            linear-gradient(145deg, #050810 0%, #07111E 48%, #05060B 100%);
        color: var(--text-main);
    }

    [data-testid="stSidebar"] {
        background: rgba(8, 13, 24, 0.95);
        border-right: 1px solid rgba(148, 163, 184, 0.15);
    }

    .main .block-container {
        padding-top: 1.1rem;
        padding-bottom: 3rem;
        max-width: 1500px;
    }

    h1, h2, h3 {
        letter-spacing: -0.035em;
    }

    .hero {
        padding: 1.4rem 1.6rem;
        border: 1px solid var(--border);
        border-radius: 24px;
        background: linear-gradient(135deg, rgba(14, 23, 42, 0.96), rgba(15, 33, 54, 0.74));
        box-shadow: 0 24px 70px rgba(0, 0, 0, 0.38);
        margin-bottom: 1.1rem;
    }

    .hero-title {
        font-size: 2.15rem;
        font-weight: 800;
        line-height: 1.05;
        margin-bottom: 0.45rem;
    }

    .hero-subtitle {
        color: var(--text-muted);
        font-size: 1.02rem;
        max-width: 1120px;
    }

    .metric-card {
        border: 1px solid var(--border);
        border-radius: 20px;
        padding: 1rem 1.05rem;
        background: linear-gradient(145deg, rgba(18, 28, 48, 0.92), rgba(9, 15, 28, 0.88));
        box-shadow: 0 18px 55px rgba(0,0,0,0.24);
        min-height: 132px;
    }

    .metric-label {
        color: var(--text-muted);
        font-size: 0.78rem;
        text-transform: uppercase;
        letter-spacing: .08em;
        margin-bottom: .3rem;
    }

    .metric-value {
        font-size: 1.65rem;
        font-weight: 800;
        color: var(--text-main);
    }

    .metric-note {
        color: var(--text-muted);
        font-size: 0.82rem;
        margin-top: .25rem;
    }

    .player-card {
        border: 1px solid var(--border);
        border-radius: 20px;
        padding: 1rem;
        background: linear-gradient(145deg, rgba(17, 24, 39, 0.96), rgba(7, 13, 24, 0.94));
        box-shadow: 0 18px 55px rgba(0,0,0,0.24);
        margin-bottom: 0.85rem;
    }

    .player-title {
        font-size: 1.08rem;
        font-weight: 800;
        color: #F8FAFC;
        margin-bottom: 0.15rem;
    }

    .player-meta {
        color: var(--text-muted);
        font-size: 0.86rem;
        margin-bottom: 0.55rem;
    }

    .pill {
        display: inline-block;
        padding: 0.18rem 0.52rem;
        border-radius: 999px;
        border: 1px solid rgba(94, 234, 212, 0.33);
        background: rgba(94, 234, 212, 0.09);
        color: #A7F3D0;
        font-size: 0.78rem;
        font-weight: 700;
        margin-right: 0.35rem;
        margin-top: 0.3rem;
    }

    .tier-table {
        border: 1px solid rgba(148, 163, 184, 0.16);
        border-radius: 18px;
        padding: 0.9rem 1rem;
        background: rgba(15, 23, 42, 0.60);
        margin-bottom: 0.75rem;
    }

    .section-note {
        color: var(--text-muted);
        font-size: 0.95rem;
        line-height: 1.45;
        margin-bottom: 0.7rem;
    }

    div[data-testid="stDataFrame"] {
        border-radius: 16px;
        overflow: hidden;
        border: 1px solid rgba(148, 163, 184, 0.12);
    }

    .stTabs [data-baseweb="tab-list"] {
        gap: 0.35rem;
    }

    .stTabs [data-baseweb="tab"] {
        border-radius: 999px;
        background: rgba(15, 23, 42, 0.8);
        border: 1px solid rgba(148, 163, 184, 0.13);
        padding: 0.45rem 0.9rem;
    }

    .stTabs [aria-selected="true"] {
        background: rgba(94, 234, 212, 0.14) !important;
        border: 1px solid rgba(94, 234, 212, 0.42) !important;
        color: #F8FAFC !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ============================================================
# Data loading and transforms
# ============================================================

@st.cache_data
def load_data() -> pd.DataFrame:
    df = pd.read_csv(DATA_PATH, low_memory=False)

    numeric_cols = [
        "season", "def_snaps_proxy", "pass_rush_value_epa", "run_defense_value_epa",
        "coverage_value_epa", "play_value_epa", "penalty_value_epa", "defensive_value_epa",
        "defensive_war", "defensive_war_no_play", "position_war_rank",
        "position_war_count", "position_war_percentile"
    ]

    for col in numeric_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    df["season"] = df["season"].astype(int)
    df["primary_position"] = df["primary_position"].fillna("UNK")
    df["position_group"] = df.get("position_group", df["primary_position"])
    df["teams"] = df["teams"].fillna("")
    df["player_name"] = df["player_name"].fillna("Unknown")

    component_cols = [
        "pass_rush_value_epa", "run_defense_value_epa", "coverage_value_epa",
        "play_value_epa", "penalty_value_epa", "defensive_value_epa",
        "defensive_war", "defensive_war_no_play", "def_snaps_proxy"
    ]

    for col in component_cols:
        if col in df.columns:
            df[col] = df[col].fillna(0)

    return df

df = load_data()
seasons = sorted(df["season"].dropna().unique(), reverse=True)

# ============================================================
# Helper functions
# ============================================================

POSITION_DISPLAY = {
    "ED": "EDGE",
    "DI": "IDL",
    "LB": "LB",
    "CB": "CB",
    "S": "S",
}

TIER_TABLES = {
    "EDGE": [
        ("1.25+", "Elite EDGE season"),
        ("0.91–1.24", "All-Pro / high-impact season"),
        ("0.62–0.90", "Strong starter"),
        ("0.34–0.61", "Quality starter"),
        ("0.12–0.33", "Low-end positive contributor"),
        ("Below 0.00", "Below replacement"),
    ],
    "IDL": [
        ("0.88+", "Elite IDL season"),
        ("0.69–0.87", "All-Pro / high-impact season"),
        ("0.45–0.68", "Strong starter"),
        ("0.25–0.44", "Quality starter"),
        ("0.09–0.24", "Low-end positive contributor"),
        ("Below 0.00", "Below replacement"),
    ],
    "LB": [
        ("0.67+", "Elite LB season"),
        ("0.55–0.66", "All-Pro / high-impact season"),
        ("0.39–0.54", "Strong starter"),
        ("0.23–0.38", "Quality starter"),
        ("0.11–0.22", "Low-end positive contributor"),
        ("Below 0.00", "Below replacement"),
    ],
    "CB": [
        ("0.76+", "Elite CB season"),
        ("0.60–0.75", "All-Pro / high-impact season"),
        ("0.42–0.59", "Strong starter"),
        ("0.25–0.41", "Quality starter"),
        ("0.11–0.24", "Low-end positive contributor"),
        ("Below 0.00", "Below replacement"),
    ],
    "Safety": [
        ("0.65+", "Elite safety season"),
        ("0.56–0.64", "All-Pro / high-impact season"),
        ("0.40–0.55", "Strong starter"),
        ("0.23–0.39", "Quality starter"),
        ("0.10–0.22", "Low-end positive contributor"),
        ("Below 0.00", "Below replacement"),
    ],
}

METRIC_TABLE = pd.DataFrame([
    ["Defensive WAR", "Total defensive wins above replacement.", "Primary value metric, best interpreted within position."],
    ["Position WAR Rank", "WAR rank within season and position.", "Best leaderboard view for comparing players with similar responsibilities."],
    ["Position WAR Percentile", "Percentile within season and position.", "Best cross-position interpretation tool."],
    ["WAR Without PLAY", "WAR excluding high-leverage splash events.", "Stability check for repeatable PR/RUN/COV value."],
    ["Pass Rush Value EPA", "EPA above replacement from pressure creation and pass-rush process.", "Primary for EDGE/IDL, secondary for blitzing LBs or safeties."],
    ["Run Defense Value EPA", "EPA above replacement from stops, run grade, tackle depth, and missed-tackle avoidance.", "Important for IDL, LB, EDGE, and box safeties."],
    ["Coverage Value EPA", "EPA above replacement from coverage efficiency, target suppression, and TD/YAC prevention.", "Primary for CB/S/LB."],
    ["PLAY Value EPA", "EPA from sacks, INTs, forced fumbles, recoveries, TFLs, and negative-EPA stops.", "Realized impact plays; valuable but noisier than underlying components."],
    ["Defensive Snaps Proxy", "Estimated defensive opportunity from component snap/opportunity data.", "Separates full-season impact from small-sample efficiency."],
], columns=["Metric", "What It Measures", "How to Interpret"])


def format_num(x, digits=2):
    if pd.isna(x):
        return "—"
    return f"{x:.{digits}f}"


def component_strength(row):
    comps = {
        "PR": row.get("pass_rush_value_epa", 0),
        "RUN": row.get("run_defense_value_epa", 0),
        "COV": row.get("coverage_value_epa", 0),
        "PLAY": row.get("play_value_epa", 0),
    }
    ordered = sorted(comps.items(), key=lambda kv: kv[1], reverse=True)
    return " + ".join([k for k, v in ordered[:2] if v > 0]) or "Balanced"


def player_card(row, title_prefix=""):
    pos = POSITION_DISPLAY.get(row.get("primary_position"), row.get("primary_position", ""))
    tier = row.get("position_war_tier", "")
    pct = row.get("position_war_percentile", np.nan)
    rank = row.get("position_war_rank", np.nan)
    count = row.get("position_war_count", np.nan)

    rank_text = ""
    if pd.notna(rank) and pd.notna(count):
        rank_text = f"#{int(rank)} of {int(count)} {pos}"

    html = f"""
    <div class="player-card">
        <div class="player-title">{title_prefix}{row.get('player_name', 'Unknown')}</div>
        <div class="player-meta">{row.get('teams', '')} · {pos} · {int(row.get('def_snaps_proxy', 0)):,} snaps</div>
        <div class="metric-value">{format_num(row.get('defensive_war'), 2)} WAR</div>
        <div class="metric-note">{rank_text} · {format_num(pct, 1)}th percentile · {tier}</div>
        <span class="pill">PR {format_num(row.get('pass_rush_value_epa'), 1)} EPA</span>
        <span class="pill">RUN {format_num(row.get('run_defense_value_epa'), 1)} EPA</span>
        <span class="pill">COV {format_num(row.get('coverage_value_epa'), 1)} EPA</span>
        <span class="pill">PLAY {format_num(row.get('play_value_epa'), 1)} EPA</span>
    </div>
    """
    st.markdown(html, unsafe_allow_html=True)


def clean_leaderboard(data: pd.DataFrame) -> pd.DataFrame:
    cols = [
        "player_name", "teams", "primary_position", "def_snaps_proxy",
        "defensive_war", "position_war_rank", "position_war_percentile",
        "position_war_tier", "defensive_war_no_play", "pass_rush_value_epa",
        "run_defense_value_epa", "coverage_value_epa", "play_value_epa"
    ]
    cols = [c for c in cols if c in data.columns]
    out = data[cols].copy()
    rename = {
        "player_name": "Player",
        "teams": "Team",
        "primary_position": "Pos",
        "def_snaps_proxy": "Snaps",
        "defensive_war": "Def WAR",
        "position_war_rank": "Pos Rank",
        "position_war_percentile": "Pos Pctl",
        "position_war_tier": "Tier",
        "defensive_war_no_play": "WAR no PLAY",
        "pass_rush_value_epa": "PR EPA",
        "run_defense_value_epa": "RUN EPA",
        "coverage_value_epa": "COV EPA",
        "play_value_epa": "PLAY EPA",
    }
    out = out.rename(columns=rename)
    return out


def plot_top_bar(data: pd.DataFrame, metric: str, title: str, top_n: int = 15):
    chart_df = data.nlargest(top_n, metric).copy()
    if chart_df.empty:
        st.info("No players match the current filters.")
        return
    chart_df = chart_df.sort_values(metric, ascending=True)
    fig = px.bar(
        chart_df,
        x=metric,
        y="player_name",
        orientation="h",
        hover_data=["teams", "primary_position", "def_snaps_proxy", "position_war_tier"],
        title=title,
    )
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=520,
        margin=dict(l=10, r=10, t=55, b=20),
        xaxis_title=None,
        yaxis_title=None,
    )
    st.plotly_chart(fig, use_container_width=True)


def component_scatter(data: pd.DataFrame, x: str, y: str, title: str):
    chart_df = data.copy()
    if chart_df.empty:
        st.info("No players match the current filters.")
        return
    fig = px.scatter(
        chart_df,
        x=x,
        y=y,
        size="def_snaps_proxy",
        color="primary_position",
        hover_name="player_name",
        hover_data=["teams", "defensive_war", "position_war_percentile", "position_war_tier"],
        title=title,
    )
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        height=520,
        margin=dict(l=10, r=10, t=55, b=20),
    )
    st.plotly_chart(fig, use_container_width=True)


def leaderboard_tab(title: str, allowed_positions: list[str], metric_options: dict[str, str], default_min_snaps: int, scatter_x: str, scatter_y: str):
    st.markdown(f"### {title}")

    c1, c2, c3, c4 = st.columns([1, 1, 1, 1])
    with c1:
        season = st.selectbox(f"Season · {title}", seasons, key=f"{title}_season")
    with c2:
        pos_choice = st.selectbox(
            f"Position · {title}",
            ["All"] + allowed_positions,
            key=f"{title}_position",
        )
    with c3:
        min_snaps = st.slider(
            f"Minimum snaps · {title}",
            min_value=0,
            max_value=900,
            value=default_min_snaps,
            step=50,
            key=f"{title}_snaps",
        )
    with c4:
        metric_label = st.selectbox(
            f"Sort by · {title}",
            list(metric_options.keys()),
            key=f"{title}_metric",
        )

    metric = metric_options[metric_label]
    filtered = df[(df["season"] == season) & (df["primary_position"].isin(allowed_positions))].copy()
    if pos_choice != "All":
        filtered = filtered[filtered["primary_position"] == pos_choice]
    filtered = filtered[filtered["def_snaps_proxy"] >= min_snaps]
    filtered = filtered.sort_values(metric, ascending=False)

    k1, k2, k3, k4 = st.columns(4)
    with k1:
        st.metric("Players", f"{len(filtered):,}")
    with k2:
        st.metric("Avg WAR", format_num(filtered["defensive_war"].mean(), 2))
    with k3:
        st.metric("Top WAR", format_num(filtered["defensive_war"].max(), 2))
    with k4:
        st.metric("Avg snaps", format_num(filtered["def_snaps_proxy"].mean(), 0))

    left, right = st.columns([1.05, 0.95])
    with left:
        plot_top_bar(filtered, metric, f"Top {metric_label} · {season}")
    with right:
        component_scatter(filtered, scatter_x, scatter_y, f"{scatter_x.replace('_', ' ').title()} vs {scatter_y.replace('_', ' ').title()}")

    st.dataframe(
        clean_leaderboard(filtered.head(100)),
        use_container_width=True,
        hide_index=True,
    )

# ============================================================
# Header
# ============================================================

st.markdown(
    """
    <div class="hero">
        <div class="hero-title">NFL Defensive WAR Dashboard</div>
        <div class="hero-subtitle">
            A role-adjusted defensive value model that estimates wins above replacement from pass rush,
            run defense, coverage, and high-leverage PLAY value. Raw WAR is shown alongside position rank,
            position percentile, and role-specific interpretation tiers.
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# Sidebar
with st.sidebar:
    st.markdown("## Defensive WAR")
    st.caption("Use the tabs to explore defensive value by role and season.")
    st.markdown("---")
    st.markdown(f"**Seasons:** {min(seasons)}–{max(seasons)}")
    st.markdown(f"**EPA per win:** {EPA_PER_WIN}")
    st.markdown("---")
    st.caption("Position-specific percentiles are the best way to compare players across roles.")

# ============================================================
# Tabs
# ============================================================

overview_tab, all_war_tab, dl_tab, lb_tab, db_tab = st.tabs([
    "Overview",
    "All WAR Team",
    "DL WAR",
    "LB WAR",
    "DB WAR",
])

# ============================================================
# Overview tab
# ============================================================

with overview_tab:
    st.markdown("## How to interpret Defensive WAR")
    st.markdown(
        """
        <div class="section-note">
        Defensive WAR should be interpreted within position. EDGE defenders carry the highest raw WAR ceiling
        because pass-rush value is more directly attributable and more valuable on a per-play basis. To make
        cross-position comparisons fairer, this dashboard includes position rank, position percentile, and
        role-specific WAR tiers.
        </div>
        """,
        unsafe_allow_html=True,
    )

    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown('<div class="metric-card"><div class="metric-label">Model currency</div><div class="metric-value">EPA → WAR</div><div class="metric-note">Defensive value EPA is divided by 37.5 EPA per win.</div></div>', unsafe_allow_html=True)
    with c2:
        st.markdown('<div class="metric-card"><div class="metric-label">Best cross-position read</div><div class="metric-value">Position percentile</div><div class="metric-note">A 95th percentile safety and a 95th percentile EDGE both represent elite seasons relative to role.</div></div>', unsafe_allow_html=True)
    with c3:
        st.markdown('<div class="metric-card"><div class="metric-label">Core components</div><div class="metric-value">PR · RUN · COV · PLAY</div><div class="metric-note">Repeatable skill components are separated from high-impact event value.</div></div>', unsafe_allow_html=True)

    st.markdown("### Metric guide")
    st.dataframe(METRIC_TABLE, use_container_width=True, hide_index=True)

    st.markdown("### Position-specific WAR tier guide")
    tier_cols = st.columns(5)
    for col, (pos_name, rows) in zip(tier_cols, TIER_TABLES.items()):
        with col:
            st.markdown(f"#### {pos_name}")
            tier_df = pd.DataFrame(rows, columns=["WAR Range", "Interpretation"])
            st.dataframe(tier_df, use_container_width=True, hide_index=True)

# ============================================================
# All WAR Team tab
# ============================================================

with all_war_tab:
    st.markdown("## All Defensive WAR Team")
    season = st.selectbox("Season", seasons, key="allwar_season")
    season_df = df[df["season"] == season].copy()

    roster_spec = [
        ("EDGE", "ED", 2),
        ("Interior Defensive Line", "DI", 2),
        ("Linebacker", "LB", 2),
        ("Cornerback", "CB", 3),
        ("Safety", "S", 2),
    ]

    all_team_frames = []
    for label, pos, n in roster_spec:
        temp = season_df[season_df["primary_position"] == pos].nlargest(n, "defensive_war").copy()
        temp["all_war_group"] = label
        all_team_frames.append(temp)

    all_team = pd.concat(all_team_frames, ignore_index=True) if all_team_frames else pd.DataFrame()

    k1, k2, k3, k4 = st.columns(4)
    with k1:
        st.metric("Team WAR", format_num(all_team["defensive_war"].sum(), 2))
    with k2:
        st.metric("Avg percentile", format_num(all_team["position_war_percentile"].mean(), 1))
    with k3:
        st.metric("Total PR EPA", format_num(all_team["pass_rush_value_epa"].sum(), 1))
    with k4:
        st.metric("Total PLAY EPA", format_num(all_team["play_value_epa"].sum(), 1))

    for label, pos, n in roster_spec:
        st.markdown(f"### {label}")
        players = all_team[all_team["primary_position"] == pos].sort_values("defensive_war", ascending=False)
        cols = st.columns(n)
        for col, (_, row) in zip(cols, players.iterrows()):
            with col:
                player_card(row)

    st.markdown("### All WAR Team table")
    st.dataframe(
        clean_leaderboard(all_team.sort_values("defensive_war", ascending=False)),
        use_container_width=True,
        hide_index=True,
    )

# ============================================================
# DL tab
# ============================================================

with dl_tab:
    leaderboard_tab(
        title="DL WAR",
        allowed_positions=["ED", "DI"],
        metric_options={
            "Defensive WAR": "defensive_war",
            "Pass Rush Value EPA": "pass_rush_value_epa",
            "Run Defense Value EPA": "run_defense_value_epa",
            "PLAY Value EPA": "play_value_epa",
            "WAR Without PLAY": "defensive_war_no_play",
        },
        default_min_snaps=300,
        scatter_x="pass_rush_value_epa",
        scatter_y="run_defense_value_epa",
    )

# ============================================================
# LB tab
# ============================================================

with lb_tab:
    leaderboard_tab(
        title="LB WAR",
        allowed_positions=["LB"],
        metric_options={
            "Defensive WAR": "defensive_war",
            "Run Defense Value EPA": "run_defense_value_epa",
            "Coverage Value EPA": "coverage_value_epa",
            "PLAY Value EPA": "play_value_epa",
            "WAR Without PLAY": "defensive_war_no_play",
        },
        default_min_snaps=300,
        scatter_x="run_defense_value_epa",
        scatter_y="coverage_value_epa",
    )

# ============================================================
# DB tab
# ============================================================

with db_tab:
    leaderboard_tab(
        title="DB WAR",
        allowed_positions=["CB", "S"],
        metric_options={
            "Defensive WAR": "defensive_war",
            "Coverage Value EPA": "coverage_value_epa",
            "PLAY Value EPA": "play_value_epa",
            "Run Defense Value EPA": "run_defense_value_epa",
            "WAR Without PLAY": "defensive_war_no_play",
        },
        default_min_snaps=300,
        scatter_x="coverage_value_epa",
        scatter_y="play_value_epa",
    )
