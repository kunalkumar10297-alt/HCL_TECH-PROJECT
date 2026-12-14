"""
Verification & Edge-Case Audit Script
====================================
Validates cleaned Star Schema tables against official IPL (2008-2024) records
for 5 sample batters and 3 sample bowlers, plus explicit checks for:
  1. Not-out innings (including retired hurt and non-striker-only innings)
  2. Ties in season and career rankings (RANK vs DENSE_RANK vs ROW_NUMBER)
  3. Missing/anomalous balls data (short non-final overs, >6-ball overs, super overs)
"""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
CLEAN_DIR = PROJECT_ROOT / "data" / "cleaned"

OFFICIAL_5_BATTERS = {
    "V Kohli": {"innings": 244, "not_outs": 37, "runs": 8004, "avg": 38.67, "sr": 131.97},
    "S Dhawan": {"innings": 221, "not_outs": 29, "runs": 6769, "avg": 35.26, "sr": 127.14},
    "RG Sharma": {"innings": 252, "not_outs": 29, "runs": 6628, "avg": 29.72, "sr": 131.14},
    "DA Warner": {"innings": 184, "not_outs": 22, "runs": 6565, "avg": 40.52, "sr": 139.77},
    "MS Dhoni": {"innings": 229, "not_outs": 95, "runs": 5243, "avg": 39.13, "sr": 137.54},
}

OFFICIAL_SAMPLE_BOWLERS = {
    "YS Chahal": {"wickets": 205, "econ": 7.84},
    "SP Narine": {"wickets": 180, "econ": 6.73},
    "JJ Bumrah": {"wickets": 165, "econ": 7.30},
}


