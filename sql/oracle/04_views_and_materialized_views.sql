-- ============================================================================
-- IPL Player Performance Dashboard - Oracle Views & Materialized Views
-- Target RDBMS: Oracle Database 19c / 21c / 23ai
-- Purpose: Expose clean, pre-aggregated BI layers for Power BI DirectQuery/Import
-- ============================================================================

-- 1. Career Batting View (with Rank, Dense Rank, Boundary %, Consistency)
CREATE OR REPLACE VIEW vw_player_career_batting AS
WITH agg AS (
    SELECT
        p.player_id,
        p.player_name,
        p.primary_role,
        COUNT(DISTINCT f.match_id)                                              AS matches_batted,
        COUNT(*)                                                                AS innings,
        SUM(f.is_not_out)                                                       AS not_outs,
        SUM(f.is_retired_hurt)                                                  AS retired_hurt,
        SUM(f.is_dismissed)                                                     AS dismissals,
        SUM(f.runs_scored)                                                      AS total_runs,
        SUM(f.balls_faced)                                                      AS total_balls,
        MAX(f.runs_scored)                                                      AS high_score,
        SUM(f.fours)                                                            AS fours,
        SUM(f.sixes)                                                            AS sixes,
        SUM(f.dots)                                                             AS dots_faced,
        SUM(f.is_fifty)                                                         AS fifties,
        SUM(f.is_hundred)                                                       AS hundreds,
        SUM(f.is_duck)                                                          AS ducks,
        ROUND(SUM(f.runs_scored) / NULLIF(SUM(f.is_dismissed), 0), 2)           AS batting_avg,
        ROUND(SUM(f.runs_scored) * 100.0 / NULLIF(SUM(f.balls_faced), 0), 2)    AS strike_rate,
        ROUND((SUM(f.fours) * 4 + SUM(f.sixes) * 6) * 100.0 / NULLIF(SUM(f.runs_scored), 0), 2) AS boundary_run_pct
    FROM fact_player_batting_innings f
    JOIN dim_player p ON p.player_id = f.player_id
    GROUP BY p.player_id, p.player_name, p.primary_role
)
SELECT
    agg.*,
    RANK() OVER (ORDER BY total_runs DESC)       AS all_time_runs_rank,
    DENSE_RANK() OVER (ORDER BY total_runs DESC) AS all_time_runs_dense_rank
FROM agg;

-- 2. Career Bowling View (with Rank, Dense Rank, Dot %, Economy, Strike Rate)
CREATE OR REPLACE VIEW vw_player_career_bowling AS
WITH agg AS (
    SELECT
        p.player_id,
        p.player_name,
        p.primary_role,
        COUNT(*)                                                                AS innings,
        SUM(f.legal_balls_bowled)                                               AS legal_balls_bowled,
        TRUNC(SUM(f.legal_balls_bowled) / 6)
            + MOD(SUM(f.legal_balls_bowled), 6) / 10.0                          AS overs_bowled,
        SUM(f.runs_conceded)                                                    AS runs_conceded,
        SUM(f.wickets_taken)                                                    AS total_wickets,
        SUM(f.maidens)                                                          AS maidens,
        SUM(f.dots_bowled)                                                      AS dots_bowled,
        SUM(f.wides_bowled)                                                     AS wides_bowled,
        SUM(f.noballs_bowled)                                                   AS noballs_bowled,
        SUM(f.is_three_wkt_haul)                                                AS three_wkt_hauls,
        SUM(f.is_four_wkt_haul)                                                 AS four_wkt_hauls,
        SUM(f.is_five_wkt_haul)                                                 AS five_wkt_hauls,
        ROUND(SUM(f.runs_conceded) * 6.0 / NULLIF(SUM(f.legal_balls_bowled), 0), 2) AS economy_rate,
        ROUND(SUM(f.runs_conceded) / NULLIF(SUM(f.wickets_taken), 0), 2)            AS bowling_avg,
        ROUND(SUM(f.legal_balls_bowled) / NULLIF(SUM(f.wickets_taken), 0), 2)       AS bowling_sr,
        ROUND(SUM(f.dots_bowled) * 100.0 / NULLIF(SUM(f.legal_balls_bowled), 0), 2) AS dot_ball_pct
    FROM fact_player_bowling_innings f
    JOIN dim_player p ON p.player_id = f.player_id
    GROUP BY p.player_id, p.player_name, p.primary_role
)
SELECT
    agg.*,
    RANK() OVER (ORDER BY total_wickets DESC)       AS all_time_wickets_rank,
    DENSE_RANK() OVER (ORDER BY total_wickets DESC) AS all_time_wickets_dense_rank
FROM agg;

