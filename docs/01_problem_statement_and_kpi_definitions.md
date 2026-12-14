# 1. Problem Statement & KPI Definitions

## 1.1 Business & Domain Context
- **Domain**: Sports & Entertainment (Indian Premier League — T20 Franchise Cricket, Seasons 2008–2024)
- **Dataset**: Kaggle IPL Complete Dataset (`matches.csv`: 1,095 matches; `deliveries.csv`: 260,920 ball-by-ball records)
- **Primary Stakeholders**:
  - **Franchise Analytics & Auction Scouts**: Evaluate player consistency, phase-specific acceleration (Powerplay vs. Middle vs. Death overs), and bowling economy under pressure.
  - **Broadcasters & Content Producers**: Power live player cards, season Orange/Purple Cap leaderboards, and head-to-head comparison graphics.
  - **Fans & Analysts**: Explore multi-season player trajectories across standardized venues and franchise lineages.

## 1.2 Problem Statement
Raw ball-by-ball cricket logs cannot be directly summed for official leaderboards or BI dashboards because naive aggregations break official Laws of Cricket and T20 statistical conventions:
1. **Super Over Contamination**: `deliveries.csv` mixes regular match innings (`inning` 1–2) with Super Overs (`inning` 3–6), which are excluded from official career batting and bowling records.
2. **Dismissal Attribution Bugs**: In 533 run-out events, the dismissed player is the `non_striker`, not the `batter` on strike; additionally, `retired hurt` (15 events) is officially **Not Out**, whereas `retired out` (3 events) is **Out**.
3. **Ball & Extra Accounting**: Wides count toward team extras but NOT toward a batter's balls faced; no-balls count as a ball faced by the batter (unless also wide) but NOT as a legal ball bowled by the bowler; byes, leg-byes, and penalty runs do NOT charge runs conceded to the bowler.
4. **Entity Drift**: Franchise rebrandings (e.g., `Delhi Daredevils` → `Delhi Capitals`, `Kings XI Punjab` → `Punjab Kings`, `Royal Challengers Bangalore` → `Royal Challengers Bengaluru`), stadium renamings (58 raw venue variants → 36 canonical venues), mixed season labels (`2007/08` vs `2009`), and missing `city` values (51 matches in Dubai/Sharjah) fragment longitudinal analysis.
5. **Ranking Ties**: Season and career leaderboards frequently exhibit ties (e.g., `SP Narine` and `R Ashwin` tied at 180 career wickets; 29 top-20 season batting ties).

**Objective**: Build an end-to-end, reproducible analytics pipeline—Python cleaning & Star Schema ETL, Oracle SQL analytical ranking & view layer, and Power BI dashboard design—verified to 100% numeric parity against official IPL career statistics.

---

## 1.3 Official KPI Definitions

All career and season metrics exclude Super Overs (`inning > 2`) and strictly adhere to official IPL / ESPNcricinfo conventions:

| Category | KPI | Formula / Rule | Edge-Case Handling |
| :--- | :--- | :--- | :--- |
| **Batting** | **Innings (`Inn`)** | Distinct `(match_id, inning)` where player appeared as `batter` OR `non_striker` | Includes non-striker-only appearances (e.g. run out without facing a ball) |
| **Batting** | **Not Outs (`NO`)** | `Innings - Dismissals` | `retired hurt` counts as **Not Out**; `retired out` and `obstructing the field` count as **Out** |
| **Batting** | **Total Runs** | $\sum \text{batsman\_runs}$ (where `is_super_over = 0`) | Excludes wide/bye/legbye/noball extras and Super Overs |
| **Batting** | **Balls Faced (`BF`)** | Count of deliveries where `extras_type != 'wides'` | Includes no-balls, byes, and leg-byes faced by the batter |
| **Batting** | **Batting Average** | $\frac{\text{Total Runs}}{\text{Dismissals}}$ | Returns `NULL`/`BLANK()` when `Dismissals = 0` |
| **Batting** | **Strike Rate (`SR`)** | $\frac{\text{Total Runs} \times 100}{\text{Balls Faced}}$ | Safe `NULLIF`/`DIVIDE` when `Balls Faced = 0` |
| **Batting** | **Boundary Run %** | $\frac{(\text{Fours} \times 4) + (\text{Sixes} \times 6)}{\text{Total Runs}} \times 100$ | Measures boundary dependency |
| **Bowling** | **Legal Balls Bowled** | Count where `extras_type NOT IN ('wides', 'noballs')` | Used for overs (`TRUNC(balls/6) + MOD(balls,6)/10`) and economy |
| **Bowling** | **Runs Conceded** | $\sum (\text{batsman\_runs} + \text{wides/noballs extra\_runs})$ | Excludes byes, leg-byes, and penalty runs |
| **Bowling** | **Wickets Taken** | Count where `dismissal_kind IN ('caught','bowled','lbw','caught and bowled','stumped','hit wicket')` | Excludes `run out`, `retired hurt`, `retired out`, `obstructing the field` |
| **Bowling** | **Economy Rate** | $\frac{\text{Runs Conceded} \times 6}{\text{Legal Balls Bowled}}$ | Safe division when `Legal Balls Bowled = 0` |
| **Bowling** | **Bowling Average** | $\frac{\text{Runs Conceded}}{\text{Wickets Taken}}$ | `NULL` when `Wickets Taken = 0` |
| **Bowling** | **Bowling Strike Rate** | $\frac{\text{Legal Balls Bowled}}{\text{Wickets Taken}}$ | Balls per wicket |
| **Ranking** | **Competition Rank** | Oracle `RANK()` / DAX `RANKX(..., SKIP)` | Preserves true ties (e.g., `5, 5, 7`) |
| **Ranking** | **Dense Rank** | Oracle `DENSE_RANK()` / DAX `RANKX(..., DENSE)` | Preserves ties without gaps (`5, 5, 6`) |
| **Phase** | **Match Phases** | `Powerplay (1-6)` (`over < 6`), `Middle (7-15)` (`6 <= over < 15`), `Death (16-20)` (`over >= 15`) | 0-indexed `over` in raw data mapped cleanly to 1-indexed overs |

---

## 1.4 Measurable Acceptance Criteria

| Acceptance Criterion | Verification Method | Target Result |
| :--- | :--- | :--- |
| **AC-1**: Runs, Batting Average, Strike Rate, Innings, and Not-Outs match official IPL 2024 career stats for 5 sample players (`V Kohli`, `S Dhawan`, `RG Sharma`, `DA Warner`, `MS Dhoni`) | Automated assertions in Python (`src/verify_official_stats.py`) and SQL (`src/validate_sql_logic.py`) | **100% Exact Match** (tolerance $\le 0.01$ on rounded decimals) |
| **AC-2**: Top Performers by Season (Orange Cap & Purple Cap) with explicit tie handling (`RANK()` vs `DENSE_RANK()`) | Oracle SQL (`03_batting_bowling_rankings.sql`) + SQLite parity test + Dashboard Overview Page | All 17 seasons (2008–2024) verified; ties flagged |
| **AC-3**: Player Comparison Page & Player Cards (Batting + Bowling + Phase Splits) with interactive slicers and drill-down | Power BI DAX/M/Design (`powerbi/`) + Interactive HTML Dashboard (`reports/ipl_dashboard_preview.html`) | Side-by-side KPI & Phase SR deltas functional |
