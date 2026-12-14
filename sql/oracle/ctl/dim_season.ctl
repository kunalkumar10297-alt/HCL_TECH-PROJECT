OPTIONS (SKIP=1)
LOAD DATA
INFILE 'data/cleaned/dim_season.csv'
TRUNCATE INTO TABLE dim_season
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
TRAILING NULLCOLS
(
    season_id,
    season_label,
    season_year,
    era_label,
    total_matches,
    first_match_date DATE "YYYY-MM-DD",
    last_match_date DATE "YYYY-MM-DD"
)
