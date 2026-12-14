# 2. Star Schema & Entity-Relationship Architecture

## 2.1 Visual Star Schema Diagram

![Star Schema Diagram](file:///C:/Users/91766/.gemini/antigravity/scratch/ipl-player-performance-dashboard/docs/assets/star_schema_diagram.png)

---

## 2.2 Mermaid ER Diagram

```mermaid
erDiagram
    DIM_SEASON ||--o{ DIM_MATCH : "has matches"
    DIM_VENUE ||--o{ DIM_MATCH : "hosts"
    DIM_TEAM ||--o{ DIM_MATCH : "plays in"
    DIM_PLAYER ||--o{ DIM_MATCH : "player of match"

    DIM_SEASON ||--o{ FACT_DELIVERIES : "slices"
    DIM_VENUE ||--o{ FACT_DELIVERIES : "slices"
    DIM_MATCH ||--o{ FACT_DELIVERIES : "contains"
    DIM_TEAM ||--o{ FACT_DELIVERIES : "bats/bowls"
    DIM_PLAYER ||--o{ FACT_DELIVERIES : "batter/bowler/non_striker"

    DIM_SEASON ||--o{ FACT_PLAYER_BATTING_INNINGS : "slices"
    DIM_VENUE ||--o{ FACT_PLAYER_BATTING_INNINGS : "slices"
    DIM_MATCH ||--o{ FACT_PLAYER_BATTING_INNINGS : "contains"
    DIM_TEAM ||--o{ FACT_PLAYER_BATTING_INNINGS : "represents"
    DIM_PLAYER ||--o{ FACT_PLAYER_BATTING_INNINGS : "batted"

    DIM_SEASON ||--o{ FACT_PLAYER_BOWLING_INNINGS : "slices"
    DIM_VENUE ||--o{ FACT_PLAYER_BOWLING_INNINGS : "slices"
    DIM_MATCH ||--o{ FACT_PLAYER_BOWLING_INNINGS : "contains"
    DIM_TEAM ||--o{ FACT_PLAYER_BOWLING_INNINGS : "represents"
    DIM_PLAYER ||--o{ FACT_PLAYER_BOWLING_INNINGS : "bowled"

    DIM_SEASON {
        NUMBER season_id PK
        VARCHAR2 season_label
        NUMBER season_year
        VARCHAR2 era_label
        NUMBER total_matches
    }

    DIM_TEAM {
        NUMBER team_id PK
        VARCHAR2 team_name
        VARCHAR2 team_short_code
        VARCHAR2 historical_names
        NUMBER is_active_2024
    }

    DIM_VENUE {
        NUMBER venue_id PK
        VARCHAR2 venue_name
        VARCHAR2 city
        VARCHAR2 country
        VARCHAR2 raw_venue_variants
    }

    DIM_PLAYER {
        NUMBER player_id PK
        VARCHAR2 player_name
        VARCHAR2 primary_role
        NUMBER first_season
        NUMBER last_season
        VARCHAR2 teams_played
    }

    DIM_MATCH {
        NUMBER match_id PK
        NUMBER season_id FK
        DATE match_date
        VARCHAR2 city
        NUMBER venue_id FK
        VARCHAR2 result
        NUMBER is_super_over_match
    }

    FACT_DELIVERIES {
        NUMBER delivery_id PK
        NUMBER match_id FK
        NUMBER season_id FK
        NUMBER venue_id FK
        NUMBER batter_id FK
        NUMBER bowler_id FK
        NUMBER inning
        NUMBER is_super_over
        VARCHAR2 phase
        NUMBER batsman_runs
        NUMBER is_legal_ball_batter
        NUMBER is_legal_ball_bowler
        NUMBER is_batter_out
        NUMBER is_bowler_wicket
        VARCHAR2 ball_quality_flag
    }

    FACT_PLAYER_BATTING_INNINGS {
        NUMBER batting_innings_id PK
        NUMBER match_id FK
        NUMBER season_id FK
        NUMBER venue_id FK
        NUMBER player_id FK
        NUMBER runs_scored
        NUMBER balls_faced
        NUMBER is_dismissed
        NUMBER is_not_out
        NUMBER is_retired_hurt
        NUMBER strike_rate
    }

    FACT_PLAYER_BOWLING_INNINGS {
        NUMBER bowling_innings_id PK
        NUMBER match_id FK
        NUMBER season_id FK
        NUMBER venue_id FK
        NUMBER player_id FK
        NUMBER legal_balls_bowled
        NUMBER runs_conceded
        NUMBER wickets_taken
        NUMBER maidens
        NUMBER economy_rate
    }
```

---

## 2.3 Multi-Grain Design Rationale

| Table | Grain | Row Count | Why Included |
| :--- | :--- | :---: | :--- |
| `dim_season` | 1 row per IPL season (2008–2024) | 17 | Standardizes `2007/08` → `2008`, adds analytical `era_label` |
| `dim_team` | 1 row per canonical IPL franchise | 15 | Consolidates 19 historical names (e.g., DD → DC, KXIP → PBKS, RCB rename) |
| `dim_venue` | 1 row per canonical stadium | 36 | Consolidates 58 raw venue variants & imputes 51 missing UAE cities |
| `dim_player` | 1 row per unique cricketer | 741 | Unifies batters, bowlers, non-strikers, fielders, and POTM recipients |
| `dim_match` | 1 row per IPL match | 1,095 | Match metadata, toss, winner, D/L method, and super-over flag |
| `fact_deliveries` | 1 row per ball bowled (incl. Super Overs) | 260,920 | Enables Phase (Powerplay/Middle/Death), Over-by-Over, Matchup & DQ audits |
| `fact_player_batting_innings` | 1 row per `(match_id, inning, player_id)` (Normal innings) | 16,842 | Guarantees exact `Innings`, `Not Outs`, `50s`, `100s`, `High Score`, and non-striker run-out attribution |
| `fact_player_bowling_innings` | 1 row per `(match_id, inning, player_id)` (Normal innings) | 12,978 | Pre-computes overs notation, maidens, 4W/5W hauls, and bowler economy |
