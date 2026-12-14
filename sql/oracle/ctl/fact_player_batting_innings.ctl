OPTIONS (SKIP=1)
LOAD DATA
INFILE 'data/cleaned/fact_player_batting_innings.csv'
TRUNCATE INTO TABLE fact_player_batting_innings
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
TRAILING NULLCOLS
(
    batting_innings_id,
    match_id,
    season_id,
    venue_id,
    inning,
    batting_team_id,
    bowling_team_id,
    player_id,
    runs_scored,
    balls_faced,
    fours,
    sixes,
    dots,
    is_dismissed,
    is_not_out,
    is_retired_hurt,
    dismissal_kind,
    dismissed_by_bowler_id,
    is_fifty,
    is_hundred,
    is_duck,
    strike_rate
)