-- 3. Season Top Batting Performers View (Orange Cap & Tie Tracking)
CREATE OR REPLACE VIEW vw_season_top_batting AS
SELECT
    f.season_id,
    s.season_label,
    s.era_label,
    p.player_id,
    p.player_name,
    COUNT(*)                                                                AS innings,
    SUM(f.is_not_out)                                                       AS not_outs,
    SUM(f.runs_scored)                                                      AS season_runs,
    SUM(f.balls_faced)                                                      AS balls_faced,
    MAX(f.runs_scored)                                                      AS high_score,
    SUM(f.fours)                                                            AS fours,
    SUM(f.sixes)                                                            AS sixes,
    SUM(f.is_fifty)                                                         AS fifties,
    SUM(f.is_hundred)                                                       AS hundreds,
    ROUND(SUM(f.runs_scored) / NULLIF(SUM(f.is_dismissed), 0), 2)           AS batting_avg,
    ROUND(SUM(f.runs_scored) * 100.0 / NULLIF(SUM(f.balls_faced), 0), 2)    AS strike_rate,
    RANK() OVER (PARTITION BY f.season_id ORDER BY SUM(f.runs_scored) DESC) AS season_runs_rank,
    DENSE_RANK() OVER (PARTITION BY f.season_id ORDER BY SUM(f.runs_scored) DESC) AS season_runs_dense_rank
FROM fact_player_batting_innings f
JOIN dim_season s ON s.season_id = f.season_id
JOIN dim_player p ON p.player_id = f.player_id
GROUP BY f.season_id, s.season_label, s.era_label, p.player_id, p.player_name;

-- 4. Season Top Bowling Performers View (Purple Cap & Tie Tracking)
CREATE OR REPLACE VIEW vw_season_top_bowling AS
SELECT
    f.season_id,
    s.season_label,
    s.era_label,
    p.player_id,
    p.player_name,
    COUNT(*)                                                                AS innings,
    SUM(f.legal_balls_bowled)                                               AS legal_balls_bowled,
    SUM(f.runs_conceded)                                                    AS runs_conceded,
    SUM(f.wickets_taken)                                                    AS season_wickets,
    SUM(f.maidens)                                                          AS maidens,
    ROUND(SUM(f.runs_conceded) * 6.0 / NULLIF(SUM(f.legal_balls_bowled), 0), 2) AS economy_rate,
    ROUND(SUM(f.runs_conceded) / NULLIF(SUM(f.wickets_taken), 0), 2)            AS bowling_avg,
    ROUND(SUM(f.legal_balls_bowled) / NULLIF(SUM(f.wickets_taken), 0), 2)       AS bowling_sr,
    RANK() OVER (PARTITION BY f.season_id ORDER BY SUM(f.wickets_taken) DESC)   AS season_wickets_rank,
    DENSE_RANK() OVER (PARTITION BY f.season_id ORDER BY SUM(f.wickets_taken) DESC) AS season_wickets_dense_rank
FROM fact_player_bowling_innings f
JOIN dim_season s ON s.season_id = f.season_id
JOIN dim_player p ON p.player_id = f.player_id
GROUP BY f.season_id, s.season_label, s.era_label, p.player_id, p.player_name;

-- 5. Player Phase Splits View (Powerplay / Middle / Death)
CREATE OR REPLACE VIEW vw_player_phase_splits AS
SELECT
    d.season_id,
    d.phase,
    p.player_id,
    p.player_name,
    SUM(d.batsman_runs)                                                     AS runs_scored,
    SUM(d.is_legal_ball_batter)                                             AS balls_faced,
    SUM(d.is_four)                                                          AS fours,
    SUM(d.is_six)                                                           AS sixes,
    SUM(d.is_dot_ball)                                                      AS dots_faced,
    ROUND(SUM(d.batsman_runs) * 100.0 / NULLIF(SUM(d.is_legal_ball_batter), 0), 2) AS strike_rate
FROM fact_deliveries d
JOIN dim_player p ON p.player_id = d.batter_id
WHERE d.is_super_over = 0
GROUP BY d.season_id, d.phase, p.player_id, p.player_name;

-- 6. Player Comparison Master View (Combines Batting + Bowling Career KPIs)
CREATE OR REPLACE VIEW vw_player_comparison_master AS
SELECT
    p.player_id,
    p.player_name,
    p.primary_role,
    p.first_season,
    p.last_season,
    p.teams_played,
    NVL(b.innings, 0)         AS bat_innings,
    NVL(b.not_outs, 0)        AS bat_not_outs,
    NVL(b.total_runs, 0)      AS bat_runs,
    b.batting_avg             AS bat_avg,
    b.strike_rate             AS bat_sr,
    NVL(b.high_score, 0)      AS bat_high_score,
    NVL(b.fifties, 0)         AS bat_50s,
    NVL(b.hundreds, 0)        AS bat_100s,
    NVL(b.fours, 0)           AS bat_4s,
    NVL(b.sixes, 0)           AS bat_6s,
    NVL(w.innings, 0)         AS bowl_innings,
    NVL(w.total_wickets, 0)   AS bowl_wickets,
    w.economy_rate            AS bowl_economy,
    w.bowling_avg             AS bowl_avg,
    w.bowling_sr              AS bowl_sr,
    NVL(w.maidens, 0)         AS bowl_maidens
FROM dim_player p
LEFT JOIN vw_player_career_batting b ON b.player_id = p.player_id
LEFT JOIN vw_player_career_bowling w ON w.player_id = p.player_id;

-- 7. Data Quality Audit View
CREATE OR REPLACE VIEW vw_data_quality_audit AS
SELECT
    ball_quality_flag                                       AS audit_category,
    COUNT(*)                                                AS record_count,
    COUNT(DISTINCT match_id)                                AS affected_matches
FROM fact_deliveries
GROUP BY ball_quality_flag;
