"""
IPL Player Performance Analytics - Python Data Cleaning & Star Schema ETL Pipeline
==================================================================================
Reads raw Kaggle IPL CSVs (matches.csv, deliveries.csv), audits and resolves data
quality issues (season formats, missing cities, team/venue canonicalization,
super over separation, non-striker run-outs, retired hurt vs retired out, wide vs
no-ball legal delivery rules, missing/extra balls per over), and outputs a clean
Star Schema dataset ready for Oracle SQL loading and Power BI reporting.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = PROJECT_ROOT / "data" / "raw"
CLEAN_DIR = PROJECT_ROOT / "data" / "cleaned"

SEASON_YEAR_MAP: dict[str, int] = {
    "2007/08": 2008,
    "2009": 2009,
    "2009/10": 2010,
    "2011": 2011,
    "2012": 2012,
    "2013": 2013,
    "2014": 2014,
    "2015": 2015,
    "2016": 2016,
    "2017": 2017,
    "2018": 2018,
    "2019": 2019,
    "2020/21": 2020,
    "2021": 2021,
    "2022": 2022,
    "2023": 2023,
    "2024": 2024,
}

TEAM_CANONICAL_MAP: dict[str, str] = {
    "Delhi Daredevils": "Delhi Capitals",
    "Delhi Capitals": "Delhi Capitals",
    "Kings XI Punjab": "Punjab Kings",
    "Punjab Kings": "Punjab Kings",
    "Royal Challengers Bangalore": "Royal Challengers Bengaluru",
    "Royal Challengers Bengaluru": "Royal Challengers Bengaluru",
    "Rising Pune Supergiants": "Rising Pune Supergiant",
    "Rising Pune Supergiant": "Rising Pune Supergiant",
    "Chennai Super Kings": "Chennai Super Kings",
    "Deccan Chargers": "Deccan Chargers",
    "Gujarat Lions": "Gujarat Lions",
    "Gujarat Titans": "Gujarat Titans",
    "Kochi Tuskers Kerala": "Kochi Tuskers Kerala",
    "Kolkata Knight Riders": "Kolkata Knight Riders",
    "Lucknow Super Giants": "Lucknow Super Giants",
    "Mumbai Indians": "Mumbai Indians",
    "Pune Warriors": "Pune Warriors",
    "Rajasthan Royals": "Rajasthan Royals",
    "Sunrisers Hyderabad": "Sunrisers Hyderabad",
}

TEAM_SHORT_CODE: dict[str, str] = {
    "Chennai Super Kings": "CSK",
    "Deccan Chargers": "DCG",
    "Delhi Capitals": "DC",
    "Gujarat Lions": "GL",
    "Gujarat Titans": "GT",
    "Kochi Tuskers Kerala": "KTK",
    "Kolkata Knight Riders": "KKR",
    "Lucknow Super Giants": "LSG",
    "Mumbai Indians": "MI",
    "Pune Warriors": "PW",
    "Punjab Kings": "PBKS",
    "Rajasthan Royals": "RR",
    "Rising Pune Supergiant": "RPS",
    "Royal Challengers Bengaluru": "RCB",
    "Sunrisers Hyderabad": "SRH",
}

ACTIVE_2024_TEAMS = {
    "Chennai Super Kings",
    "Delhi Capitals",
    "Gujarat Titans",
    "Kolkata Knight Riders",
    "Lucknow Super Giants",
    "Mumbai Indians",
    "Punjab Kings",
    "Rajasthan Royals",
    "Royal Challengers Bengaluru",
    "Sunrisers Hyderabad",
}

VENUE_CANONICAL_MAP: dict[str, tuple[str, str, str]] = {
    "Arun Jaitley Stadium": ("Arun Jaitley Stadium, Delhi", "Delhi", "India"),
    "Arun Jaitley Stadium, Delhi": ("Arun Jaitley Stadium, Delhi", "Delhi", "India"),
    "Feroz Shah Kotla": ("Arun Jaitley Stadium, Delhi", "Delhi", "India"),
    "Barabati Stadium": ("Barabati Stadium, Cuttack", "Cuttack", "India"),
    "Barsapara Cricket Stadium, Guwahati": ("Barsapara Cricket Stadium, Guwahati", "Guwahati", "India"),
    "Bharat Ratna Shri Atal Bihari Vajpayee Ekana Cricket Stadium, Lucknow": (
        "Ekana Cricket Stadium, Lucknow",
        "Lucknow",
        "India",
    ),
    "Brabourne Stadium": ("Brabourne Stadium, Mumbai", "Mumbai", "India"),
    "Brabourne Stadium, Mumbai": ("Brabourne Stadium, Mumbai", "Mumbai", "India"),
    "Buffalo Park": ("Buffalo Park, East London", "East London", "South Africa"),
    "De Beers Diamond Oval": ("De Beers Diamond Oval, Kimberley", "Kimberley", "South Africa"),
    "Dr DY Patil Sports Academy": ("Dr DY Patil Sports Academy, Mumbai", "Mumbai", "India"),
    "Dr DY Patil Sports Academy, Mumbai": ("Dr DY Patil Sports Academy, Mumbai", "Mumbai", "India"),
    "Dr. Y.S. Rajasekhara Reddy ACA-VDCA Cricket Stadium": (
        "ACA-VDCA Cricket Stadium, Visakhapatnam",
        "Visakhapatnam",
        "India",
    ),
    "Dr. Y.S. Rajasekhara Reddy ACA-VDCA Cricket Stadium, Visakhapatnam": (
        "ACA-VDCA Cricket Stadium, Visakhapatnam",
        "Visakhapatnam",
        "India",
    ),
    "Dubai International Cricket Stadium": ("Dubai International Cricket Stadium, Dubai", "Dubai", "UAE"),
    "Eden Gardens": ("Eden Gardens, Kolkata", "Kolkata", "India"),
    "Eden Gardens, Kolkata": ("Eden Gardens, Kolkata", "Kolkata", "India"),
    "Green Park": ("Green Park, Kanpur", "Kanpur", "India"),
    "Himachal Pradesh Cricket Association Stadium": ("HPCA Stadium, Dharamsala", "Dharamsala", "India"),
    "Himachal Pradesh Cricket Association Stadium, Dharamsala": (
        "HPCA Stadium, Dharamsala",
        "Dharamsala",
        "India",
    ),
    "Holkar Cricket Stadium": ("Holkar Cricket Stadium, Indore", "Indore", "India"),
    "JSCA International Stadium Complex": ("JSCA International Stadium Complex, Ranchi", "Ranchi", "India"),
    "Kingsmead": ("Kingsmead, Durban", "Durban", "South Africa"),
    "M Chinnaswamy Stadium": ("M. Chinnaswamy Stadium, Bengaluru", "Bengaluru", "India"),
    "M Chinnaswamy Stadium, Bengaluru": ("M. Chinnaswamy Stadium, Bengaluru", "Bengaluru", "India"),
    "M.Chinnaswamy Stadium": ("M. Chinnaswamy Stadium, Bengaluru", "Bengaluru", "India"),
    "MA Chidambaram Stadium": ("MA Chidambaram Stadium, Chepauk, Chennai", "Chennai", "India"),
    "MA Chidambaram Stadium, Chepauk": ("MA Chidambaram Stadium, Chepauk, Chennai", "Chennai", "India"),
    "MA Chidambaram Stadium, Chepauk, Chennai": ("MA Chidambaram Stadium, Chepauk, Chennai", "Chennai", "India"),
    "Maharaja Yadavindra Singh International Cricket Stadium, Mullanpur": (
        "Maharaja Yadavindra Singh Stadium, Mullanpur",
        "Mullanpur",
        "India",
    ),
    "Maharashtra Cricket Association Stadium": ("MCA Stadium, Pune", "Pune", "India"),
    "Maharashtra Cricket Association Stadium, Pune": ("MCA Stadium, Pune", "Pune", "India"),
    "Subrata Roy Sahara Stadium": ("MCA Stadium, Pune", "Pune", "India"),
    "Narendra Modi Stadium, Ahmedabad": ("Narendra Modi Stadium, Ahmedabad", "Ahmedabad", "India"),
    "Sardar Patel Stadium, Motera": ("Narendra Modi Stadium, Ahmedabad", "Ahmedabad", "India"),
    "Nehru Stadium": ("Nehru Stadium, Kochi", "Kochi", "India"),
    "New Wanderers Stadium": ("New Wanderers Stadium, Johannesburg", "Johannesburg", "South Africa"),
    "Newlands": ("Newlands, Cape Town", "Cape Town", "South Africa"),
    "OUTsurance Oval": ("Mangaung Oval, Bloemfontein", "Bloemfontein", "South Africa"),
    "Punjab Cricket Association IS Bindra Stadium": ("IS Bindra Stadium, Mohali", "Mohali", "India"),
    "Punjab Cricket Association IS Bindra Stadium, Mohali": ("IS Bindra Stadium, Mohali", "Mohali", "India"),
    "Punjab Cricket Association IS Bindra Stadium, Mohali, Chandigarh": (
        "IS Bindra Stadium, Mohali",
        "Mohali",
        "India",
    ),
    "Punjab Cricket Association Stadium, Mohali": ("IS Bindra Stadium, Mohali", "Mohali", "India"),
    "Rajiv Gandhi International Stadium": ("Rajiv Gandhi International Stadium, Hyderabad", "Hyderabad", "India"),
    "Rajiv Gandhi International Stadium, Uppal": (
        "Rajiv Gandhi International Stadium, Hyderabad",
        "Hyderabad",
        "India",
    ),
    "Rajiv Gandhi International Stadium, Uppal, Hyderabad": (
        "Rajiv Gandhi International Stadium, Hyderabad",
        "Hyderabad",
        "India",
    ),
    "Saurashtra Cricket Association Stadium": ("Saurashtra Cricket Association Stadium, Rajkot", "Rajkot", "India"),
    "Sawai Mansingh Stadium": ("Sawai Mansingh Stadium, Jaipur", "Jaipur", "India"),
    "Sawai Mansingh Stadium, Jaipur": ("Sawai Mansingh Stadium, Jaipur", "Jaipur", "India"),
    "Shaheed Veer Narayan Singh International Stadium": (
        "Shaheed Veer Narayan Singh Stadium, Raipur",
        "Raipur",
        "India",
    ),
    "Sharjah Cricket Stadium": ("Sharjah Cricket Stadium, Sharjah", "Sharjah", "UAE"),
    "Sheikh Zayed Stadium": ("Sheikh Zayed Stadium, Abu Dhabi", "Abu Dhabi", "UAE"),
    "Zayed Cricket Stadium, Abu Dhabi": ("Sheikh Zayed Stadium, Abu Dhabi", "Abu Dhabi", "UAE"),
    "St George's Park": ("St George's Park, Port Elizabeth", "Port Elizabeth", "South Africa"),
    "SuperSport Park": ("SuperSport Park, Centurion", "Centurion", "South Africa"),
    "Vidarbha Cricket Association Stadium, Jamtha": ("VCA Stadium, Nagpur", "Nagpur", "India"),
    "Wankhede Stadium": ("Wankhede Stadium, Mumbai", "Mumbai", "India"),
    "Wankhede Stadium, Mumbai": ("Wankhede Stadium, Mumbai", "Mumbai", "India"),
}

BOWLER_DISMISSAL_KINDS = {
    "caught",
    "bowled",
    "lbw",
    "caught and bowled",
    "stumped",
    "hit wicket",
}


def assign_era(season_year: int) -> str:
    if season_year <= 2012:
        return "2008-2012 (Foundation)"
    if season_year <= 2017:
        return "2013-2017 (Consolidation)"
    if season_year <= 2021:
        return "2018-2021 (Modern T20)"
    return "2022-2024 (Impact Player Era)"


def assign_phase(over_num: int) -> str:
    if over_num < 6:
        return "Powerplay (1-6)"
    if over_num < 15:
        return "Middle (7-15)"
    return "Death (16-20)"


def run_pipeline() -> dict[str, Any]:
    CLEAN_DIR.mkdir(parents=True, exist_ok=True)

    matches_raw = pd.read_csv(RAW_DIR / "matches.csv")
    deliveries_raw = pd.read_csv(RAW_DIR / "deliveries.csv")

    dq: dict[str, Any] = {
        "raw_row_counts": {
            "matches": int(len(matches_raw)),
            "deliveries": int(len(deliveries_raw)),
        },
        "raw_null_counts": {
            "matches": {k: int(v) for k, v in matches_raw.isna().sum().items() if v > 0},
            "deliveries": {k: int(v) for k, v in deliveries_raw.isna().sum().items() if v > 0},
        },
    }

    # --- 1. Clean matches & build dimensions ---
    matches = matches_raw.copy()
    matches["season_id"] = matches["season"].astype(str).map(SEASON_YEAR_MAP)
    if matches["season_id"].isna().any():
        unmapped = matches.loc[matches["season_id"].isna(), "season"].unique().tolist()
        raise ValueError(f"Unmapped season values: {unmapped}")

    # Canonicalize venues and impute missing cities deterministically from venue mapping
    venue_info = matches["venue"].map(VENUE_CANONICAL_MAP)
    if venue_info.isna().any():
        unmapped_v = matches.loc[venue_info.isna(), "venue"].unique().tolist()
        raise ValueError(f"Unmapped venue values: {unmapped_v}")

    matches["venue_canonical"] = venue_info.map(lambda x: x[0])
    matches["city_clean"] = matches["city"].fillna(venue_info.map(lambda x: x[1]))
    matches["country"] = venue_info.map(lambda x: x[2])
    matches["city_clean"] = matches["city_clean"].replace({"Bangalore": "Bengaluru"})

    dq["missing_city_imputed"] = int(matches_raw["city"].isna().sum())
    dq["raw_venue_count"] = int(matches_raw["venue"].nunique())

    # Canonicalize teams
    for col in ["team1", "team2", "toss_winner", "winner"]:
        matches[f"{col}_canonical"] = matches[col].map(TEAM_CANONICAL_MAP)

    # dim_team
    canonical_teams = sorted(set(TEAM_CANONICAL_MAP.values()))
    hist_by_team: dict[str, list[str]] = {}
    for raw_t, can_t in TEAM_CANONICAL_MAP.items():
        hist_by_team.setdefault(can_t, []).append(raw_t)

    dim_team = pd.DataFrame(
        [
            {
                "team_id": idx + 1,
                "team_name": team_name,
                "team_short_code": TEAM_SHORT_CODE[team_name],
                "historical_names": " | ".join(sorted(hist_by_team[team_name])),
                "is_active_2024": 1 if team_name in ACTIVE_2024_TEAMS else 0,
            }
            for idx, team_name in enumerate(canonical_teams)
        ]
    )
    team_id_map = dict(zip(dim_team["team_name"], dim_team["team_id"]))
    dq["canonical_team_count"] = int(len(dim_team))

    # dim_venue
    venue_groups = (
        matches.groupby("venue_canonical")
        .agg(
            city=("city_clean", "first"),
            country=("country", "first"),
            raw_venue_variants=("venue", lambda s: " | ".join(sorted(s.unique()))),
        )
        .reset_index()
        .sort_values("venue_canonical")
        .reset_index(drop=True)
    )
    venue_groups.insert(0, "venue_id", range(1, len(venue_groups) + 1))
    dim_venue = venue_groups.rename(columns={"venue_canonical": "venue_name"})
    venue_id_map = dict(zip(dim_venue["venue_name"], dim_venue["venue_id"]))
    dq["canonical_venue_count"] = int(len(dim_venue))

    # dim_season
    season_df = (
        matches.groupby("season_id")
        .agg(
            season_label=("season", "first"),
            total_matches=("id", "count"),
            first_match_date=("date", "min"),
            last_match_date=("date", "max"),
        )
        .reset_index()
        .sort_values("season_id")
    )
    season_df["season_year"] = season_df["season_id"]
    season_df["era_label"] = season_df["season_year"].map(assign_era)
    dim_season = season_df[
        ["season_id", "season_label", "season_year", "era_label", "total_matches", "first_match_date", "last_match_date"]
    ]

    # --- 2. Clean deliveries & audit cricket edge cases ---
    deliv = deliveries_raw.copy()
    match_season_map = dict(zip(matches["id"], matches["season_id"]))
    match_venue_map = dict(zip(matches["id"], matches["venue_canonical"].map(venue_id_map)))

    deliv["season_id"] = deliv["match_id"].map(match_season_map)
    deliv["venue_id"] = deliv["match_id"].map(match_venue_map)
    deliv["batting_team_canonical"] = deliv["batting_team"].map(TEAM_CANONICAL_MAP)
    deliv["bowling_team_canonical"] = deliv["bowling_team"].map(TEAM_CANONICAL_MAP)
    deliv["batting_team_id"] = deliv["batting_team_canonical"].map(team_id_map)
    deliv["bowling_team_id"] = deliv["bowling_team_canonical"].map(team_id_map)

    deliv["is_super_over"] = (deliv["inning"] > 2).astype(int)
    deliv["phase"] = deliv["over"].map(assign_phase)
    deliv["extras_type_clean"] = deliv["extras_type"].fillna("none")

    # Official IPL/Cricinfo ball-counting rules:
    # - Batter balls faced: excludes wides, includes no-balls, byes, leg-byes
    # - Bowler legal balls: excludes both wides and no-balls
    # - Bowler runs conceded: batsman_runs + wide/noball extras (excludes byes, legbyes, penalty)
    deliv["is_legal_ball_batter"] = (deliv["extras_type_clean"] != "wides").astype(int)
    deliv["is_legal_ball_bowler"] = (~deliv["extras_type_clean"].isin(["wides", "noballs"])).astype(int)
    deliv["bowler_runs_conceded"] = deliv["batsman_runs"] + np.where(
        deliv["extras_type_clean"].isin(["wides", "noballs"]), deliv["extra_runs"], 0
    )

    deliv["dismissal_kind_clean"] = deliv["dismissal_kind"].fillna("none")
    deliv["is_batter_out"] = (
        (deliv["is_wicket"] == 1) & (deliv["dismissal_kind_clean"] != "retired hurt")
    ).astype(int)
    deliv["is_bowler_wicket"] = (
        (deliv["is_wicket"] == 1) & (deliv["dismissal_kind_clean"].isin(BOWLER_DISMISSAL_KINDS))
    ).astype(int)

    deliv["is_dot_ball"] = ((deliv["total_runs"] == 0) & (deliv["is_legal_ball_bowler"] == 1)).astype(int)
    deliv["is_four"] = (deliv["batsman_runs"] == 4).astype(int)
    deliv["is_six"] = (deliv["batsman_runs"] == 6).astype(int)

    # Audit over ball counts in normal innings (inning <= 2) for missing/extra balls
    norm_mask = deliv["is_super_over"] == 0
    max_over_map = deliv[norm_mask].groupby(["match_id", "inning"])["over"].transform("max")
    deliv["is_last_over_of_innings"] = 0
    deliv.loc[norm_mask, "is_last_over_of_innings"] = (
        deliv.loc[norm_mask, "over"] == max_over_map
    ).astype(int)

    over_legal_counts = (
        deliv[norm_mask]
        .groupby(["match_id", "inning", "over"])["is_legal_ball_bowler"]
        .transform("sum")
    )
    deliv["over_legal_balls"] = np.nan
    deliv.loc[norm_mask, "over_legal_balls"] = over_legal_counts

    def flag_ball_quality(row_so: int, is_last: int, legal_cnt: float) -> str:
        if row_so == 1:
            return "SUPER_OVER"
        if is_last == 0 and legal_cnt < 6:
            return "SHORT_NON_FINAL_OVER"
        if legal_cnt > 6:
            return "EXTRA_BALLS_OVER"
        return "OK"

    deliv["ball_quality_flag"] = [
        flag_ball_quality(so, il, lc)
        for so, il, lc in zip(
            deliv["is_super_over"], deliv["is_last_over_of_innings"], deliv["over_legal_balls"].fillna(6)
        )
    ]

    short_overs_df = (
        deliv[(deliv["ball_quality_flag"] == "SHORT_NON_FINAL_OVER")][
            ["match_id", "inning", "over", "over_legal_balls"]
        ]
        .drop_duplicates()
        .sort_values(["match_id", "inning", "over"])
    )
    extra_overs_df = (
        deliv[(deliv["ball_quality_flag"] == "EXTRA_BALLS_OVER")][
            ["match_id", "inning", "over", "over_legal_balls"]
        ]
        .drop_duplicates()
        .sort_values(["match_id", "inning", "over"])
    )

    dq["super_over_deliveries"] = int((deliv["is_super_over"] == 1).sum())
    dq["normal_deliveries"] = int((deliv["is_super_over"] == 0).sum())
    dq["non_striker_dismissals"] = int(
        ((deliv["is_wicket"] == 1) & (deliv["player_dismissed"] == deliv["non_striker"])).sum()
    )
    dq["retired_hurt_events"] = int((deliv["dismissal_kind_clean"] == "retired hurt").sum())
    dq["retired_out_events"] = int((deliv["dismissal_kind_clean"] == "retired out").sum())
    dq["obstructing_field_events"] = int((deliv["dismissal_kind_clean"] == "obstructing the field").sum())
    dq["short_non_final_overs_count"] = int(len(short_overs_df))
    dq["short_non_final_overs_examples"] = short_overs_df.to_dict(orient="records")
    dq["extra_legal_ball_overs_count"] = int(len(extra_overs_df))
    dq["matches_with_no_result"] = int((matches["result"] == "no result").sum())
    dq["matches_with_dls_method"] = int(matches["method"].notna().sum())

    # --- 3. Build dim_player ---
    norm_deliv = deliv[deliv["is_super_over"] == 0].copy()

    bat_players = set(deliv["batter"].dropna()) | set(deliv["non_striker"].dropna())
    bowl_players = set(deliv["bowler"].dropna())
    all_players = sorted(
        bat_players
        | bowl_players
        | set(deliv["player_dismissed"].dropna())
        | set(deliv["fielder"].dropna())
        | set(matches["player_of_match"].dropna())
    )

    bat_match_cnt = norm_deliv.groupby("batter")["match_id"].nunique().to_dict()
    bowl_match_cnt = norm_deliv.groupby("bowler")["match_id"].nunique().to_dict()

    # Player season span & teams from batting, non-striker, bowling, and fielding appearances
    p_bat_meta = deliv.groupby("batter").agg(
        first_s=("season_id", "min"),
        last_s=("season_id", "max"),
        teams=("batting_team_canonical", lambda s: set(s)),
    )
    p_ns_meta = deliv.groupby("non_striker").agg(
        first_s=("season_id", "min"),
        last_s=("season_id", "max"),
        teams=("batting_team_canonical", lambda s: set(s)),
    )
    p_bowl_meta = deliv.groupby("bowler").agg(
        first_s=("season_id", "min"),
        last_s=("season_id", "max"),
        teams=("bowling_team_canonical", lambda s: set(s)),
    )
    p_field_meta = deliv.dropna(subset=["fielder"]).groupby("fielder").agg(
        first_s=("season_id", "min"),
        last_s=("season_id", "max"),
        teams=("bowling_team_canonical", lambda s: set(s)),
    )

    player_rows = []
    for idx, pname in enumerate(all_players, start=1):
        bm = bat_match_cnt.get(pname, 0)
        wm = bowl_match_cnt.get(pname, 0)
        if bm >= 10 and wm >= 10:
            role = "All-Rounder"
        elif wm > bm and wm >= 3:
            role = "Bowler"
        elif bm > 0:
            role = "Batter"
        else:
            role = "Fielder/Sub"

        seasons_list = []
        teams_set: set[str] = set()
        for meta in (p_bat_meta, p_ns_meta, p_bowl_meta, p_field_meta):
            if pname in meta.index:
                seasons_list.extend([int(meta.loc[pname, "first_s"]), int(meta.loc[pname, "last_s"])])
                teams_set |= meta.loc[pname, "teams"]

        player_rows.append(
            {
                "player_id": idx,
                "player_name": pname,
                "primary_role": role,
                "first_season": min(seasons_list) if seasons_list else pd.NA,
                "last_season": max(seasons_list) if seasons_list else pd.NA,
                "teams_played": " | ".join(sorted(teams_set)) if teams_set else "Unknown",
            }
        )

    dim_player = pd.DataFrame(player_rows)
    dim_player["first_season"] = dim_player["first_season"].astype("Int64")
    dim_player["last_season"] = dim_player["last_season"].astype("Int64")
    player_id_map = dict(zip(dim_player["player_name"], dim_player["player_id"]))
    dq["total_players"] = int(len(dim_player))

    # --- 4. Build dim_match ---
    dim_match = pd.DataFrame(
        {
            "match_id": matches["id"],
            "season_id": matches["season_id"],
            "match_date": matches["date"],
            "city": matches["city_clean"],
            "venue_id": matches["venue_canonical"].map(venue_id_map),
            "match_type": matches["match_type"],
            "team1_id": matches["team1_canonical"].map(team_id_map),
            "team2_id": matches["team2_canonical"].map(team_id_map),
            "toss_winner_id": matches["toss_winner_canonical"].map(team_id_map),
            "toss_decision": matches["toss_decision"],
            "winner_id": matches["winner_canonical"].map(team_id_map).astype("Int64"),
            "result": matches["result"],
            "result_margin": matches["result_margin"].astype("Int64"),
            "target_runs": matches["target_runs"].astype("Int64"),
            "target_overs": matches["target_overs"],
            "is_super_over_match": (matches["super_over"] == "Y").astype(int),
            "method": matches["method"].fillna("Standard"),
            "player_of_match_id": matches["player_of_match"].map(player_id_map).astype("Int64"),
            "umpire1": matches["umpire1"],
            "umpire2": matches["umpire2"],
        }
    )

    # --- 5. Build fact_deliveries ---
    deliv["delivery_id"] = range(1, len(deliv) + 1)
    deliv["batter_id"] = deliv["batter"].map(player_id_map)
    deliv["bowler_id"] = deliv["bowler"].map(player_id_map)
    deliv["non_striker_id"] = deliv["non_striker"].map(player_id_map)
    deliv["player_dismissed_id"] = deliv["player_dismissed"].map(player_id_map).astype("Int64")
    deliv["fielder_id"] = deliv["fielder"].map(player_id_map).astype("Int64")

    fact_deliveries = deliv[
        [
            "delivery_id",
            "match_id",
            "season_id",
            "venue_id",
            "inning",
            "is_super_over",
            "over",
            "ball",
            "phase",
            "batting_team_id",
            "bowling_team_id",
            "batter_id",
            "bowler_id",
            "non_striker_id",
            "batsman_runs",
            "extra_runs",
            "total_runs",
            "extras_type_clean",
            "is_legal_ball_batter",
            "is_legal_ball_bowler",
            "bowler_runs_conceded",
            "is_wicket",
            "player_dismissed_id",
            "dismissal_kind_clean",
            "is_batter_out",
            "is_bowler_wicket",
            "fielder_id",
            "is_dot_ball",
            "is_four",
            "is_six",
            "ball_quality_flag",
        ]
    ].rename(columns={"over": "over_num", "ball": "ball_num", "extras_type_clean": "extras_type", "dismissal_kind_clean": "dismissal_kind"})

    # --- 6. Build fact_player_batting_innings (normal innings only, inning <= 2) ---
    # Includes players who appeared solely as non-striker (e.g., run out without facing a ball)
    nd = fact_deliveries[fact_deliveries["is_super_over"] == 0].copy()

    striker_agg = (
        nd.groupby(["match_id", "inning", "batter_id"])
        .agg(
            season_id=("season_id", "first"),
            venue_id=("venue_id", "first"),
            batting_team_id=("batting_team_id", "first"),
            bowling_team_id=("bowling_team_id", "first"),
            runs_scored=("batsman_runs", "sum"),
            balls_faced=("is_legal_ball_batter", "sum"),
            fours=("is_four", "sum"),
            sixes=("is_six", "sum"),
            dots=("is_dot_ball", "sum"),
        )
        .reset_index()
        .rename(columns={"batter_id": "player_id"})
    )

    non_striker_keys = (
        nd[["match_id", "inning", "non_striker_id", "season_id", "venue_id", "batting_team_id", "bowling_team_id"]]
        .drop_duplicates()
        .rename(columns={"non_striker_id": "player_id"})
    )

    all_bat_keys = (
        pd.concat(
            [
                striker_agg[["match_id", "inning", "player_id", "season_id", "venue_id", "batting_team_id", "bowling_team_id"]],
                non_striker_keys,
            ],
            ignore_index=True,
        )
        .drop_duplicates(subset=["match_id", "inning", "player_id"])
    )

    bat_inn = all_bat_keys.merge(
        striker_agg[["match_id", "inning", "player_id", "runs_scored", "balls_faced", "fours", "sixes", "dots"]],
        on=["match_id", "inning", "player_id"],
        how="left",
    )
    for c in ["runs_scored", "balls_faced", "fours", "sixes", "dots"]:
        bat_inn[c] = bat_inn[c].fillna(0).astype(int)

    # Dismissals joined strictly on player_dismissed_id (catches non-striker run-outs accurately)
    dism_df = nd[nd["is_wicket"] == 1][
        ["match_id", "inning", "player_dismissed_id", "dismissal_kind", "is_batter_out", "bowler_id", "is_bowler_wicket"]
    ].rename(columns={"player_dismissed_id": "player_id"})
    dism_df["dismissed_by_bowler_id"] = np.where(dism_df["is_bowler_wicket"] == 1, dism_df["bowler_id"], pd.NA)
    # In rare cases a player could retire hurt and return? No, in IPL retired hurt doesn't return in same data or is 1 row;
    # still deduplicate defensively taking is_batter_out max.
    dism_df = (
        dism_df.sort_values("is_batter_out", ascending=False)
        .drop_duplicates(subset=["match_id", "inning", "player_id"])
    )

    bat_inn = bat_inn.merge(
        dism_df[["match_id", "inning", "player_id", "dismissal_kind", "is_batter_out", "dismissed_by_bowler_id"]],
        on=["match_id", "inning", "player_id"],
        how="left",
    )
    bat_inn["is_dismissed"] = bat_inn["is_batter_out"].fillna(0).astype(int)
    bat_inn["is_not_out"] = (1 - bat_inn["is_dismissed"]).astype(int)
    bat_inn["is_retired_hurt"] = (bat_inn["dismissal_kind"] == "retired hurt").astype(int)
    bat_inn["dismissal_kind"] = bat_inn["dismissal_kind"].fillna("not out")
    bat_inn["dismissed_by_bowler_id"] = bat_inn["dismissed_by_bowler_id"].astype("Int64")
    bat_inn["is_fifty"] = ((bat_inn["runs_scored"] >= 50) & (bat_inn["runs_scored"] < 100)).astype(int)
    bat_inn["is_hundred"] = (bat_inn["runs_scored"] >= 100).astype(int)
    bat_inn["is_duck"] = ((bat_inn["runs_scored"] == 0) & (bat_inn["is_dismissed"] == 1)).astype(int)
    bat_inn["strike_rate"] = np.where(
        bat_inn["balls_faced"] > 0,
        np.round(bat_inn["runs_scored"] * 100.0 / bat_inn["balls_faced"], 2),
        0.0,
    )
    bat_inn = bat_inn.sort_values(["season_id", "match_id", "inning", "player_id"]).reset_index(drop=True)
    bat_inn.insert(0, "batting_innings_id", range(1, len(bat_inn) + 1))

    fact_player_batting_innings = bat_inn[
        [
            "batting_innings_id",
            "match_id",
            "season_id",
            "venue_id",
            "inning",
            "batting_team_id",
            "bowling_team_id",
            "player_id",
            "runs_scored",
            "balls_faced",
            "fours",
            "sixes",
            "dots",
            "is_dismissed",
            "is_not_out",
            "is_retired_hurt",
            "dismissal_kind",
            "dismissed_by_bowler_id",
            "is_fifty",
            "is_hundred",
            "is_duck",
            "strike_rate",
        ]
    ]

    # --- 7. Build fact_player_bowling_innings (normal innings only, inning <= 2) ---
    # Compute maidens: overs in an innings where a bowler bowled >= 6 legal balls and conceded 0 bowler runs
    over_bowl = (
        nd.groupby(["match_id", "inning", "over_num", "bowler_id"])
        .agg(
            legal_balls=("is_legal_ball_bowler", "sum"),
            runs_conc=("bowler_runs_conceded", "sum"),
        )
        .reset_index()
    )
    over_bowl["is_maiden"] = ((over_bowl["legal_balls"] >= 6) & (over_bowl["runs_conc"] == 0)).astype(int)
    maiden_agg = (
        over_bowl.groupby(["match_id", "inning", "bowler_id"])["is_maiden"]
        .sum()
        .reset_index()
        .rename(columns={"bowler_id": "player_id", "is_maiden": "maidens"})
    )

    nd["is_wide_flag"] = (nd["extras_type"] == "wides").astype(int)
    nd["is_noball_flag"] = (nd["extras_type"] == "noballs").astype(int)

    bowl_inn = (
        nd.groupby(["match_id", "inning", "bowler_id"])
        .agg(
            season_id=("season_id", "first"),
            venue_id=("venue_id", "first"),
            bowling_team_id=("bowling_team_id", "first"),
            batting_team_id=("batting_team_id", "first"),
            legal_balls_bowled=("is_legal_ball_bowler", "sum"),
            runs_conceded=("bowler_runs_conceded", "sum"),
            wickets_taken=("is_bowler_wicket", "sum"),
            dots_bowled=("is_dot_ball", "sum"),
            wides_bowled=("is_wide_flag", "sum"),
            noballs_bowled=("is_noball_flag", "sum"),
            fours_conceded=("is_four", "sum"),
            sixes_conceded=("is_six", "sum"),
        )
        .reset_index()
        .rename(columns={"bowler_id": "player_id"})
    )
    bowl_inn = bowl_inn.merge(maiden_agg, on=["match_id", "inning", "player_id"], how="left")
    bowl_inn["maidens"] = bowl_inn["maidens"].fillna(0).astype(int)
    bowl_inn["overs_notation"] = (
        (bowl_inn["legal_balls_bowled"] // 6) + (bowl_inn["legal_balls_bowled"] % 6) / 10.0
    ).round(1)
    bowl_inn["economy_rate"] = np.where(
        bowl_inn["legal_balls_bowled"] > 0,
        np.round(bowl_inn["runs_conceded"] * 6.0 / bowl_inn["legal_balls_bowled"], 2),
        0.0,
    )
    bowl_inn["is_three_wkt_haul"] = (bowl_inn["wickets_taken"] >= 3).astype(int)
    bowl_inn["is_four_wkt_haul"] = (bowl_inn["wickets_taken"] >= 4).astype(int)
    bowl_inn["is_five_wkt_haul"] = (bowl_inn["wickets_taken"] >= 5).astype(int)
    bowl_inn = bowl_inn.sort_values(["season_id", "match_id", "inning", "player_id"]).reset_index(drop=True)
    bowl_inn.insert(0, "bowling_innings_id", range(1, len(bowl_inn) + 1))

    fact_player_bowling_innings = bowl_inn[
        [
            "bowling_innings_id",
            "match_id",
            "season_id",
            "venue_id",
            "inning",
            "bowling_team_id",
            "batting_team_id",
            "player_id",
            "legal_balls_bowled",
            "overs_notation",
            "runs_conceded",
            "wickets_taken",
            "dots_bowled",
            "wides_bowled",
            "noballs_bowled",
            "fours_conceded",
            "sixes_conceded",
            "maidens",
            "is_three_wkt_haul",
            "is_four_wkt_haul",
            "is_five_wkt_haul",
            "economy_rate",
        ]
    ]

    # --- 8. Export all Star Schema CSVs ---
    outputs = {
        "dim_season.csv": dim_season,
        "dim_team.csv": dim_team,
        "dim_venue.csv": dim_venue,
        "dim_player.csv": dim_player,
        "dim_match.csv": dim_match,
        "fact_deliveries.csv": fact_deliveries,
        "fact_player_batting_innings.csv": fact_player_batting_innings,
        "fact_player_bowling_innings.csv": fact_player_bowling_innings,
    }
    dq["cleaned_row_counts"] = {}
    for fname, df_out in outputs.items():
        df_out.to_csv(CLEAN_DIR / fname, index=False)
        dq["cleaned_row_counts"][fname] = int(len(df_out))

    with open(CLEAN_DIR / "dq_summary.json", "w", encoding="utf-8") as f:
        json.dump(dq, f, indent=2)

    print("ETL Complete. Output summary:")
    for k, v in dq["cleaned_row_counts"].items():
        print(f"  {k:34s} -> {v:,} rows")
    return dq


if __name__ == "__main__":
    run_pipeline()
