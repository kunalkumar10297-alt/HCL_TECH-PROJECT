-- ============================================================================
-- IPL Player Performance Dashboard - Oracle SQL Star Schema DDL
-- Target RDBMS: Oracle Database 19c / 21c / 23ai
-- ============================================================================
-- Naming Convention:
--   Dimensions : dim_season, dim_team, dim_venue, dim_player, dim_match
--   Facts      : fact_deliveries, fact_player_batting_innings,
--                fact_player_bowling_innings
-- ============================================================================

-- Clean teardown for idempotent re-runs
BEGIN
    FOR t IN (
        SELECT table_name FROM user_tables
        WHERE table_name IN (
            'FACT_PLAYER_BOWLING_INNINGS',
            'FACT_PLAYER_BATTING_INNINGS',
            'FACT_DELIVERIES',
            'DIM_MATCH',
            'DIM_PLAYER',
            'DIM_VENUE',
            'DIM_TEAM',
            'DIM_SEASON'
        )
    ) LOOP
        EXECUTE IMMEDIATE 'DROP TABLE ' || t.table_name || ' CASCADE CONSTRAINTS PURGE';
    END LOOP;
END;
/

-- ----------------------------------------------------------------------------
-- 1. Dimension Tables
-- ----------------------------------------------------------------------------

CREATE TABLE dim_season (
    season_id         NUMBER(4)     NOT NULL,
    season_label      VARCHAR2(20)  NOT NULL,
    season_year       NUMBER(4)     NOT NULL,
    era_label         VARCHAR2(40)  NOT NULL,
    total_matches     NUMBER(4)     NOT NULL,
    first_match_date  DATE          NOT NULL,
    last_match_date   DATE          NOT NULL,
    CONSTRAINT pk_dim_season PRIMARY KEY (season_id)
);

CREATE TABLE dim_team (
    team_id           NUMBER(4)      NOT NULL,
    team_name         VARCHAR2(80)   NOT NULL,
    team_short_code   VARCHAR2(10)   NOT NULL,
    historical_names  VARCHAR2(250)  NOT NULL,
    is_active_2024    NUMBER(1)      NOT NULL,
    CONSTRAINT pk_dim_team PRIMARY KEY (team_id),
    CONSTRAINT uq_dim_team_name UNIQUE (team_name),
    CONSTRAINT chk_dim_team_active CHECK (is_active_2024 IN (0, 1))
);

CREATE TABLE dim_venue (
    venue_id            NUMBER(4)      NOT NULL,
    venue_name          VARCHAR2(150)  NOT NULL,
    city                VARCHAR2(60)   NOT NULL,
    country             VARCHAR2(40)   NOT NULL,
    raw_venue_variants  VARCHAR2(400)  NOT NULL,
    CONSTRAINT pk_dim_venue PRIMARY KEY (venue_id),
    CONSTRAINT uq_dim_venue_name UNIQUE (venue_name)
);

CREATE TABLE dim_player (
    player_id      NUMBER(6)      NOT NULL,
    player_name    VARCHAR2(100)  NOT NULL,
    primary_role   VARCHAR2(30)   NOT NULL,
    first_season   NUMBER(4),
    last_season    NUMBER(4),
    teams_played   VARCHAR2(400),
    CONSTRAINT pk_dim_player PRIMARY KEY (player_id),
    CONSTRAINT uq_dim_player_name UNIQUE (player_name),
    CONSTRAINT chk_dim_player_role CHECK (primary_role IN ('Batter', 'Bowler', 'All-Rounder', 'Fielder/Sub'))
);

CREATE TABLE dim_match (
    match_id             NUMBER(10)    NOT NULL,
    season_id            NUMBER(4)     NOT NULL,
    match_date           DATE          NOT NULL,
    city                 VARCHAR2(60)  NOT NULL,
    venue_id             NUMBER(4)     NOT NULL,
    match_type           VARCHAR2(40)  NOT NULL,
    team1_id             NUMBER(4)     NOT NULL,
    team2_id             NUMBER(4)     NOT NULL,
    toss_winner_id       NUMBER(4)     NOT NULL,
    toss_decision        VARCHAR2(10)  NOT NULL,
    winner_id            NUMBER(4),
    result               VARCHAR2(20)  NOT NULL,
    result_margin        NUMBER(5),
    target_runs          NUMBER(5),
    target_overs         NUMBER(5,1),
    is_super_over_match  NUMBER(1)     NOT NULL,
    method               VARCHAR2(20)  NOT NULL,
    player_of_match_id   NUMBER(6),
    umpire1              VARCHAR2(80),
    umpire2              VARCHAR2(80),
    CONSTRAINT pk_dim_match PRIMARY KEY (match_id),
    CONSTRAINT fk_match_season FOREIGN KEY (season_id) REFERENCES dim_season(season_id),
    CONSTRAINT fk_match_venue FOREIGN KEY (venue_id) REFERENCES dim_venue(venue_id),
    CONSTRAINT fk_match_team1 FOREIGN KEY (team1_id) REFERENCES dim_team(team_id),
    CONSTRAINT fk_match_team2 FOREIGN KEY (team2_id) REFERENCES dim_team(team_id),
    CONSTRAINT fk_match_toss FOREIGN KEY (toss_winner_id) REFERENCES dim_team(team_id),
    CONSTRAINT fk_match_winner FOREIGN KEY (winner_id) REFERENCES dim_team(team_id),
    CONSTRAINT fk_match_pom FOREIGN KEY (player_of_match_id) REFERENCES dim_player(player_id),
    CONSTRAINT chk_match_so CHECK (is_super_over_match IN (0, 1))
);

