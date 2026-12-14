# 4. Analytical Insights Summary (IPL 2008–2024)

All insights below are derived directly from the cleaned Star Schema tables (`1,095` matches, `260,920` deliveries, `741` players) and verified against official IPL records through the 2024 season.

---

## 4.1 Era-Level Scoring Acceleration (2008–2024)
Across four distinct IPL eras, T20 batting tempo has undergone a structural shift—accelerating sharply in the **Impact Player Era (2022–2024)**:

| Era | Total Runs | Legal Balls | Sixes Hit | Run Rate (RPO) | Balls per Six |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **2008–2012 (Foundation)** | 96,728 | 73,597 | 3,086 | **7.89** | 23.8 |
| **2013–2017 (Consolidation)** | 97,413 | 71,596 | 3,425 | **8.16** | 20.9 |
| **2018–2021 (Modern T20)** | 77,275 | 55,535 | 3,078 | **8.35** | 18.0 |
| **2022–2024 (Impact Player Era)** | 76,054 | 50,591 | 3,447 | **9.02** | **14.7** |

- **Key Takeaway**: Scoring rate climbed by **+1.13 runs per over** (+14.3%) from the foundation era (`7.89`) to `2022–2024` (`9.02`), while six-hitting frequency accelerated from **1 six every 23.8 balls** to **1 six every 14.7 balls**.

---

## 4.2 Season Leaders: Orange Cap & Purple Cap Extremes
![Season Orange and Purple Caps](file:///C:/Users/91766/.gemini/antigravity/scratch/ipl-player-performance-dashboard/docs/assets/season_orange_purple_caps.png)

- **Highest Single-Season Run Tally**: **V Kohli** (2016: **973 runs**), followed by **Shubman Gill** (2023: **890 runs**) and **JC Buttler** (2022: **863 runs**).
- **Most Consistent Orange Cap Winner**: **DA Warner** won 3 Orange Caps (**2015**: 562, **2017**: 641, **2019**: 692), while **V Kohli** (**2016**, **2024**) and **CH Gayle** (**2011**, **2012**) each won twice.
- **Highest Single-Season Wicket Tally**: **DJ Bravo** (2013: **32 wickets**) and **HV Patel** (2021: **32 wickets**) share the all-time season record, followed by **K Rabada** (2020/21: **30 wickets**).
- **Repeat Purple Cap Winners**: **B Kumar** (2016, 2017), **DJ Bravo** (2013, 2015), and **HV Patel** (2021, 2024) each captured two Purple Caps.

---

## 4.3 Player Archetypes & Phase Strike-Rate Profiles (5 Verified Legends)
![Phase Strike Rate Comparison](file:///C:/Users/91766/.gemini/antigravity/scratch/ipl-player-performance-dashboard/docs/assets/player_comparison_phase_splits.png)

| Player | Career Runs | Avg | Career SR | Powerplay (1–6) SR | Middle (7–15) SR | Death (16–20) SR | Tactical Archetype |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **V Kohli** | 8,004 | 38.67 | 131.97 | 122.98 | 124.33 | **187.37** | Anchor-to-Accelerator (highest Death SR among the 5) |
| **DA Warner** | 6,565 | **40.52** | **139.77** | **138.28** | **134.83** | 176.90 | Powerplay Enforcer (highest Avg, Overall SR, PP & Middle SR) |
| **RG Sharma** | 6,628 | 29.72 | 131.14 | 122.35 | 120.50 | 180.98 | Boundary-Heavy Tempo Opener & Death Finisher |
| **S Dhawan** | 6,769 | 35.26 | 127.14 | 122.84 | 126.52 | 158.67 | Classical Accumulator (steady across Powerplay & Middle) |
| **MS Dhoni** | 5,243 | 39.13 | 137.54 | 81.94 | 100.96 | **176.42** | Specialist Finisher (**95 Not Outs** in 229 innings—41.5% unbeaten rate!) |

---

## 4.4 Bowling Dominance & Economy Trade-offs
- **Wicket Volume Leader**: **YS Chahal** leads all-time IPL bowling with **205 wickets** in 159 bowling innings (`7.84` economy, `17.18` strike rate).
- **Control + Wicket Dual Threat**: **SP Narine** (`180 wickets` tied #5 all-time with **R Ashwin**) maintains the stingiest economy (**6.73**) among all bowlers with 150+ wickets, while **JJ Bumrah** (**165 wickets**, `7.30` economy, `18.50` strike rate) delivers elite strike-rate + containment across Powerplay and Death overs.
