OPTIONS (SKIP=1)
LOAD DATA
INFILE 'data/cleaned/fact_deliveries.csv'
TRUNCATE INTO TABLE fact_deliveries
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
TRAILING NULLCOLS
(
    delivery_id,
    match_id,
    season_id,
    venue_id,
    inning,
    is_super_over,
    over_num,
    ball_num,
    phase,
    batting_team_id,
    bowling_team_id,
    batter_id,
    bowler_id,
    non_striker_id,
    batsman_runs,
    extra_runs,
    total_runs,
    extras_type,
    is_legal_ball_batter,
    is_legal_ball_bowler,
    bowler_runs_conceded,
    is_wicket,
    player_dismissed_id,
    dismissal_kind,
    is_batter_out,
    is_bowler_wicket,
    fielder_id,
    is_dot_ball,
    is_four,
    is_six,
    ball_quality_flag
)