-- ----------------------------------------------------------------------------
-- 2. Fact Tables
-- ----------------------------------------------------------------------------

CREATE TABLE fact_deliveries (
    delivery_id           NUMBER(10)    NOT NULL,
    match_id              NUMBER(10)    NOT NULL,
    season_id             NUMBER(4)     NOT NULL,
    venue_id              NUMBER(4)     NOT NULL,
    inning                NUMBER(2)     NOT NULL,
    is_super_over         NUMBER(1)     NOT NULL,
    over_num              NUMBER(2)     NOT NULL,
    ball_num              NUMBER(2)     NOT NULL,
    phase                 VARCHAR2(25)  NOT NULL,
    batting_team_id       NUMBER(4)     NOT NULL,
    bowling_team_id       NUMBER(4)     NOT NULL,
    batter_id             NUMBER(6)     NOT NULL,
    bowler_id             NUMBER(6)     NOT NULL,
    non_striker_id        NUMBER(6)     NOT NULL,
    batsman_runs          NUMBER(2)     NOT NULL,
    extra_runs            NUMBER(2)     NOT NULL,
    total_runs            NUMBER(2)     NOT NULL,
    extras_type           VARCHAR2(20)  NOT NULL,
    is_legal_ball_batter  NUMBER(1)     NOT NULL,
    is_legal_ball_bowler  NUMBER(1)     NOT NULL,
    bowler_runs_conceded  NUMBER(2)     NOT NULL,
    is_wicket             NUMBER(1)     NOT NULL,
    player_dismissed_id   NUMBER(6),
    dismissal_kind        VARCHAR2(30)  NOT NULL,
    is_batter_out         NUMBER(1)     NOT NULL,
    is_bowler_wicket      NUMBER(1)     NOT NULL,
    fielder_id            NUMBER(6),
    is_dot_ball           NUMBER(1)     NOT NULL,
    is_four               NUMBER(1)     NOT NULL,
    is_six                NUMBER(1)     NOT NULL,
    ball_quality_flag     VARCHAR2(25)  NOT NULL,
    CONSTRAINT pk_fact_deliveries PRIMARY KEY (delivery_id),
    CONSTRAINT fk_deliv_match FOREIGN KEY (match_id) REFERENCES dim_match(match_id),
    CONSTRAINT fk_deliv_season FOREIGN KEY (season_id) REFERENCES dim_season(season_id),
    CONSTRAINT fk_deliv_venue FOREIGN KEY (venue_id) REFERENCES dim_venue(venue_id),
    CONSTRAINT fk_deliv_bat_team FOREIGN KEY (batting_team_id) REFERENCES dim_team(team_id),
    CONSTRAINT fk_deliv_bowl_team FOREIGN KEY (bowling_team_id) REFERENCES dim_team(team_id),
    CONSTRAINT fk_deliv_batter FOREIGN KEY (batter_id) REFERENCES dim_player(player_id),
    CONSTRAINT fk_deliv_bowler FOREIGN KEY (bowler_id) REFERENCES dim_player(player_id),
    CONSTRAINT fk_deliv_non_striker FOREIGN KEY (non_striker_id) REFERENCES dim_player(player_id),
    CONSTRAINT fk_deliv_dismissed FOREIGN KEY (player_dismissed_id) REFERENCES dim_player(player_id),
    CONSTRAINT fk_deliv_fielder FOREIGN KEY (fielder_id) REFERENCES dim_player(player_id),
    CONSTRAINT chk_deliv_flags CHECK (
        is_super_over IN (0, 1)
        AND is_legal_ball_batter IN (0, 1)
        AND is_legal_ball_bowler IN (0, 1)
        AND is_wicket IN (0, 1)
        AND is_batter_out IN (0, 1)
        AND is_bowler_wicket IN (0, 1)
    )
);

