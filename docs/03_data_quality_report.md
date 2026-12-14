# 3. Data Quality Report & Official Verification Audit

## 3.1 Executive Summary
The raw Kaggle IPL Complete Dataset (`matches.csv`: **1,095** matches; `deliveries.csv`: **260,920** deliveries across **17 seasons** from `2007/08` to `2024`) was audited and cleaned via [`clean_ipl_data.py`](file:///C:/Users/91766/.gemini/antigravity/scratch/ipl-player-performance-dashboard/src/clean_ipl_data.py) and verified via [`verify_official_stats.py`](file:///C:/Users/91766/.gemini/antigravity/scratch/ipl-player-performance-dashboard/src/verify_official_stats.py) and [`validate_sql_logic.py`](file:///C:/Users/91766/.gemini/antigravity/scratch/ipl-player-performance-dashboard/src/validate_sql_logic.py).

Every edge case required by the acceptance criteria—**Not-out innings**, **Ties in rank**, **Missing/anomalous balls data**, and **5-player verification against official IPL stats**—passed **100%**.

---

## 3.2 Critical Edge-Case Audits

### A. Not-Out Innings, Retired Hurt & Non-Striker Run-Outs
| Audit Check | Observed Count | Handling Implemented | Impact if Unhandled |
| :--- | :---: | :--- | :--- |
| **Non-striker dismissals** (`player_dismissed == non_striker`) | **533** | Join dismissals strictly on `player_dismissed_id` and include non-strikers in `fact_player_batting_innings` | Naive `batter`-only grouping undercounts innings (e.g. `RG Sharma`: 251 vs official **252**, `MS Dhoni`: 228 vs official **229**) and misattributes 533 outs! |
| **Retired hurt** (`dismissal_kind = 'retired hurt'`) | **15** | `is_batter_out = 0`, `is_not_out = 1`, `is_retired_hurt = 1` | Under-counts Not Outs and lowers batting average (e.g. `S Dhawan` had 1 retired hurt; treating it as Out drops his avg from **35.26** to 35.07) |
| **Retired out** (`dismissal_kind = 'retired out'`) | **3** | `is_batter_out = 1`, `is_bowler_wicket = 0` | Correctly counts as an Out for batter average without crediting bowler |
| **Obstructing the field** | **3** | `is_batter_out = 1`, `is_bowler_wicket = 0` | Correctly counts as batter Out, not bowler wicket |
| **Super Over deliveries** (`inning > 2`) | **161** (across innings 3, 4, 5, 6) | Flagged `is_super_over = 1` in `fact_deliveries`, excluded from career batting/bowling fact tables | Including Super Overs inflates runs/wickets beyond official IPL career records |

### B. Missing Balls & Over-Count Anomalies
An automated sequence and legal-ball audit across all **42,180** normal-innings overs (`inning <= 2`) revealed:
- **Zero sequence gaps**: `0` overs have non-contiguous or duplicated `ball` index numbers (`1..N`).
- **4 Mid-Innings Short Overs (`SHORT_NON_FINAL_OVER`, 27 deliveries)**: Four non-final overs contain only **5 legal balls** instead of 6 in the Cricsheet/Kaggle source (likely umpire ball-miscount events recorded as-is):
  - `match_id = 335987`, Inning 1, Over 7 (5 legal balls + 2 wides)
  - `match_id = 336015`, Inning 2, Over 14 (5 legal balls + 2 wides)
  - `match_id = 501202`, Inning 1, Over 5 (5 legal balls + 1 noball)
  - `match_id = 501255`, Inning 2, Over 9 (5 legal balls + 2 wides)
- **29 Extra-Ball Overs (`EXTRA_BALLS_OVER`, 225 deliveries)**: Overs with $>6$ legal balls (umpire over-count / penalty coding).
- **622 Final Overs with $<6$ Legal Balls**: Expected normal innings endings (successful run chases, all-outs, or rain interruptions).
- **Ball Quality Flag Summary** in `fact_deliveries`:
  - `OK`: **260,507** deliveries
  - `EXTRA_BALLS_OVER`: **225** deliveries
  - `SUPER_OVER`: **161** deliveries
  - `SHORT_NON_FINAL_OVER`: **27** deliveries
- **Matches with 0 deliveries**: **0** (all 1,095 matches in `matches.csv` are present in `deliveries.csv`).
- **No-result matches**: **5** matches (`winner` is `NULL`, `result = 'no result'`).

### C. Ties in Rank (`RANK()` vs `DENSE_RANK()`)
Ties occur frequently across IPL history and must NOT be broken arbitrarily with `ROW_NUMBER()` on leaderboard displays:
- **All-Time Career Bowling Tie**: `SP Narine` and `R Ashwin` are tied at **180 wickets** (both **Rank #5** via `RANK()` / `DENSE_RANK()`; `7` is the next rank under `RANK()` for `A Mishra` with 174 wickets).
- **Season Batting Top-20 Ties**: **29** tied rows across seasons (e.g., 2009: `KC Sangakkara` & `MS Dhoni` tied at 332 runs; 2009/10: `AT Rayudu`, `S Badrinath`, and `V Sehwag` 3-way tie at 356 runs).
- **Season Bowling Top-10 Ties**: **106** tied rows across seasons (e.g., 2007/08: `S Sreesanth` & `SK Warne` tied at 19 wickets for Rank #2).

### D. Metadata Standardization & Null Handling
- **Missing `city` (51 rows)**: All 51 null cities belonged to UAE venues (`Dubai International Cricket Stadium`: 33; `Sharjah Cricket Stadium`: 18) and were deterministically imputed to `Dubai` and `Sharjah`.
- **Season Labels**: Standardized `'2007/08'` → `2008`, `'2009/10'` → `2010`, `'2020/21'` → `2020` while preserving `season_label`.
- **Team Canonicalization**: **19** raw team strings consolidated to **15** canonical franchises (`Delhi Daredevils` → `Delhi Capitals`, `Kings XI Punjab` → `Punjab Kings`, `Royal Challengers Bangalore` → `Royal Challengers Bengaluru`, `Rising Pune Supergiants` → `Rising Pune Supergiant`).
- **Venue Canonicalization**: **58** raw stadium names consolidated to **36** canonical venues (e.g., `Feroz Shah Kotla` → `Arun Jaitley Stadium, Delhi`; `Sardar Patel Stadium, Motera` → `Narendra Modi Stadium, Ahmedabad`).

---

## 3.3 Verification Against Official IPL Stats (2008–2024)

### 5 Sample Batters Verification Table

| Player | Innings | Not Outs (Retired Hurt) | Total Runs | Balls Faced | Batting Avg | Strike Rate | Official IPL Status |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **V Kohli** | 244 | 37 (0) | **8,004** | 6,065 | **38.67** | **131.97** | **EXACT MATCH** |
| **S Dhawan** | 221 | 29 (1) | **6,769** | 5,324 | **35.26** | **127.14** | **EXACT MATCH** |
| **RG Sharma** | 252 | 29 (0) | **6,628** | 5,054 | **29.72** | **131.14** | **EXACT MATCH** |
| **DA Warner** | 184 | 22 (0) | **6,565** | 4,697 | **40.52** | **139.77** | **EXACT MATCH** |
| **MS Dhoni** | 229 | 95 (0) | **5,243** | 3,812 | **39.13** | **137.54** | **EXACT MATCH** |

### Additional Bowler Verification Table

| Bowler | Bowling Innings | Wickets | Economy | Bowling Avg | Bowling SR | All-Time Rank | Official IPL Status |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **YS Chahal** | 159 | **205** | **7.84** | 22.45 | 17.18 | #1 | **EXACT MATCH** |
| **SP Narine** | 175 | **180** | **6.73** | 25.39 | 22.64 | #5 (Tied w/ R Ashwin) | **EXACT MATCH** |
| **JJ Bumrah** | 133 | **165** | **7.30** | 22.52 | 18.50 | #9 | **EXACT MATCH** |

![Five Players Verification](file:///C:/Users/91766/.gemini/antigravity/scratch/ipl-player-performance-dashboard/docs/assets/five_players_verification.png)
