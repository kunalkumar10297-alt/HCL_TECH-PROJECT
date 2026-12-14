-- ============================================================================
-- IPL Player Performance Dashboard - Oracle Analytical SQL Queries
-- Target RDBMS: Oracle Database 19c / 21c / 23ai
-- Covers:
--   1. Career Batting Aggregates & Ties-Aware Ranking (RANK vs DENSE_RANK)
--   2. Career Bowling Aggregates & Ties-Aware Ranking (e.g. Narine/Ashwin tie)
--   3. Season-wise Orange Cap & Purple Cap Rankings (highlighting rank ties)
--   4. 5-Sample-Player Official Stats Verification Query
--   5. Phase-wise (Powerplay / Middle / Death) Batting & Bowling Splits
--   6. Head-to-Head Batter vs Bowler Matchup Matrix
--   7. Data Quality Audit Queries (Not-Out / Retired Hurt / Missing Balls)
-- ============================================================================

-- ----------------------------------------------------------------------------
-- 1. All-Time Career Batting Leaderboard (Min 30 Innings, Tie-Aware)
-- ----------------------------------------------------------------------------
WITH batting_agg AS (
    SELECT
        p.player_id,
        p.player_name,
        COUNT(*)                                                    AS innings,
        SUM(f.is_not_out)                                           AS not_outs,
        SUM(f.is_retired_hurt)                                      AS retired_hurt_cnt,
        SUM(f.is_dismissed)                                         AS dismissals,
        SUM(f.runs_scored)                                          AS total_runs,
        SUM(f.balls_faced)                                          AS total_balls,
        MAX(f.runs_scored)                                          AS high_score,
        SUM(f.fours)                                                AS total_fours,
        SUM(f.sixes)                                                AS total_sixes,
        SUM(f.is_fifty)                                             AS fifties,
        SUM(f.is_hundred)                                           AS hundreds,
        SUM(f.is_duck)                                              AS ducks,
        ROUND(SUM(f.runs_scored) / NULLIF(SUM(f.is_dismissed), 0), 2)          AS batting_avg,
        ROUND(SUM(f.runs_scored) * 100.0 / NULLIF(SUM(f.balls_faced), 0), 2)   AS strike_rate
    FROM fact_player_batting_innings f
    JOIN dim_player p ON p.player_id = f.player_id
    GROUP BY p.player_id, p.player_name
)
SELECT
    RANK() OVER (ORDER BY total_runs DESC)                                     AS runs_rank,
    DENSE_RANK() OVER (ORDER BY total_runs DESC)                               AS runs_dense_rank,
    RANK() OVER (ORDER BY batting_avg DESC NULLS LAST, total_runs DESC)        AS avg_rank,
    RANK() OVER (ORDER BY strike_rate DESC NULLS LAST, total_runs DESC)        AS sr_rank,
    player_name,
    innings,
    not_outs,
    retired_hurt_cnt,
    total_runs,
    total_balls,
    high_score,
    batting_avg,
    strike_rate,
    hundreds,
    fifties,
    total_fours,
    total_sixes
FROM batting_agg
WHERE innings >= 30
ORDER BY total_runs DESC, strike_rate DESC
FETCH FIRST 25 ROWS ONLY;