CREATE TABLE fact_player_batting_innings (
    batting_innings_id      NUMBER(10)    NOT NULL,
    match_id                NUMBER(10)    NOT NULL,
    season_id               NUMBER(4)     NOT NULL,
    venue_id                NUMBER(4)     NOT NULL,
    inning                  NUMBER(2)     NOT NULL,
    batting_team_id         NUMBER(4)     NOT NULL,
    bowling_team_id         NUMBER(4)     NOT NULL,
    player_id               NUMBER(6)     NOT NULL,
    runs_scored             NUMBER(4)     NOT NULL,
    balls_faced             NUMBER(4)     NOT NULL,
    fours                   NUMBER(3)     NOT NULL,
    sixes                   NUMBER(3)     NOT NULL,
    dots                    NUMBER(3)     NOT NULL,
    is_dismissed            NUMBER(1)     NOT NULL,
    is_not_out              NUMBER(1)     NOT NULL,
    is_retired_hurt         NUMBER(1)     NOT NULL,
    dismissal_kind          VARCHAR2(30)  NOT NULL,
    dismissed_by_bowler_id  NUMBER(6),
    is_fifty                NUMBER(1)     NOT NULL,
    is_hundred              NUMBER(1)     NOT NULL,
    is_duck                 NUMBER(1)     NOT NULL,
    strike_rate             NUMBER(7,2)   NOT NULL,
    CONSTRAINT pk_fact_bat_inn PRIMARY KEY (batting_innings_id),
    CONSTRAINT uq_fact_bat_inn_grain UNIQUE (match_id, inning, player_id),
    CONSTRAINT fk_bat_match FOREIGN KEY (match_id) REFERENCES dim_match(match_id),
    CONSTRAINT fk_bat_season FOREIGN KEY (season_id) REFERENCES dim_season(season_id),
    CONSTRAINT fk_bat_venue FOREIGN KEY (venue_id) REFERENCES dim_venue(venue_id),
    CONSTRAINT fk_bat_team FOREIGN KEY (batting_team_id) REFERENCES dim_team(team_id),
    CONSTRAINT fk_bat_opp_team FOREIGN KEY (bowling_team_id) REFERENCES dim_team(team_id),
    CONSTRAINT fk_bat_player FOREIGN KEY (player_id) REFERENCES dim_player(player_id),
    CONSTRAINT fk_bat_bowler FOREIGN KEY (dismissed_by_bowler_id) REFERENCES dim_player(player_id)
);

CREATE TABLE fact_player_bowling_innings (
    bowling_innings_id  NUMBER(10)    NOT NULL,
    match_id            NUMBER(10)    NOT NULL,
    season_id           NUMBER(4)     NOT NULL,
    venue_id            NUMBER(4)     NOT NULL,
    inning              NUMBER(2)     NOT NULL,
    bowling_team_id     NUMBER(4)     NOT NULL,
    batting_team_id     NUMBER(4)     NOT NULL,
    player_id           NUMBER(6)     NOT NULL,
    legal_balls_bowled  NUMBER(3)     NOT NULL,
    overs_notation      NUMBER(4,1)   NOT NULL,
    runs_conceded       NUMBER(4)     NOT NULL,
    wickets_taken       NUMBER(2)     NOT NULL,
    dots_bowled         NUMBER(3)     NOT NULL,
    wides_bowled        NUMBER(2)     NOT NULL,
    noballs_bowled      NUMBER(2)     NOT NULL,
    fours_conceded      NUMBER(3)     NOT NULL,
    sixes_conceded      NUMBER(3)     NOT NULL,
    maidens             NUMBER(2)     NOT NULL,
    is_three_wkt_haul   NUMBER(1)     NOT NULL,
    is_four_wkt_haul    NUMBER(1)     NOT NULL,
    is_five_wkt_haul    NUMBER(1)     NOT NULL,
    economy_rate        NUMBER(6,2)   NOT NULL,
    CONSTRAINT pk_fact_bowl_inn PRIMARY KEY (bowling_innings_id),
    CONSTRAINT uq_fact_bowl_inn_grain UNIQUE (match_id, inning, player_id),
    CONSTRAINT fk_bowl_match FOREIGN KEY (match_id) REFERENCES dim_match(match_id),
    CONSTRAINT fk_bowl_season FOREIGN KEY (season_id) REFERENCES dim_season(season_id),
    CONSTRAINT fk_bowl_venue FOREIGN KEY (venue_id) REFERENCES dim_venue(venue_id),
    CONSTRAINT fk_bowl_team FOREIGN KEY (bowling_team_id) REFERENCES dim_team(team_id),
    CONSTRAINT fk_bowl_opp_team FOREIGN KEY (batting_team_id) REFERENCES dim_team(team_id),
    CONSTRAINT fk_bowl_player FOREIGN KEY (player_id) REFERENCES dim_player(player_id)
);

-- ----------------------------------------------------------------------------
-- 3. Analytical & Foreign-Key Indexes
-- ----------------------------------------------------------------------------
CREATE INDEX idx_deliv_match_so ON fact_deliveries (match_id, is_super_over);
CREATE INDEX idx_deliv_batter_season ON fact_deliveries (batter_id, season_id, is_super_over);
CREATE INDEX idx_deliv_bowler_season ON fact_deliveries (bowler_id, season_id, is_super_over);
CREATE INDEX idx_deliv_phase ON fact_deliveries (phase, season_id);

CREATE INDEX idx_bat_inn_player_season ON fact_player_batting_innings (player_id, season_id);
CREATE INDEX idx_bat_inn_season_runs ON fact_player_batting_innings (season_id, runs_scored DESC);

CREATE INDEX idx_bowl_inn_player_season ON fact_player_bowling_innings (player_id, season_id);
CREATE INDEX idx_bowl_inn_season_wkts ON fact_player_bowling_innings (season_id, wickets_taken DESC);
