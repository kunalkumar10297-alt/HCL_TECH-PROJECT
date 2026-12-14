OPTIONS (SKIP=1)
LOAD DATA
INFILE 'data/cleaned/dim_match.csv'
TRUNCATE INTO TABLE dim_match
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
TRAILING NULLCOLS
(
    match_id,
    season_id,
    match_date DATE "YYYY-MM-DD",
    city,
    venue_id,
    match_type,
    team1_id,
    team2_id,
    toss_winner_id,
    toss_decision,
    winner_id,
    result,
    result_margin,
    target_runs,
    target_overs,
    is_super_over_match,
    method,
    player_of_match_id,
    umpire1,
    umpire2
)
