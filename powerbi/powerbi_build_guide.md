# Power BI Dashboard Build & Export Guide (`IPL_Player_Performance.pbix`)

> **Environment Note**: Power BI Desktop is not pre-installed in the automated build environment, so a compiled binary `.pbix` cannot be generated headlessly without the Power BI Desktop application. All Power Query M scripts, DAX measures, Star Schema relationships, theme JSON, and visual page specifications are provided here so you can assemble and save `IPL_Player_Performance.pbix` in Power BI Desktop in under 10 minutes.

---

## 1. Load Data & Configure Star Schema

1. Open **Power BI Desktop** (Windows).
2. Click **Transform data -> Manage Parameters -> New Parameter**:
   - Name: `DataFolderPath`, Type: `Text`, Current Value: `<repo_path>\data\cleaned\` (include trailing slash).
3. Import queries from [`power_query_m.pq`](file:///C:/Users/91766/.gemini/antigravity/scratch/ipl-player-performance-dashboard/powerbi/power_query_m.pq) (`dim_season`, `dim_team`, `dim_venue`, `dim_player`, `dim_player_compare`, `dim_match`, `fact_player_batting_innings`, `fact_player_bowling_innings`, `fact_deliveries`).
   - *(Optional Enterprise Mode)*: Connect directly to Oracle Database using the views in `sql/oracle/04_views_and_materialized_views.sql`.
4. Configure **Model View Relationships** (All 1-to-Many `*` single-direction `dim -> fact`):
   - `dim_season[season_id]` -> `fact_player_batting_innings[season_id]`, `fact_player_bowling_innings[season_id]`, `fact_deliveries[season_id]`
   - `dim_player[player_id]` -> `fact_player_batting_innings[player_id]`, `fact_player_bowling_innings[player_id]`, `fact_deliveries[batter_id]` (and inactive to `bowler_id`)
   - `dim_team[team_id]` -> `fact_player_batting_innings[batting_team_id]`, `fact_player_bowling_innings[bowling_team_id]`
   - `dim_venue[venue_id]` -> `fact_player_batting_innings[venue_id]`, `fact_player_bowling_innings[venue_id]`
   - `dim_match[match_id]` -> `fact_player_batting_innings[match_id]`, `fact_player_bowling_innings[match_id]`, `fact_deliveries[match_id]`
   - `dim_player_compare`: **Keep disconnected** (used by `TREATAS` DAX measures for Player B!).
5. Apply Theme: **View -> Themes -> Browse for themes ->** select [`ipl_theme.json`](file:///C:/Users/91766/.gemini/antigravity/scratch/ipl-player-performance-dashboard/powerbi/ipl_theme.json).
6. Create a `_Measures` table and paste all formulas from [`dax_measures.dax`](file:///C:/Users/91766/.gemini/antigravity/scratch/ipl-player-performance-dashboard/powerbi/dax_measures.dax).

---

## 2. Dashboard Pages, Slicers & Drill-Down Design

### Page 1: Executive Overview & Top Performers by Season
- **Global Slicers (Top Bar)**: `dim_season[era_label]`, `dim_season[season_id]` (Dropdown/Slider), `dim_team[team_name]`, `dim_venue[country]`
- **KPI Cards (Top Row)**: `Total Runs`, `Total Wickets`, `Batting Strike Rate`, `Season Orange Cap Holder`, `Season Purple Cap Holder`
- **Visuals**:
  - **Clustered Bar Chart**: Top 10 Batters by `Total Runs` (with `Season Batting Rank` tooltip; supports **Drill-Down**: `dim_season[season_id] -> dim_match[match_date] -> fact_player_batting_innings[inning]`)
  - **Clustered Bar Chart**: Top 10 Bowlers by `Total Wickets` (with `Bowling Economy` & `Season Bowling Rank` showing ties)
  - **Line & Clustered Column Chart**: Season Trend (`dim_season[season_id]` on X-axis, `Total Runs` & `Batting Strike Rate` across eras 2008–2024)
  - **Matrix Table**: Season-by-Season Orange Cap & Purple Cap Leaders (with `Season Batting Rank` & `Season Bowling Rank`)

### Page 2: Player Performance Cards (Batting & Bowling)
- **Slicers**: `dim_player[player_name]` (Searchable single-select dropdown), `dim_season[season_id]`, `dim_venue[city]`
- **Batting Player Card (Left Panel)**:
  - Multi-row KPI Cards: `Batting Innings`, `Not Outs`, `Total Runs`, `High Score`, `Batting Average`, `Batting Strike Rate`, `Hundreds (100s)`, `Fifties (50s)`, `Fours`, `Sixes`, `Boundary Run %`
  - **Drill-Down Hierarchy Visual**: `dim_season[season_id] -> dim_match[match_date]` showing Season Runs + Strike Rate progression
- **Bowling Player Card (Right Panel)**:
  - Multi-row KPI Cards: `Bowling Innings`, `Overs Bowled (Decimal)`, `Total Wickets`, `Bowling Economy`, `Bowling Average`, `Bowling Strike Rate`, `Maidens`, `Dot Ball %`, `Four-Wicket Hauls`
  - **Stacked Bar Chart**: Phase-wise Impact (`fact_deliveries[phase]`: Powerplay 1–6, Middle 7–15, Death 16–20)

### Page 3: Head-to-Head Player Comparison Page
- **Side-by-Side Slicers**:
  - Left Slicer: `dim_player[player_name]` (**Player A**)
  - Right Slicer: `dim_player_compare[Compare Player]` (**Player B**)
  - Shared Filter Slicers: `dim_season[season_id]`, `dim_venue[city]`, `fact_deliveries[phase]`
- **Comparison KPI Matrix & Cards**:
  - `Total Runs` vs `Player B Runs` + `Runs Delta (A minus B)`
  - `Batting Average` vs `Player B Batting Average`
  - `Batting Strike Rate` vs `Player B Strike Rate` + `Strike Rate Delta (A minus B)`
  - `Total Wickets` vs `Player B Wickets` & `Bowling Economy` vs `Player B Economy`
- **Visual**: Side-by-side Season Runs & Strike Rate Trajectory comparing Player A vs Player B.

### Page 4: Venue & Phase Drill-Down + Data Quality Audit
- **Hierarchy Matrix (Drill-Down)**: `dim_venue[country] -> dim_venue[city] -> dim_venue[venue_name] -> dim_match[match_id]`
- **Phase Matrix**: `fact_deliveries[phase]` (`Powerplay (1-6)`, `Middle (7-15)`, `Death (16-20)`) with `Phase Runs (No Super Over)` and `Phase Strike Rate`
- **Data Quality Table**: `fact_deliveries[ball_quality_flag]` (`OK`, `EXTRA_BALLS_OVER`, `SUPER_OVER`, `SHORT_NON_FINAL_OVER`)

---

## 3. Save Final `.pbix`
Click **File -> Save As ->** `powerbi/IPL_Player_Performance.pbix`.
