"""
Generate Publication-Ready Visual Assets & Star Schema Diagram
=============================================================
Outputs high-DPI PNG charts to docs/assets/ directly from cleaned CSVs.
"""

from __future__ import annotations

from pathlib import Path

import matplotlib.patches as patches
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

PROJECT_ROOT = Path(__file__).resolve().parents[1]
CLEAN_DIR = PROJECT_ROOT / "data" / "cleaned"
ASSETS_DIR = PROJECT_ROOT / "docs" / "assets"


def draw_star_schema(out_path: Path) -> None:
    fig, ax = plt.subplots(figsize=(14, 8.5))
    ax.set_xlim(0, 14)
    ax.set_ylim(0, 8.5)
    ax.axis("off")
    fig.patch.set_facecolor("#0F172A")
    ax.set_facecolor("#0F172A")

    ax.text(
        7.0, 8.05,
        "IPL Player Performance Analytics — Star Schema Architecture",
        ha="center", va="center", fontsize=16, fontweight="bold", color="#F8FAFC"
    )
    ax.text(
        7.0, 7.68,
        "5 Conformed Dimensions  |  3 Fact Grains (Ball-by-Ball, Batting Innings, Bowling Innings)",
        ha="center", va="center", fontsize=10.5, color="#94A3B8"
    )

    def draw_box(x, y, w, h, title, cols, header_color, border_color="#334155"):
        rect = patches.FancyBboxPatch(
            (x, y), w, h, boxstyle="round,pad=0.04,rounding_size=0.12",
            facecolor="#1E293B", edgecolor=border_color, linewidth=1.6
        )
        ax.add_patch(rect)
        hdr = patches.FancyBboxPatch(
            (x, y + h - 0.42), w, 0.42, boxstyle="round,pad=0.04,rounding_size=0.10",
            facecolor=header_color, edgecolor=border_color, linewidth=1.0
        )
        ax.add_patch(hdr)
        ax.text(x + w / 2, y + h - 0.21, title, ha="center", va="center", fontsize=10, fontweight="bold", color="#FFFFFF")
        y_curr = y + h - 0.65
        for c in cols:
            ax.text(x + 0.14, y_curr, c, ha="left", va="center", fontsize=8.3, color="#E2E8F0", family="monospace")
            y_curr -= 0.23

    # Dimensions (left & right)
    draw_box(0.4, 5.2, 3.2, 2.0, "DIM_SEASON (17 rows)",
             ["PK season_id", "   season_label", "   season_year", "   era_label", "   total_matches"], "#1D4ED8")
    draw_box(0.4, 2.7, 3.2, 2.1, "DIM_PLAYER (741 rows)",
             ["PK player_id", "   player_name", "   primary_role", "   first_season / last_season", "   teams_played"], "#1D4ED8")
    draw_box(0.4, 0.35, 3.2, 1.95, "DIM_TEAM (15 rows)",
             ["PK team_id", "   team_name", "   team_short_code", "   historical_names", "   is_active_2024"], "#1D4ED8")

    draw_box(10.4, 4.9, 3.2, 2.3, "DIM_MATCH (1,095 rows)",
             ["PK match_id", "FK season_id, venue_id", "   match_date, match_type", "   result, winner_id", "   is_super_over_match, method"], "#1D4ED8")
    draw_box(10.4, 1.5, 3.2, 2.2, "DIM_VENUE (36 rows)",
             ["PK venue_id", "   venue_name", "   city (51 imputed)", "   country", "   raw_venue_variants"], "#1D4ED8")

    # Facts (center)
    draw_box(4.7, 4.75, 4.6, 2.55, "FACT_DELIVERIES (260,920 rows)",
             ["PK delivery_id", "FK match_id, season_id, venue_id", "FK batter_id, bowler_id, non_striker_id",
              "   inning, over_num, ball_num, phase", "   batsman_runs, is_legal_ball_batter/bowler",
              "   is_batter_out, is_bowler_wicket", "   is_super_over, ball_quality_flag"], "#D97706", "#F59E0B")

    draw_box(4.7, 2.4, 4.6, 2.05, "FACT_PLAYER_BATTING_INNINGS (16,842)",
             ["PK batting_innings_id", "FK match_id, season_id, venue_id, player_id",
              "   runs_scored, balls_faced, fours, sixes", "   is_dismissed, is_not_out, is_retired_hurt",
              "   is_fifty, is_hundred, strike_rate"], "#059669", "#10B981")

    draw_box(4.7, 0.25, 4.6, 1.9, "FACT_PLAYER_BOWLING_INNINGS (12,978)",
             ["PK bowling_innings_id", "FK match_id, season_id, venue_id, player_id",
              "   legal_balls_bowled, overs_notation", "   runs_conceded, wickets_taken, maidens",
              "   economy_rate, is_four_wkt_haul"], "#059669", "#10B981")

    # Connector lines
    connectors = [
        ((3.6, 6.2), (4.7, 6.2)),
        ((3.6, 5.9), (4.7, 3.7)),
        ((3.6, 3.8), (4.7, 5.7)),
        ((3.6, 3.5), (4.7, 3.4)),
        ((3.6, 3.2), (4.7, 1.3)),
        ((3.6, 1.3), (4.7, 3.0)),
        ((3.6, 1.1), (4.7, 1.0)),
        ((10.4, 6.0), (9.3, 6.0)),
        ((10.4, 5.4), (9.3, 3.6)),
        ((10.4, 2.6), (9.3, 5.4)),
        ((10.4, 2.3), (9.3, 3.2)),
        ((10.4, 2.0), (9.3, 1.2)),
    ]
    for p1, p2 in connectors:
        ax.annotate("", xy=p2, xytext=p1, arrowprops=dict(arrowstyle="-|>", color="#64748B", lw=1.2, alpha=0.85))

    plt.tight_layout()
    fig.savefig(out_path, dpi=180, facecolor=fig.get_facecolor(), bbox_inches="tight")
    plt.close(fig)


