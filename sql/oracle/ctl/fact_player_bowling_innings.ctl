OPTIONS (SKIP=1)
LOAD DATA
INFILE 'data/cleaned/fact_player_bowling_innings.csv'
TRUNCATE INTO TABLE fact_player_bowling_innings
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
TRAILING NULLCOLS
(
    bowling_innings_id,
    match_id,
    season_id,
    venue_id,
    inning,
    bowling_team_id,
    batting_team_id,
    player_id,
    legal_balls_bowled,
    overs_notation,
    runs_conceded,
    wickets_taken,
    dots_bowled,
    wides_bowled,
    noballs_bowled,
    fours_conceded,
    sixes_conceded,
    maidens,
    is_three_wkt_haul,
    is_four_wkt_haul,
    is_five_wkt_haul,
    economy_rate
)
