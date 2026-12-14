# IPL Player Performance Dashboard (2008–2024)

**Domain**: Sports & Entertainment  
**Tech Stack**: Python (Pandas, NumPy, Matplotlib, Seaborn, SQLite) · Oracle SQL (19c/21c/23ai DDL, SQL*Loader, Window Functions, Views) · Power BI (Star Schema, Power Query M, DAX, Custom Theme)

An end-to-end, industry-grade sports analytics engineering project built on the **Kaggle Complete IPL Dataset (2008–2024)** (`1,095` matches, `260,920` deliveries, `741` players). Every batting and bowling metric is verified against official IPL career statistics—explicitly accounting for **not-out innings**, **retired hurt vs. retired out**, **non-striker run-outs**, **Super Over exclusions**, **ties in rank**, and **missing/anomalous ball counts**.

---

## Measurable Acceptance Criteria Status

| Acceptance Criterion | Status | Evidence |
| :--- | :---: | :--- |
| **Runs, Average & Strike Rate verified for 5 sample players** (`V Kohli`, `S Dhawan`, `RG Sharma`, `DA Warner`, `MS Dhoni`) + 3 bowlers (`YS Chahal`, `SP Narine`, `JJ Bumrah`) | **PASS (100% Exact)** | [`verify_official_stats.py`](file:///C:/Users/91766/.gemini/antigravity/scratch/ipl-player-performance-dashboard/src/verify_official_stats.py), [`03_data_quality_report.md`](file:///C:/Users/91766/.gemini/antigravity/scratch/ipl-player-performance-dashboard/docs/03_data_quality_report.md) |
| **Top Performers by Season** (Orange Cap & Purple Cap 2008–2024, tie-aware `RANK()` / `DENSE_RANK()`) | **PASS** | [`03_batting_bowling_rankings.sql`](file:///C:/Users/91766/.gemini/antigravity/scratch/ipl-player-performance-dashboard/sql/oracle/03_batting_bowling_rankings.sql), [`validate_sql_logic.py`](file:///C:/Users/91766/.gemini/antigravity/scratch/ipl-player-performance-dashboard/src/validate_sql_logic.py) |
| **Player Performance Cards & Head-to-Head Player Comparison Page** with slicers & drill-down | **PASS** | [`powerbi/`](file:///C:/Users/91766/.gemini/antigravity/scratch/ipl-player-performance-dashboard/powerbi/powerbi_build_guide.md), [`ipl_dashboard_preview.html`](file:///C:/Users/91766/.gemini/antigravity/scratch/ipl-player-performance-dashboard/reports/ipl_dashboard_preview.html) |

---

## Repository Structure

```text
ipl-player-performance-dashboard/
├── data/
│   ├── raw/                             # Raw Kaggle CSVs (matches.csv, deliveries.csv)
│   └── cleaned/                         # Cleaned Star Schema CSVs, dq_summary.json, verification_report.json
├── docs/
│   ├── 01_problem_statement_and_kpi_definitions.md
│   ├── 02_star_schema_diagram.md
│   ├── 03_data_quality_report.md
│   ├── 04_insights_summary.md
│   └── assets/                          # Star schema PNG & verification/insights charts
├── notebooks/
│   └── ipl_cleaning_and_eda.ipynb       # Reproducible Jupyter EDA & cleaning notebook
├── powerbi/
│   ├── dax_measures.dax                 # 30+ Batting, Bowling, Rank, Phase & Player Comparison DAX measures
│   ├── power_query_m.pq                 # Parameterized Power Query M import scripts
│   ├── ipl_theme.json                   # Custom IPL Gold & Midnight Navy theme
│   └── powerbi_build_guide.md           # Star Schema model & 4-page .pbix build/export guide
├── reports/
│   └── ipl_dashboard_preview.html       # Self-contained 4-tab interactive dashboard preview
├── sql/
│   └── oracle/
│       ├── 01_ddl_star_schema.sql       # Oracle 19c/21c/23ai Star Schema DDL + constraints + indexes
│       ├── 02_load_data.sql             # Oracle SQLcl & SQL*Loader load script
│       ├── 03_batting_bowling_rankings.sql # Window ranking, phase splits, 5-player check & DQ SQL
│       ├── 04_views_and_materialized_views.sql # BI consumption views
│       └── ctl/                         # Auto-generated SQL*Loader .ctl files for all 8 tables
├── src/
│   ├── clean_ipl_data.py                # Python Star Schema ETL & data quality auditor
│   ├── verify_official_stats.py         # Automated 5-player + bowler + edge-case verification
│   ├── validate_sql_logic.py            # SQL*Loader .ctl generator + SQLite SQL parity runner
│   ├── generate_visuals.py              # Publication-ready PNG charts & Star Schema diagram
│   └── build_html_dashboard.py          # Generates interactive HTML dashboard preview
└── README.md
```

---

## Quickstart

### 1. Run Python Cleaning, Verification & Visuals
```powershell
python src/clean_ipl_data.py
python src/verify_official_stats.py
python src/validate_sql_logic.py
python src/generate_visuals.py
python src/build_html_dashboard.py
```

### 2. Deploy to Oracle Database (19c / 21c / 23ai)
1. Create tables & indexes: run `sql/oracle/01_ddl_star_schema.sql`
2. Load cleaned CSVs via SQLcl (`LOAD`) or `sqlldr` using `sql/oracle/02_load_data.sql` and `sql/oracle/ctl/*.ctl`
3. Run analytical queries & create BI views: `sql/oracle/03_batting_bowling_rankings.sql` and `sql/oracle/04_views_and_materialized_views.sql`

### 3. Open Power BI Dashboard & Export `.pbix`
> **Note**: Power BI Desktop was not installed in the headless build environment, so a pre-compiled binary `.pbix` is not checked into the repo. Follow [`powerbi/powerbi_build_guide.md`](file:///C:/Users/91766/.gemini/antigravity/scratch/ipl-player-performance-dashboard/powerbi/powerbi_build_guide.md) to import `power_query_m.pq`, apply `ipl_theme.json`, paste `dax_measures.dax`, and save `IPL_Player_Performance.pbix`. You can also open [`reports/ipl_dashboard_preview.html`](file:///C:/Users/91766/.gemini/antigravity/scratch/ipl-player-performance-dashboard/reports/ipl_dashboard_preview.html) directly in any browser for an immediate interactive preview of all 4 dashboard pages.

---

## Verified 5 Sample Players Snapshot (2008–2024)

| Player | Innings | Not Outs | Runs | Batting Avg | Strike Rate |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **V Kohli** | 244 | 37 | 8,004 | 38.67 | 131.97 |
| **S Dhawan** | 221 | 29 | 6,769 | 35.26 | 127.14 |
| **RG Sharma** | 252 | 29 | 6,628 | 29.72 | 131.14 |
| **DA Warner** | 184 | 22 | 6,565 | 40.52 | 139.77 |
| **MS Dhoni** | 229 | 95 | 5,243 | 39.13 | 137.54 |