def generate_charts() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    sns.set_theme(style="whitegrid")

    draw_star_schema(ASSETS_DIR / "star_schema_diagram.png")

    players = pd.read_csv(CLEAN_DIR / "dim_player.csv")
    bat = pd.read_csv(CLEAN_DIR / "fact_player_batting_innings.csv").merge(
        players[["player_id", "player_name"]], on="player_id"
    )
    bowl = pd.read_csv(CLEAN_DIR / "fact_player_bowling_innings.csv").merge(
        players[["player_id", "player_name"]], on="player_id"
    )
    deliv = pd.read_csv(CLEAN_DIR / "fact_deliveries.csv")

    # 1. 5 Sample Players Verification Chart
    sample = ["V Kohli", "S Dhawan", "RG Sharma", "DA Warner", "MS Dhoni"]
    b5 = (
        bat[bat["player_name"].isin(sample)]
        .groupby("player_name")
        .agg(runs=("runs_scored", "sum"), outs=("is_dismissed", "sum"), not_outs=("is_not_out", "sum"), balls=("balls_faced", "sum"))
        .reset_index()
    )
    b5["avg"] = (b5["runs"] / b5["outs"]).round(2)
    b5["sr"] = (b5["runs"] * 100 / b5["balls"]).round(2)
    b5 = b5.sort_values("runs", ascending=False)

    fig, axes = plt.subplots(1, 3, figsize=(15, 4.8))
    sns.barplot(data=b5, x="player_name", y="runs", hue="player_name", palette="viridis", legend=False, ax=axes[0])
    axes[0].set_title("Total IPL Runs (2008–2024)", fontweight="bold")
    axes[0].set_xlabel("")
    axes[0].set_ylabel("Runs")
    axes[0].tick_params(axis="x", rotation=18)
    for c in axes[0].containers:
        axes[0].bar_label(c, fmt="%.0f", padding=3, fontsize=9)

    sns.barplot(data=b5, x="player_name", y="avg", hue="player_name", palette="crest", legend=False, ax=axes[1])
    axes[1].set_title("Batting Average (Not-Out Adjusted)", fontweight="bold")
    axes[1].set_xlabel("")
    axes[1].set_ylabel("Average")
    axes[1].tick_params(axis="x", rotation=18)
    for c in axes[1].containers:
        axes[1].bar_label(c, fmt="%.2f", padding=3, fontsize=9)

    sns.barplot(data=b5, x="player_name", y="sr", hue="player_name", palette="flare", legend=False, ax=axes[2])
    axes[2].set_title("Career Strike Rate (Excl. Wides)", fontweight="bold")
    axes[2].set_xlabel("")
    axes[2].set_ylabel("Strike Rate")
    axes[2].tick_params(axis="x", rotation=18)
    for c in axes[2].containers:
        axes[2].bar_label(c, fmt="%.2f", padding=3, fontsize=9)

    fig.suptitle("5 Sample Players — Verified Against Official IPL Stats (2008–2024)", fontsize=13, fontweight="bold", y=1.03)
    plt.tight_layout()
    fig.savefig(ASSETS_DIR / "five_players_verification.png", dpi=180, bbox_inches="tight")
    plt.close(fig)

    # 2. Season Orange & Purple Cap Trend
    sb = bat.groupby(["season_id", "player_name"])["runs_scored"].sum().reset_index()
    orange = sb.sort_values(["season_id", "runs_scored"], ascending=[True, False]).groupby("season_id").first().reset_index()

    sw = bowl.groupby(["season_id", "player_name"])["wickets_taken"].sum().reset_index()
    purple = sw.sort_values(["season_id", "wickets_taken"], ascending=[True, False]).groupby("season_id").first().reset_index()

    fig, ax1 = plt.subplots(figsize=(13, 5.2))
    ax1.plot(orange["season_id"], orange["runs_scored"], marker="o", color="#F59E0B", linewidth=2.5, label="Orange Cap Runs (Left)")
    for _, r in orange.iterrows():
        ax1.annotate(f"{r['player_name'].split()[-1]} ({int(r['runs_scored'])})",
                     (r["season_id"], r["runs_scored"]), textcoords="offset points", xytext=(0, 8),
                     ha="center", fontsize=7.5, color="#B45309")
    ax1.set_ylabel("Orange Cap Runs", color="#B45309", fontweight="bold")
    ax1.set_xticks(orange["season_id"])
    ax1.set_ylim(450, 1080)

    ax2 = ax1.twinx()
    ax2.plot(purple["season_id"], purple["wickets_taken"], marker="s", linestyle="--", color="#7C3AED", linewidth=2.2, label="Purple Cap Wickets (Right)")
    ax2.set_ylabel("Purple Cap Wickets", color="#6D28D9", fontweight="bold")
    ax2.set_ylim(15, 38)
    ax2.grid(False)

    ax1.set_title("IPL Season Leaders (2008–2024): Orange Cap Runs vs Purple Cap Wickets", fontsize=13, fontweight="bold")
    plt.tight_layout()
    fig.savefig(ASSETS_DIR / "season_orange_purple_caps.png", dpi=180, bbox_inches="tight")
    plt.close(fig)

    # 3. Phase Strike Rate Comparison (5 Players)
    ph = (
        deliv[deliv["is_super_over"] == 0]
        .merge(players[["player_id", "player_name"]], left_on="batter_id", right_on="player_id")
        .query("player_name in @sample")
        .groupby(["player_name", "phase"])
        .agg(runs=("batsman_runs", "sum"), balls=("is_legal_ball_batter", "sum"))
        .reset_index()
    )
    ph["strike_rate"] = (ph["runs"] * 100.0 / ph["balls"]).round(2)
    phase_order = ["Powerplay (1-6)", "Middle (7-15)", "Death (16-20)"]

    fig, ax = plt.subplots(figsize=(10.5, 5.2))
    sns.barplot(data=ph, x="player_name", y="strike_rate", hue="phase", hue_order=phase_order, palette="Set2", ax=ax)
    ax.set_title("Phase-Wise Batting Strike Rate Comparison (Excluding Super Overs)", fontsize=12.5, fontweight="bold")
    ax.set_xlabel("")
    ax.set_ylabel("Strike Rate")
    for c in ax.containers:
        ax.bar_label(c, fmt="%.1f", padding=2, fontsize=8)
    plt.tight_layout()
    fig.savefig(ASSETS_DIR / "player_comparison_phase_splits.png", dpi=180, bbox_inches="tight")
    plt.close(fig)

    print("Generated all PNG charts in", ASSETS_DIR)


if __name__ == "__main__":
    generate_charts()