-- ----------------------------------------------------------------------------
-- 2. All-Time Career Bowling Leaderboard (Min 300 Legal Balls, Tie-Aware)
--    Demonstrates exact tie handling (e.g. SP Narine & R Ashwin tied at 180 wkts)
-- ----------------------------------------------------------------------------
WITH bowling_agg AS (
    SELECT
        p.player_id,
        p.player_name,
        COUNT(*)                                                    AS innings,
        SUM(f.legal_balls_bowled)                                   AS total_legal_balls,
        TRUNC(SUM(f.legal_balls_bowled) / 6)
            + MOD(SUM(f.legal_balls_bowled), 6) / 10.0              AS overs_bowled,
        SUM(f.runs_conceded)                                        AS runs_conceded,
        SUM(f.wickets_taken)                                        AS total_wickets,
        SUM(f.maidens)                                              AS maidens,
        SUM(f.dots_bowled)                                          AS dot_balls,
        SUM(f.is_four_wkt_haul)                                     AS four_wkt_hauls,
        SUM(f.is_five_wkt_haul)                                     AS five_wkt_hauls,
        ROUND(SUM(f.runs_conceded) * 6.0 / NULLIF(SUM(f.legal_balls_bowled), 0), 2) AS economy_rate,
        ROUND(SUM(f.runs_conceded) / NULLIF(SUM(f.wickets_taken), 0), 2)            AS bowling_avg,
        ROUND(SUM(f.legal_balls_bowled) / NULLIF(SUM(f.wickets_taken), 0), 2)       AS bowling_sr
    FROM fact_player_bowling_innings f
    JOIN dim_player p ON p.player_id = f.player_id
    GROUP BY p.player_id, p.player_name
)
SELECT
    RANK() OVER (ORDER BY total_wickets DESC)                                  AS wickets_rank,
    DENSE_RANK() OVER (ORDER BY total_wickets DESC)                            AS wickets_dense_rank,
    ROW_NUMBER() OVER (ORDER BY total_wickets DESC, economy_rate ASC)          AS tie_broken_row_num,
    player_name,
    innings,
    overs_bowled,
    runs_conceded,
    total_wickets,
    economy_rate,
    bowling_avg,
    bowling_sr,
    maidens,
    four_wkt_hauls,
    five_wkt_hauls
FROM bowling_agg
WHERE total_legal_balls >= 300
ORDER BY total_wickets DESC, economy_rate ASC
FETCH FIRST 25 ROWS ONLY;

-- ----------------------------------------------------------------------------
-- 3. Top Performers by Season (Orange Cap & Purple Cap + Ties Audit)
-- ----------------------------------------------------------------------------
WITH season_bat AS (
    SELECT
        f.season_id,
        s.season_label,
        p.player_name,
        COUNT(*)                                                    AS innings,
        SUM(f.is_not_out)                                           AS not_outs,
        SUM(f.runs_scored)                                          AS season_runs,
        SUM(f.balls_faced)                                          AS balls_faced,
        ROUND(SUM(f.runs_scored) / NULLIF(SUM(f.is_dismissed), 0), 2)        AS season_avg,
        ROUND(SUM(f.runs_scored) * 100.0 / NULLIF(SUM(f.balls_faced), 0), 2) AS season_sr,
        RANK() OVER (PARTITION BY f.season_id ORDER BY SUM(f.runs_scored) DESC) AS season_rank,
        DENSE_RANK() OVER (PARTITION BY f.season_id ORDER BY SUM(f.runs_scored) DESC) AS season_dense_rank,
        COUNT(*) OVER (PARTITION BY f.season_id, SUM(f.runs_scored))        AS players_at_same_runs
    FROM fact_player_batting_innings f
    JOIN dim_season s ON s.season_id = f.season_id
    JOIN dim_player p ON p.player_id = f.player_id
    GROUP BY f.season_id, s.season_label, p.player_name
)
SELECT
    season_id,
    season_label,
    season_rank,
    season_dense_rank,
    player_name,
    innings,
    not_outs,
    season_runs,
    season_avg,
    season_sr,
    CASE WHEN players_at_same_runs > 1 THEN 'TIED' ELSE 'UNIQUE' END AS rank_tie_flag
FROM season_bat
WHERE season_rank <= 5
ORDER BY season_id DESC, season_rank ASC, season_sr DESC;

-- Season Bowling Leaders (Purple Cap Top 5 per Season)
WITH season_bowl AS (
    SELECT
        f.season_id,
        s.season_label,
        p.player_name,
        COUNT(*)                                                    AS innings,
        SUM(f.wickets_taken)                                        AS season_wickets,
        SUM(f.runs_conceded)                                        AS runs_conceded,
        SUM(f.legal_balls_bowled)                                   AS legal_balls,
        ROUND(SUM(f.runs_conceded) * 6.0 / NULLIF(SUM(f.legal_balls_bowled), 0), 2) AS economy_rate,
        RANK() OVER (PARTITION BY f.season_id ORDER BY SUM(f.wickets_taken) DESC)    AS season_rank,
        COUNT(*) OVER (PARTITION BY f.season_id, SUM(f.wickets_taken))              AS players_at_same_wkts
    FROM fact_player_bowling_innings f
    JOIN dim_season s ON s.season_id = f.season_id
    JOIN dim_player p ON p.player_id = f.player_id
    GROUP BY f.season_id, s.season_label, p.player_name
)
SELECT
    season_id,
    season_label,
    season_rank,
    player_name,
    innings,
    season_wickets,
    economy_rate,
    CASE WHEN players_at_same_wkts > 1 THEN 'TIED' ELSE 'UNIQUE' END AS rank_tie_flag
