-- ============================================================================
-- IPL Player Performance Dashboard - Oracle Data Load Script
-- ============================================================================
-- Supports TWO standard Oracle loading workflows:
--   Option A: Oracle SQLcl (recommended for interactive / CI runs)
--   Option B: Oracle SQL*Loader (sqlldr) using control files in sql/oracle/ctl/
--
-- Prerequisite: Run python src/clean_ipl_data.py first so data/cleaned/*.csv exist.
-- Load order respects Foreign Key parent -> child hierarchy:
--   1. dim_season, dim_team, dim_venue, dim_player
--   2. dim_match
--   3. fact_deliveries, fact_player_batting_innings, fact_player_bowling_innings
-- ============================================================================

-- ----------------------------------------------------------------------------
-- OPTION A: Oracle SQLcl Direct CSV Load (run from project root in sqlcl)
-- ----------------------------------------------------------------------------
SET DATEFORMAT 'YYYY-MM-DD'
SET LOADFORMAT CSV HEADER ON DELIMITER ',' ENCLOSING '"'

LOAD dim_season                  data/cleaned/dim_season.csv
LOAD dim_team                    data/cleaned/dim_team.csv
LOAD dim_venue                   data/cleaned/dim_venue.csv
LOAD dim_player                  data/cleaned/dim_player.csv
LOAD dim_match                   data/cleaned/dim_match.csv
LOAD fact_deliveries             data/cleaned/fact_deliveries.csv
LOAD fact_player_batting_innings data/cleaned/fact_player_batting_innings.csv
LOAD fact_player_bowling_innings data/cleaned/fact_player_bowling_innings.csv

COMMIT;

-- ----------------------------------------------------------------------------
-- OPTION B: Oracle SQL*Loader Commands (run from OS shell at project root)
-- ----------------------------------------------------------------------------
-- sqlldr userid=ipl_user/password@ORCLPDB1 control=sql/oracle/ctl/dim_season.ctl log=logs/dim_season.log
-- sqlldr userid=ipl_user/password@ORCLPDB1 control=sql/oracle/ctl/dim_team.ctl log=logs/dim_team.log
-- sqlldr userid=ipl_user/password@ORCLPDB1 control=sql/oracle/ctl/dim_venue.ctl log=logs/dim_venue.log
-- sqlldr userid=ipl_user/password@ORCLPDB1 control=sql/oracle/ctl/dim_player.ctl log=logs/dim_player.log
-- sqlldr userid=ipl_user/password@ORCLPDB1 control=sql/oracle/ctl/dim_match.ctl log=logs/dim_match.log
-- sqlldr userid=ipl_user/password@ORCLPDB1 control=sql/oracle/ctl/fact_deliveries.ctl direct=true log=logs/fact_deliveries.log
-- sqlldr userid=ipl_user/password@ORCLPDB1 control=sql/oracle/ctl/fact_player_batting_innings.ctl direct=true log=logs/fact_bat.log
-- sqlldr userid=ipl_user/password@ORCLPDB1 control=sql/oracle/ctl/fact_player_bowling_innings.ctl direct=true log=logs/fact_bowl.log

-- ----------------------------------------------------------------------------
-- Post-Load Integrity & Row-Count Verification Query
-- ----------------------------------------------------------------------------
SELECT 'DIM_SEASON'                   AS table_name, COUNT(*) AS row_cnt FROM dim_season
UNION ALL
SELECT 'DIM_TEAM'                     AS table_name, COUNT(*) AS row_cnt FROM dim_team
UNION ALL
SELECT 'DIM_VENUE'                    AS table_name, COUNT(*) AS row_cnt FROM dim_venue
UNION ALL
SELECT 'DIM_PLAYER'                   AS table_name, COUNT(*) AS row_cnt FROM dim_player
UNION ALL
SELECT 'DIM_MATCH'                    AS table_name, COUNT(*) AS row_cnt FROM dim_match
UNION ALL
SELECT 'FACT_DELIVERIES'              AS table_name, COUNT(*) AS row_cnt FROM fact_deliveries
UNION ALL
SELECT 'FACT_PLAYER_BATTING_INNINGS'  AS table_name, COUNT(*) AS row_cnt FROM fact_player_batting_innings
UNION ALL
SELECT 'FACT_PLAYER_BOWLING_INNINGS'  AS table_name, COUNT(*) AS row_cnt FROM fact_player_bowling_innings;