def verify_all() -> dict:
    dim_player = pd.read_csv(CLEAN_DIR / "dim_player.csv")
    bat = pd.read_csv(CLEAN_DIR / "fact_player_batting_innings.csv")
    bowl = pd.read_csv(CLEAN_DIR / "fact_player_bowling_innings.csv")
    deliv = pd.read_csv(CLEAN_DIR / "fact_deliveries.csv")

    bat_p = bat.merge(dim_player[["player_id", "player_name"]], on="player_id", how="left")
    bowl_p = bowl.merge(dim_player[["player_id", "player_name"]], on="player_id", how="left")

    bat_career = (
        bat_p.groupby("player_name")
        .agg(
            innings=("batting_innings_id", "count"),
            not_outs=("is_not_out", "sum"),
            retired_hurt=("is_retired_hurt", "sum"),
            dismissals=("is_dismissed", "sum"),
            runs=("runs_scored", "sum"),
            balls_faced=("balls_faced", "sum"),
            fours=("fours", "sum"),
            sixes=("sixes", "sum"),
            fifties=("is_fifty", "sum"),
            hundreds=("is_hundred", "sum"),
            high_score=("runs_scored", "max"),
        )
        .reset_index()
    )
    bat_career["average"] = (bat_career["runs"] / bat_career["dismissals"].replace(0, float("nan"))).astype(float).round(2)
    bat_career["strike_rate"] = (bat_career["runs"] * 100.0 / bat_career["balls_faced"].replace(0, float("nan"))).astype(float).round(2)

    print("=== 5 SAMPLE BATTERS VERIFICATION (vs Official IPL 2008-2024 Stats) ===")
    batter_report = []
    for pname, exp in OFFICIAL_5_BATTERS.items():
        row = bat_career[bat_career["player_name"] == pname].iloc[0]
        assert int(row["innings"]) == exp["innings"], f"{pname} innings mismatch: {row['innings']} vs {exp['innings']}"
        assert int(row["not_outs"]) == exp["not_outs"], f"{pname} NO mismatch: {row['not_outs']} vs {exp['not_outs']}"
        assert int(row["runs"]) == exp["runs"], f"{pname} runs mismatch: {row['runs']} vs {exp['runs']}"
        assert abs(float(row["average"]) - exp["avg"]) <= 0.01, f"{pname} avg mismatch"
        assert abs(float(row["strike_rate"]) - exp["sr"]) <= 0.01, f"{pname} SR mismatch"

        rec = {
            "player_name": pname,
            "innings": int(row["innings"]),
            "not_outs": int(row["not_outs"]),
            "retired_hurt": int(row["retired_hurt"]),
            "runs": int(row["runs"]),
            "balls_faced": int(row["balls_faced"]),
            "average": float(row["average"]),
            "strike_rate": float(row["strike_rate"]),
            "fifties": int(row["fifties"]),
            "hundreds": int(row["hundreds"]),
            "high_score": int(row["high_score"]),
            "official_match": "EXACT_MATCH",
        }
        batter_report.append(rec)
        print(
            f"  [PASS] {pname:10s} | Inn={rec['innings']:3d} | NO={rec['not_outs']:2d} (RH={rec['retired_hurt']}) "
            f"| Runs={rec['runs']:4d} | BF={rec['balls_faced']:4d} | Avg={rec['average']:.2f} | SR={rec['strike_rate']:.2f}"
        )

    bowl_career = (
        bowl_p.groupby("player_name")
        .agg(
            innings=("bowling_innings_id", "count"),
            legal_balls=("legal_balls_bowled", "sum"),
            runs_conceded=("runs_conceded", "sum"),
            wickets=("wickets_taken", "sum"),
            maidens=("maidens", "sum"),
        )
        .reset_index()
    )
    bowl_career["economy"] = (bowl_career["runs_conceded"] * 6.0 / bowl_career["legal_balls"].replace(0, float("nan"))).astype(float).round(2)
    bowl_career["bowl_avg"] = (bowl_career["runs_conceded"] / bowl_career["wickets"].replace(0, float("nan"))).astype(float).round(2)
    bowl_career["bowl_sr"] = (bowl_career["legal_balls"] / bowl_career["wickets"].replace(0, float("nan"))).astype(float).round(2)
    bowl_career["rank_min"] = bowl_career["wickets"].rank(method="min", ascending=False).astype(int)
    bowl_career["dense_rank"] = bowl_career["wickets"].rank(method="dense", ascending=False).astype(int)

    print("\n=== SAMPLE BOWLERS VERIFICATION ===")
    bowler_report = []
    for pname, exp in OFFICIAL_SAMPLE_BOWLERS.items():
        row = bowl_career[bowl_career["player_name"] == pname].iloc[0]
        assert int(row["wickets"]) == exp["wickets"], f"{pname} wickets mismatch"
        assert abs(float(row["economy"]) - exp["econ"]) <= 0.01, f"{pname} economy mismatch"
        rec = {
            "player_name": pname,
            "innings": int(row["innings"]),
            "wickets": int(row["wickets"]),
            "economy": float(row["economy"]),
            "bowl_avg": float(row["bowl_avg"]),
            "bowl_sr": float(row["bowl_sr"]),
            "all_time_rank": int(row["rank_min"]),
            "official_match": "EXACT_MATCH",
        }
        bowler_report.append(rec)
        print(
            f"  [PASS] {pname:10s} | Inn={rec['innings']:3d} | Wkts={rec['wickets']:3d} "
            f"| Econ={rec['economy']:.2f} | Avg={rec['bowl_avg']:.2f} | SR={rec['bowl_sr']:.2f} | Rank=#{rec['all_time_rank']}"
        )

    # Check ties in rank
    tied_all_time_bowl = bowl_career[bowl_career.duplicated(subset=["wickets"], keep=False) & (bowl_career["rank_min"] <= 10)]
    print("\n=== TIES IN RANK AUDIT ===")
    print("  All-time Top-10 Bowling Ties:")
    for _, r in tied_all_time_bowl.sort_values("wickets", ascending=False).iterrows():
        print(f"    Rank {int(r['rank_min'])} (Dense {int(r['dense_rank'])}): {r['player_name']} ({int(r['wickets'])} wkts)")

    season_bat = (
        bat_p.groupby(["season_id", "player_name"])["runs_scored"]
        .sum()
        .reset_index()
    )
    season_bat["rank_min"] = season_bat.groupby("season_id")["runs_scored"].rank(method="min", ascending=False).astype(int)
    season_bat_ties = season_bat[season_bat.duplicated(subset=["season_id", "runs_scored"], keep=False) & (season_bat["rank_min"] <= 20)]

    season_bowl = (
        bowl_p.groupby(["season_id", "player_name"])["wickets_taken"]
        .sum()
        .reset_index()
    )
    season_bowl["rank_min"] = season_bowl.groupby("season_id")["wickets_taken"].rank(method="min", ascending=False).astype(int)
    season_bowl_ties = season_bowl[season_bowl.duplicated(subset=["season_id", "wickets_taken"], keep=False) & (season_bowl["rank_min"] <= 10)]

    print(f"  Top-20 Season Batting Tied Rows: {len(season_bat_ties)}")
    print(f"  Top-10 Season Bowling Tied Rows: {len(season_bowl_ties)}")

    # Missing/anomalous balls audit
    q_counts = deliv["ball_quality_flag"].value_counts().to_dict()
    print("\n=== BALL-BY-BALL QUALITY FLAGS ===")
    for k, v in q_counts.items():
        print(f"  {k:24s}: {v:,} deliveries")

    result = {
        "batters_verified": batter_report,
        "bowlers_verified": bowler_report,
        "top20_season_batting_ties": int(len(season_bat_ties)),
        "top10_season_bowling_ties": int(len(season_bowl_ties)),
        "ball_quality_flags": {k: int(v) for k, v in q_counts.items()},
    }
    with open(CLEAN_DIR / "verification_report.json", "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2)
    return result


if __name__ == "__main__":
    verify_all()