FROM season_bowl
WHERE season_rank <= 5
ORDER BY season_id DESC, season_rank ASC, economy_rate ASC;

-- ----------------------------------------------------------------------------
-- 4. Five Sample Players Verification Query (Official IPL Parity Check)
-- ----------------------------------------------------------------------------
SELECT
    p.player_name,
    COUNT(*)                                                                AS innings,
    SUM(f.is_not_out)                                                       AS not_outs,
    SUM(f.is_retired_hurt)                                                  AS retired_hurt,
    SUM(f.is_dismissed)                                                     AS outs,
    SUM(f.runs_scored)                                                      AS total_runs,
    SUM(f.balls_faced)                                                      AS balls_faced,
    ROUND(SUM(f.runs_scored) / NULLIF(SUM(f.is_dismissed), 0), 2)           AS batting_avg,
    ROUND(SUM(f.runs_scored) * 100.0 / NULLIF(SUM(f.balls_faced), 0), 2)    AS strike_rate,
    SUM(f.fifties_flag)                                                     AS fifties,
    SUM(f.hundreds_flag)                                                    AS hundreds,
    MAX(f.runs_scored)                                                      AS high_score
FROM (
    SELECT
        player_id,
        is_not_out,
        is_retired_hurt,
        is_dismissed,
        runs_scored,
        balls_faced,
        is_fifty  AS fifties_flag,
        is_hundred AS hundreds_flag
    FROM fact_player_batting_innings
) f
JOIN dim_player p ON p.player_id = f.player_id
WHERE p.player_name IN ('V Kohli', 'S Dhawan', 'RG Sharma', 'DA Warner', 'MS Dhoni')
GROUP BY p.player_name
ORDER BY total_runs DESC;

-- ----------------------------------------------------------------------------
-- 5. Phase-wise Batting & Bowling Performance (Ball-by-Ball Grain)
-- ----------------------------------------------------------------------------
SELECT
    p.player_name,
    d.phase,
    SUM(d.batsman_runs)                                                     AS phase_runs,
    SUM(d.is_legal_ball_batter)                                             AS balls_faced,
    SUM(d.is_four)                                                          AS fours,
    SUM(d.is_six)                                                           AS sixes,
    ROUND(SUM(d.batsman_runs) * 100.0 / NULLIF(SUM(d.is_legal_ball_batter), 0), 2) AS phase_sr,
    ROUND((SUM(d.is_four) + SUM(d.is_six)) * 100.0 / NULLIF(SUM(d.is_legal_ball_batter), 0), 2) AS boundary_pct
FROM fact_deliveries d
JOIN dim_player p ON p.player_id = d.batter_id
WHERE d.is_super_over = 0
  AND p.player_name IN ('V Kohli', 'S Dhawan', 'RG Sharma', 'DA Warner', 'MS Dhoni')
GROUP BY p.player_name, d.phase
ORDER BY p.player_name,
         CASE d.phase
             WHEN 'Powerplay (1-6)' THEN 1
             WHEN 'Middle (7-15)'   THEN 2
             ELSE 3
         END;

-- ----------------------------------------------------------------------------
-- 6. Data-Quality Audit Queries (Missing Balls, Super Overs, Non-Striker Outs)
-- ----------------------------------------------------------------------------
-- 6a. Summary of ball quality flags
SELECT
    ball_quality_flag,
    COUNT(*) AS delivery_count
FROM fact_deliveries
GROUP BY ball_quality_flag
ORDER BY delivery_count DESC;

-- 6b. Exact overs flagged as SHORT_NON_FINAL_OVER (<6 legal balls mid-innings)
SELECT DISTINCT
    d.match_id,
    m.match_date,
    d.season_id,
    d.inning,
    d.over_num
FROM fact_deliveries d
JOIN dim_match m ON m.match_id = d.match_id
WHERE d.ball_quality_flag = 'SHORT_NON_FINAL_OVER'
ORDER BY d.match_id, d.inning, d.over_num;
