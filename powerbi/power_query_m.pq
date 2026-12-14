// ============================================================================
// IPL Player Performance Dashboard - Power Query (M) Scripts
// ============================================================================
// Instructions:
//   1. Create a Power BI Parameter named `DataFolderPath` (Text), set to your
//      local `data/cleaned` folder path, e.g.:
//      "C:\Users\...\ipl-player-performance-dashboard\data\cleaned\"
//   2. Paste each query below into Power BI Desktop -> Transform Data ->
//      Blank Query -> Advanced Editor.
//   (Alternatively, connect directly to Oracle Database views in sql/oracle/04_views_and_materialized_views.sql)
// ============================================================================

// --- Query 1: dim_season ---
let
    Source = Csv.Document(File.Contents(DataFolderPath & "dim_season.csv"), [Delimiter=",", Columns=7, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    ChangedTypes = Table.TransformColumnTypes(PromotedHeaders, {
        {"season_id", Int64.Type}, {"season_label", type text}, {"season_year", Int64.Type},
        {"era_label", type text}, {"total_matches", Int64.Type},
        {"first_match_date", type date}, {"last_match_date", type date}
    })
in
    ChangedTypes

// --- Query 2: dim_team ---
let
    Source = Csv.Document(File.Contents(DataFolderPath & "dim_team.csv"), [Delimiter=",", Columns=5, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    ChangedTypes = Table.TransformColumnTypes(PromotedHeaders, {
        {"team_id", Int64.Type}, {"team_name", type text}, {"team_short_code", type text},
        {"historical_names", type text}, {"is_active_2024", Int64.Type}
    })
in
    ChangedTypes

// --- Query 3: dim_venue ---
let
    Source = Csv.Document(File.Contents(DataFolderPath & "dim_venue.csv"), [Delimiter=",", Columns=5, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    ChangedTypes = Table.TransformColumnTypes(PromotedHeaders, {
        {"venue_id", Int64.Type}, {"venue_name", type text}, {"city", type text},
        {"country", type text}, {"raw_venue_variants", type text}
    })
in
    ChangedTypes

// --- Query 4: dim_player ---
let
    Source = Csv.Document(File.Contents(DataFolderPath & "dim_player.csv"), [Delimiter=",", Columns=6, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    ChangedTypes = Table.TransformColumnTypes(PromotedHeaders, {
        {"player_id", Int64.Type}, {"player_name", type text}, {"primary_role", type text},
        {"first_season", Int64.Type}, {"last_season", Int64.Type}, {"teams_played", type text}
    })
in
    ChangedTypes

// --- Query 5: dim_player_compare (Disconnected Role-Playing Copy for Player Comparison Page) ---
let
    Source = dim_player,
    Renamed = Table.RenameColumns(Source, {
        {"player_id", "compare_player_id"},
        {"player_name", "Compare Player"},
        {"primary_role", "Compare Role"}
    })
in
    Renamed

// --- Query 6: dim_match ---
let
    Source = Csv.Document(File.Contents(DataFolderPath & "dim_match.csv"), [Delimiter=",", Columns=20, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    ChangedTypes = Table.TransformColumnTypes(PromotedHeaders, {
        {"match_id", Int64.Type}, {"season_id", Int64.Type}, {"match_date", type date},
        {"city", type text}, {"venue_id", Int64.Type}, {"match_type", type text},
        {"team1_id", Int64.Type}, {"team2_id", Int64.Type}, {"toss_winner_id", Int64.Type},
        {"toss_decision", type text}, {"winner_id", Int64.Type}, {"result", type text},
        {"result_margin", Int64.Type}, {"target_runs", Int64.Type}, {"target_overs", type number},
        {"is_super_over_match", Int64.Type}, {"method", type text}, {"player_of_match_id", Int64.Type},
        {"umpire1", type text}, {"umpire2", type text}
    })
in
    ChangedTypes

// --- Query 7: fact_player_batting_innings ---
let
    Source = Csv.Document(File.Contents(DataFolderPath & "fact_player_batting_innings.csv"), [Delimiter=",", Columns=22, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    ChangedTypes = Table.TransformColumnTypes(PromotedHeaders, {
        {"batting_innings_id", Int64.Type}, {"match_id", Int64.Type}, {"season_id", Int64.Type},
        {"venue_id", Int64.Type}, {"inning", Int64.Type}, {"batting_team_id", Int64.Type},
        {"bowling_team_id", Int64.Type}, {"player_id", Int64.Type}, {"runs_scored", Int64.Type},
        {"balls_faced", Int64.Type}, {"fours", Int64.Type}, {"sixes", Int64.Type}, {"dots", Int64.Type},
        {"is_dismissed", Int64.Type}, {"is_not_out", Int64.Type}, {"is_retired_hurt", Int64.Type},
        {"dismissal_kind", type text}, {"dismissed_by_bowler_id", Int64.Type},
        {"is_fifty", Int64.Type}, {"is_hundred", Int64.Type}, {"is_duck", Int64.Type},
        {"strike_rate", type number}
    })
in
    ChangedTypes

// --- Query 8: fact_player_bowling_innings ---
let
    Source = Csv.Document(File.Contents(DataFolderPath & "fact_player_bowling_innings.csv"), [Delimiter=",", Columns=22, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    ChangedTypes = Table.TransformColumnTypes(PromotedHeaders, {
        {"bowling_innings_id", Int64.Type}, {"match_id", Int64.Type}, {"season_id", Int64.Type},
        {"venue_id", Int64.Type}, {"inning", Int64.Type}, {"bowling_team_id", Int64.Type},
        {"batting_team_id", Int64.Type}, {"player_id", Int64.Type}, {"legal_balls_bowled", Int64.Type},
        {"overs_notation", type number}, {"runs_conceded", Int64.Type}, {"wickets_taken", Int64.Type},
        {"dots_bowled", Int64.Type}, {"wides_bowled", Int64.Type}, {"noballs_bowled", Int64.Type},
        {"fours_conceded", Int64.Type}, {"sixes_conceded", Int64.Type}, {"maidens", Int64.Type},
        {"is_three_wkt_haul", Int64.Type}, {"is_four_wkt_haul", Int64.Type}, {"is_five_wkt_haul", Int64.Type},
        {"economy_rate", type number}
    })
in
    ChangedTypes

// --- Query 9: fact_deliveries ---
let
    Source = Csv.Document(File.Contents(DataFolderPath & "fact_deliveries.csv"), [Delimiter=",", Columns=31, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    ChangedTypes = Table.TransformColumnTypes(PromotedHeaders, {
        {"delivery_id", Int64.Type}, {"match_id", Int64.Type}, {"season_id", Int64.Type},
        {"venue_id", Int64.Type}, {"inning", Int64.Type}, {"is_super_over", Int64.Type},
        {"over_num", Int64.Type}, {"ball_num", Int64.Type}, {"phase", type text},
        {"batting_team_id", Int64.Type}, {"bowling_team_id", Int64.Type}, {"batter_id", Int64.Type},
        {"bowler_id", Int64.Type}, {"non_striker_id", Int64.Type}, {"batsman_runs", Int64.Type},
        {"extra_runs", Int64.Type}, {"total_runs", Int64.Type}, {"extras_type", type text},
        {"is_legal_ball_batter", Int64.Type}, {"is_legal_ball_bowler", Int64.Type},
        {"bowler_runs_conceded", Int64.Type}, {"is_wicket", Int64.Type},
        {"player_dismissed_id", Int64.Type}, {"dismissal_kind", type text},
        {"is_batter_out", Int64.Type}, {"is_bowler_wicket", Int64.Type},
        {"fielder_id", Int64.Type}, {"is_dot_ball", Int64.Type},
        {"is_four", Int64.Type}, {"is_six", Int64.Type}, {"ball_quality_flag", type text}
    })
in
    ChangedTypes
