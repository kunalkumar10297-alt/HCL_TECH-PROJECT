"""
Build Self-Contained Interactive HTML Dashboard Preview
=====================================================
Generates reports/ipl_dashboard_preview.html mirroring the 4 Power BI pages:
  1. Executive Overview & Top Performers by Season (with Season & Era slicers)
  2. Player Performance Cards (Batting & Bowling KPI cards + Season trend)
  3. Head-to-Head Player Comparison (Player A vs Player B + Phase Strike Rates)
  4. Data Quality & Official Stats Verification Audit
"""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
CLEAN_DIR = PROJECT_ROOT / "data" / "cleaned"
REPORTS_DIR = PROJECT_ROOT / "reports"


def build_html_dashboard() -> None:
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    players = pd.read_csv(CLEAN_DIR / "dim_player.csv")
    seasons = pd.read_csv(CLEAN_DIR / "dim_season.csv")
    teams = pd.read_csv(CLEAN_DIR / "dim_team.csv")
    bat = pd.read_csv(CLEAN_DIR / "fact_player_batting_innings.csv")
    bowl = pd.read_csv(CLEAN_DIR / "fact_player_bowling_innings.csv")
    deliv = pd.read_csv(CLEAN_DIR / "fact_deliveries.csv")
    dq = json.loads((CLEAN_DIR / "dq_summary.json").read_text(encoding="utf-8"))
    ver = json.loads((CLEAN_DIR / "verification_report.json").read_text(encoding="utf-8"))

    # Pre-aggregate season x player summaries for fast client-side filtering (lightweight JSON)
    bat_season = (
        bat.merge(players[["player_id", "player_name", "primary_role"]], on="player_id")
        .merge(teams[["team_id", "team_short_code"]], left_on="batting_team_id", right_on="team_id")
        .groupby(["season_id", "player_id", "player_name", "primary_role"])
        .agg(
            team=("team_short_code", "last"),
            inn=("batting_innings_id", "count"),
            no=("is_not_out", "sum"),
            outs=("is_dismissed", "sum"),
            runs=("runs_scored", "sum"),
            bf=("balls_faced", "sum"),
            fours=("fours", "sum"),
            sixes=("sixes", "sum"),
            hs=("runs_scored", "max"),
            fifties=("is_fifty", "sum"),
            hundreds=("is_hundred", "sum"),
        )
        .reset_index()
    )

    bowl_season = (
        bowl.merge(players[["player_id", "player_name", "primary_role"]], on="player_id")
        .merge(teams[["team_id", "team_short_code"]], left_on="bowling_team_id", right_on="team_id")
        .groupby(["season_id", "player_id", "player_name", "primary_role"])
        .agg(
            team=("team_short_code", "last"),
            inn=("bowling_innings_id", "count"),
            balls=("legal_balls_bowled", "sum"),
            rc=("runs_conceded", "sum"),
            wkts=("wickets_taken", "sum"),
            maidens=("maidens", "sum"),
            dots=("dots_bowled", "sum"),
        )
        .reset_index()
    )

    phase_career = (
        deliv[deliv["is_super_over"] == 0]
        .merge(players[["player_id", "player_name"]], left_on="batter_id", right_on="player_id")
        .groupby(["player_name", "phase"])
        .agg(runs=("batsman_runs", "sum"), bf=("is_legal_ball_batter", "sum"))
        .reset_index()
    )

    # Top 120 active/notable players for comparison dropdowns
    top_bat_names = bat_season.groupby("player_name")["runs"].sum().nlargest(100).index.tolist()
    top_bowl_names = bowl_season.groupby("player_name")["wkts"].sum().nlargest(60).index.tolist()
    featured_players = sorted(set(top_bat_names) | set(top_bowl_names))

    payload = {
        "seasons": seasons[["season_id", "season_label", "era_label", "total_matches"]].to_dict(orient="records"),
        "bat_season": bat_season.to_dict(orient="records"),
        "bowl_season": bowl_season.to_dict(orient="records"),
        "phase_career": phase_career[phase_career["player_name"].isin(featured_players)].to_dict(orient="records"),
        "featured_players": featured_players,
        "dq": dq,
        "verification": ver,
    }

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>IPL Player Performance Dashboard (2008–2024)</title>
<style>
  :root {{
    --bg: #0f172a; --card: #1e293b; --border: #334155;
    --text: #f8fafc; --muted: #94a3b8; --gold: #f59e0b;
    --blue: #3b82f6; --green: #10b981; --purple: #a855f7;
  }}
  * {{ box-sizing: border-box; font-family: 'Segoe UI', system-ui, sans-serif; }}
  body {{ margin: 0; background: var(--bg); color: var(--text); padding: 20px; }}
  header {{ display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; border-bottom: 1px solid var(--border); padding-bottom: 14px; margin-bottom: 18px; }}
  h1 {{ margin: 0; font-size: 1.45rem; color: var(--gold); }}
  .sub {{ color: var(--muted); font-size: 0.85rem; margin-top: 4px; }}
  .tabs {{ display: flex; gap: 8px; flex-wrap: wrap; margin-bottom: 18px; }}
  .tab {{ background: var(--card); border: 1px solid var(--border); color: var(--muted); padding: 8px 16px; border-radius: 8px; cursor: pointer; font-weight: 600; }}
  .tab.active {{ background: var(--gold); color: #0f172a; border-color: var(--gold); }}
  .panel {{ display: none; }}
  .panel.active {{ display: block; }}
  .slicers {{ display: flex; gap: 14px; flex-wrap: wrap; background: var(--card); padding: 12px 16px; border-radius: 10px; border: 1px solid var(--border); margin-bottom: 18px; }}
  .slicer label {{ display: block; font-size: 0.72rem; text-transform: uppercase; color: var(--gold); margin-bottom: 4px; font-weight: 700; }}
  select {{ background: var(--bg); color: var(--text); border: 1px solid var(--border); border-radius: 6px; padding: 6px 10px; min-width: 170px; }}
  .kpi-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(170px, 1fr)); gap: 12px; margin-bottom: 18px; }}
  .kpi {{ background: var(--card); border: 1px solid var(--border); border-radius: 10px; padding: 14px; }}
  .kpi .lbl {{ font-size: 0.75rem; color: var(--muted); text-transform: uppercase; }}
  .kpi .val {{ font-size: 1.55rem; font-weight: 700; color: var(--gold); margin-top: 4px; }}
  .grid-2 {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(420px, 1fr)); gap: 16px; }}
  .box {{ background: var(--card); border: 1px solid var(--border); border-radius: 10px; padding: 16px; overflow-x: auto; }}
  .box h3 {{ margin: 0 0 12px 0; font-size: 1rem; color: #e2e8f0; }}
  table {{ width: 100%; border-collapse: collapse; font-size: 0.85rem; }}
  th, td {{ text-align: left; padding: 7px 8px; border-bottom: 1px solid var(--border); }}
  th {{ color: var(--gold); font-size: 0.75rem; text-transform: uppercase; }}
  .num {{ text-align: right; font-variant-numeric: tabular-nums; }}
  .badge {{ padding: 2px 7px; border-radius: 12px; font-size: 0.72rem; font-weight: 700; }}
  .tie {{ background: rgba(245,158,11,0.2); color: var(--gold); }}
  .ok {{ background: rgba(16,185,129,0.2); color: var(--green); }}
  .bar-wrap {{ background: #0f172a; border-radius: 4px; height: 10px; width: 100%; overflow: hidden; margin-top: 4px; }}
  .bar-fill {{ height: 100%; background: var(--blue); }}
  .bar-fill.b {{ background: var(--green); }}
</style>
</head>
<body>
<header>
  <div>
    <h1>IPL Player Performance Dashboard (2008–2024)</h1>
    <div class="sub">Kaggle Complete IPL Dataset &bull; Star Schema (1,095 Matches &bull; 260,920 Deliveries &bull; 741 Players)</div>
  </div>
  <div class="sub">Interactive Power BI Prototype Preview</div>
</header>

<div class="tabs">
  <button class="tab active" onclick="showTab('overview', this)">1. Overview &amp; Season Leaders</button>
  <button class="tab" onclick="showTab('cards', this)">2. Player Cards (Bat &amp; Bowl)</button>
  <button class="tab" onclick="showTab('compare', this)">3. Head-to-Head Comparison</button>
  <button class="tab" onclick="showTab('audit', this)">4. Verification &amp; Data Quality</button>
</div>

<!-- TAB 1: OVERVIEW -->
<div id="overview" class="panel active">
  <div class="slicers">
    <div class="slicer">
      <label>Season Filter</label>
      <select id="seasonSelect" onchange="renderOverview()">
        <option value="ALL">All Seasons (2008–2024)</option>
      </select>
    </div>
  </div>
  <div class="kpi-grid" id="overviewKpis"></div>
  <div class="grid-2">
    <div class="box">
      <h3>Top 10 Batters (Tie-Aware Rank)</h3>
      <table id="topBatTable"></table>
    </div>
    <div class="box">
      <h3>Top 10 Bowlers (Tie-Aware Rank)</h3>
      <table id="topBowlTable"></table>
    </div>
  </div>
</div>

<!-- TAB 2: PLAYER CARDS -->
<div id="cards" class="panel">
  <div class="slicers">
    <div class="slicer">
      <label>Select Player</label>
      <select id="cardPlayerSelect" onchange="renderPlayerCard()"></select>
    </div>
  </div>
  <div class="grid-2">
    <div class="box">
      <h3>Batting Performance Card</h3>
      <div class="kpi-grid" id="cardBatKpis"></div>
    </div>
    <div class="box">
      <h3>Bowling Performance Card</h3>
      <div class="kpi-grid" id="cardBowlKpis"></div>
    </div>
  </div>
  <div class="box" style="margin-top:16px;">
    <h3>Season-by-Season Drill-Down</h3>
    <table id="cardSeasonTable"></table>
  </div>
</div>

<!-- TAB 3: PLAYER COMPARISON -->
<div id="compare" class="panel">
  <div class="slicers">
    <div class="slicer">
      <label>Player A</label>
      <select id="compA" onchange="renderCompare()"></select>
    </div>
    <div class="slicer">
      <label>Player B</label>
      <select id="compB" onchange="renderCompare()"></select>
    </div>
  </div>
  <div class="grid-2">
    <div class="box">
      <h3>Career Batting &amp; Bowling Head-to-Head</h3>
      <table id="compTable"></table>
    </div>
    <div class="box">
      <h3>Phase Strike Rate Comparison (No Super Overs)</h3>
      <div id="phaseComp"></div>
    </div>
  </div>
</div>

<!-- TAB 4: VERIFICATION & DQ -->
<div id="audit" class="panel">
  <div class="grid-2">
    <div class="box">
      <h3>5 Sample Players Verification vs Official IPL Stats</h3>
      <table id="verifyTable"></table>
    </div>
    <div class="box">
      <h3>Data-Quality Audit Summary</h3>
      <table id="dqTable"></table>
    </div>
  </div>
</div>

<script>
const DATA = {json.dumps(payload)};

function showTab(id, btn) {{
  document.querySelectorAll('.panel').forEach(p => p.classList.remove('active'));
  document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
  document.getElementById(id).classList.add('active');
  btn.classList.add('active');
}}

function aggBatting(rows) {{
  const map = new Map();
  for (const r of rows) {{
    if (!map.has(r.player_name)) map.set(r.player_name, {{ name: r.player_name, team: r.team, inn: 0, no: 0, outs: 0, runs: 0, bf: 0, fours: 0, sixes: 0, hs: 0, fifties: 0, hundreds: 0 }});
    const a = map.get(r.player_name);
    a.team = r.team; a.inn += r.inn; a.no += r.no; a.outs += r.outs;
    a.runs += r.runs; a.bf += r.bf; a.fours += r.fours; a.sixes += r.sixes;
    a.hs = Math.max(a.hs, r.hs); a.fifties += r.fifties; a.hundreds += r.hundreds;
  }}
  return [...map.values()].map(a => ({{
    ...a,
    avg: a.outs > 0 ? +(a.runs / a.outs).toFixed(2) : null,
    sr: a.bf > 0 ? +(a.runs * 100 / a.bf).toFixed(2) : 0
  }})).sort((x, y) => y.runs - x.runs || y.sr - x.sr);
}}

function aggBowling(rows) {{
  const map = new Map();
  for (const r of rows) {{
    if (!map.has(r.player_name)) map.set(r.player_name, {{ name: r.player_name, team: r.team, inn: 0, balls: 0, rc: 0, wkts: 0, maidens: 0, dots: 0 }});
    const a = map.get(r.player_name);
    a.team = r.team; a.inn += r.inn; a.balls += r.balls; a.rc += r.rc; a.wkts += r.wkts; a.maidens += r.maidens; a.dots += r.dots;
  }}
  return [...map.values()].map(a => ({{
    ...a,
    overs: (Math.floor(a.balls / 6) + (a.balls % 6) / 10).toFixed(1),
    econ: a.balls > 0 ? +(a.rc * 6 / a.balls).toFixed(2) : 0,
    avg: a.wkts > 0 ? +(a.rc / a.wkts).toFixed(2) : null
  }})).sort((x, y) => y.wkts - x.wkts || x.econ - y.econ);
}}

function assignCompetitionRank(arr, key) {{
  let prev = null, rank = 0;
  return arr.map((item, i) => {{
    if (item[key] !== prev) rank = i + 1;
    prev = item[key];
    const tied = arr.filter(x => x[key] === item[key]).length > 1;
    return {{ ...item, rank, tied }};
  }});
}}

function renderOverview() {{
  const sVal = document.getElementById('seasonSelect').value;
  const bRows = sVal === 'ALL' ? DATA.bat_season : DATA.bat_season.filter(r => String(r.season_id) === sVal);
  const wRows = sVal === 'ALL' ? DATA.bowl_season : DATA.bowl_season.filter(r => String(r.season_id) === sVal);
  const batTop = assignCompetitionRank(aggBatting(bRows), 'runs');
  const bowlTop = assignCompetitionRank(aggBowling(wRows), 'wkts');

  const totRuns = bRows.reduce((s, r) => s + r.runs, 0);
  const totWkts = wRows.reduce((s, r) => s + r.wkts, 0);
  const orange = batTop[0] ? `${{batTop[0].name}} (${{batTop[0].runs}})` : '-';
  const purple = bowlTop[0] ? `${{bowlTop[0].name}} (${{bowlTop[0].wkts}})` : '-';

  document.getElementById('overviewKpis').innerHTML = `
    <div class="kpi"><div class="lbl">Total Batter Runs</div><div class="val">${{totRuns.toLocaleString()}}</div></div>
    <div class="kpi"><div class="lbl">Total Bowler Wickets</div><div class="val">${{totWkts.toLocaleString()}}</div></div>
    <div class="kpi"><div class="lbl">Top Run Scorer</div><div class="val" style="font-size:1.15rem">${{orange}}</div></div>
    <div class="kpi"><div class="lbl">Top Wicket Taker</div><div class="val" style="font-size:1.15rem">${{purple}}</div></div>
  `;

  document.getElementById('topBatTable').innerHTML = `
    <tr><th>Rank</th><th>Player</th><th class="num">Inn</th><th class="num">NO</th><th class="num">Runs</th><th class="num">Avg</th><th class="num">SR</th></tr>
    ${{batTop.slice(0, 10).map(r => `<tr>
      <td>#${{r.rank}} ${{r.tied ? '<span class="badge tie">TIE</span>' : ''}}</td>
      <td>${{r.name}}</td><td class="num">${{r.inn}}</td><td class="num">${{r.no}}</td>
      <td class="num"><b>${{r.runs}}</b></td><td class="num">${{r.avg ?? '-'}}</td><td class="num">${{r.sr}}</td>
    </tr>`).join('')}}
  `;

  document.getElementById('topBowlTable').innerHTML = `
    <tr><th>Rank</th><th>Player</th><th class="num">Inn</th><th class="num">Overs</th><th class="num">Wkts</th><th class="num">Econ</th><th class="num">Avg</th></tr>
    ${{bowlTop.slice(0, 10).map(r => `<tr>
      <td>#${{r.rank}} ${{r.tied ? '<span class="badge tie">TIE</span>' : ''}}</td>
      <td>${{r.name}}</td><td class="num">${{r.inn}}</td><td class="num">${{r.overs}}</td>
      <td class="num"><b>${{r.wkts}}</b></td><td class="num">${{r.econ}}</td><td class="num">${{r.avg ?? '-'}}</td>
    </tr>`).join('')}}
  `;
}}

function renderPlayerCard() {{
  const p = document.getElementById('cardPlayerSelect').value;
  const bRows = DATA.bat_season.filter(r => r.player_name === p);
  const wRows = DATA.bowl_season.filter(r => r.player_name === p);
  const b = aggBatting(bRows)[0] || {{ inn:0, no:0, runs:0, avg:'-', sr:0, hs:0, fifties:0, hundreds:0, fours:0, sixes:0 }};
  const w = aggBowling(wRows)[0] || {{ inn:0, overs:'0.0', wkts:0, econ:0, avg:'-', maidens:0 }};

  document.getElementById('cardBatKpis').innerHTML = `
    <div class="kpi"><div class="lbl">Innings (NO)</div><div class="val">${{b.inn}} (${{b.no}})</div></div>
    <div class="kpi"><div class="lbl">Runs</div><div class="val">${{b.runs.toLocaleString()}}</div></div>
    <div class="kpi"><div class="lbl">Average</div><div class="val">${{b.avg ?? '-'}}</div></div>
    <div class="kpi"><div class="lbl">Strike Rate</div><div class="val">${{b.sr}}</div></div>
    <div class="kpi"><div class="lbl">High Score</div><div class="val">${{b.hs}}</div></div>
    <div class="kpi"><div class="lbl">100s / 50s</div><div class="val">${{b.hundreds}} / ${{b.fifties}}</div></div>
  `;

  document.getElementById('cardBowlKpis').innerHTML = `
    <div class="kpi"><div class="lbl">Bowling Inn</div><div class="val">${{w.inn}}</div></div>
    <div class="kpi"><div class="lbl">Wickets</div><div class="val">${{w.wkts}}</div></div>
    <div class="kpi"><div class="lbl">Economy</div><div class="val">${{w.econ}}</div></div>
    <div class="kpi"><div class="lbl">Bowling Avg</div><div class="val">${{w.avg ?? '-'}}</div></div>
    <div class="kpi"><div class="lbl">Overs</div><div class="val">${{w.overs}}</div></div>
    <div class="kpi"><div class="lbl">Maidens</div><div class="val">${{w.maidens}}</div></div>
  `;

  const bySeason = new Map();
  for (const r of bRows) bySeason.set(r.season_id, {{ season: r.season_id, team: r.team, runs: r.runs, bf: r.bf, outs: r.outs, no: r.no, wkts: 0, rc: 0, balls: 0 }});
  for (const r of wRows) {{
    if (!bySeason.has(r.season_id)) bySeason.set(r.season_id, {{ season: r.season_id, team: r.team, runs: 0, bf: 0, outs: 0, no: 0, wkts: 0, rc: 0, balls: 0 }});
    const s = bySeason.get(r.season_id);
    s.wkts += r.wkts; s.rc += r.rc; s.balls += r.balls;
  }}
  const list = [...bySeason.values()].sort((a, b) => b.season - a.season);
  document.getElementById('cardSeasonTable').innerHTML = `
    <tr><th>Season</th><th>Team</th><th class="num">Runs</th><th class="num">NO</th><th class="num">Bat Avg</th><th class="num">Bat SR</th><th class="num">Wkts</th><th class="num">Econ</th></tr>
    ${{list.map(r => `<tr>
      <td>${{r.season}}</td><td>${{r.team}}</td><td class="num">${{r.runs}}</td><td class="num">${{r.no}}</td>
      <td class="num">${{r.outs > 0 ? (r.runs/r.outs).toFixed(2) : '-'}}</td>
      <td class="num">${{r.bf > 0 ? (r.runs*100/r.bf).toFixed(2) : '-'}}</td>
      <td class="num">${{r.wkts}}</td>
      <td class="num">${{r.balls > 0 ? (r.rc*6/r.balls).toFixed(2) : '-'}}</td>
    </tr>`).join('')}}
  `;
}}

function renderCompare() {{
  const pA = document.getElementById('compA').value;
  const pB = document.getElementById('compB').value;
  const bA = aggBatting(DATA.bat_season.filter(r => r.player_name === pA))[0] || {{ inn:0, no:0, runs:0, avg:0, sr:0, hs:0, fifties:0, hundreds:0 }};
  const bB = aggBatting(DATA.bat_season.filter(r => r.player_name === pB))[0] || {{ inn:0, no:0, runs:0, avg:0, sr:0, hs:0, fifties:0, hundreds:0 }};
  const wA = aggBowling(DATA.bowl_season.filter(r => r.player_name === pA))[0] || {{ wkts:0, econ:0 }};
  const wB = aggBowling(DATA.bowl_season.filter(r => r.player_name === pB))[0] || {{ wkts:0, econ:0 }};

  const metrics = [
    ['Innings (Not Outs)', `${{bA.inn}} (${{bA.no}})`, `${{bB.inn}} (${{bB.no}})`],
    ['Career Runs', bA.runs.toLocaleString(), bB.runs.toLocaleString()],
    ['Batting Average', bA.avg ?? '-', bB.avg ?? '-'],
    ['Strike Rate', bA.sr, bB.sr],
    ['High Score', bA.hs, bB.hs],
    ['100s / 50s', `${{bA.hundreds}} / ${{bA.fifties}}`, `${{bB.hundreds}} / ${{bB.fifties}}`],
    ['Career Wickets', wA.wkts, wB.wkts],
    ['Bowling Economy', wA.econ, wB.econ],
  ];
  document.getElementById('compTable').innerHTML = `
    <tr><th>Metric</th><th class="num">${{pA}}</th><th class="num">${{pB}}</th></tr>
    ${{metrics.map(m => `<tr><td>${{m[0]}}</td><td class="num"><b>${{m[1]}}</b></td><td class="num"><b>${{m[2]}}</b></td></tr>`).join('')}}
  `;

  const phases = ['Powerplay (1-6)', 'Middle (7-15)', 'Death (16-20)'];
  const getSR = (pname, ph) => {{
    const row = DATA.phase_career.find(x => x.player_name === pname && x.phase === ph);
    return row && row.bf > 0 ? +(row.runs * 100 / row.bf).toFixed(1) : 0;
  }};
  document.getElementById('phaseComp').innerHTML = phases.map(ph => {{
    const srA = getSR(pA, ph), srB = getSR(pB, ph);
    return `<div style="margin-bottom:14px;">
      <div style="font-size:0.85rem;font-weight:700;margin-bottom:4px;">${{ph}}</div>
      <div style="font-size:0.8rem;color:#93c5fd;">${{pA}}: SR ${{srA}}</div>
      <div class="bar-wrap"><div class="bar-fill" style="width:${{Math.min(srA/2.2, 100)}}%"></div></div>
      <div style="font-size:0.8rem;color:#6ee7b7;margin-top:4px;">${{pB}}: SR ${{srB}}</div>
      <div class="bar-wrap"><div class="bar-fill b" style="width:${{Math.min(srB/2.2, 100)}}%"></div></div>
    </div>`;
  }}).join('');
}}

function renderAudit() {{
  document.getElementById('verifyTable').innerHTML = `
    <tr><th>Player</th><th class="num">Inn</th><th class="num">NO (RH)</th><th class="num">Runs</th><th class="num">Avg</th><th class="num">SR</th><th>Status</th></tr>
    ${{DATA.verification.batters_verified.map(r => `<tr>
      <td><b>${{r.player_name}}</b></td><td class="num">${{r.innings}}</td>
      <td class="num">${{r.not_outs}} (${{r.retired_hurt}})</td><td class="num">${{r.runs}}</td>
      <td class="num">${{r.average}}</td><td class="num">${{r.strike_rate}}</td>
      <td><span class="badge ok">${{r.official_match}}</span></td>
    </tr>`).join('')}}
  `;

  const dqRows = [
    ['Raw Matches / Deliveries', `${{DATA.dq.raw_row_counts.matches}} / ${{DATA.dq.raw_row_counts.deliveries.toLocaleString()}}`],
    ['Missing Cities Imputed (Dubai/Sharjah)', DATA.dq.missing_city_imputed],
    ['Venues Canonicalized (Raw -> Clean)', `${{DATA.dq.raw_venue_count}} -> ${{DATA.dq.canonical_venue_count}}`],
    ['Super-Over Deliveries Excluded from Career', DATA.dq.super_over_deliveries],
    ['Non-Striker Run-Outs Properly Attributed', DATA.dq.non_striker_dismissals],
    ['Retired Hurt (Treated as Not-Out)', DATA.dq.retired_hurt_events],
    ['Short Non-Final Overs (<6 Legal Balls)', DATA.dq.short_non_final_overs_count],
    ['Extra-Ball Overs (>6 Legal Balls)', DATA.dq.extra_legal_ball_overs_count],
    ['Top-20 Season Batting Tied Rows', DATA.verification.top20_season_batting_ties],
    ['Top-10 Season Bowling Tied Rows', DATA.verification.top10_season_bowling_ties],
  ];
  document.getElementById('dqTable').innerHTML = `
    <tr><th>Audit Check</th><th class="num">Observed Count</th></tr>
    ${{dqRows.map(r => `<tr><td>${{r[0]}}</td><td class="num"><b>${{r[1]}}</b></td></tr>`).join('')}}
  `;
}}

// Init dropdowns
const sSel = document.getElementById('seasonSelect');
DATA.seasons.slice().reverse().forEach(s => sSel.add(new Option(`${{s.season_id}} (${{s.season_label}})`, s.season_id)));
['cardPlayerSelect', 'compA', 'compB'].forEach(id => {{
  const el = document.getElementById(id);
  DATA.featured_players.forEach(p => el.add(new Option(p, p)));
}});
document.getElementById('cardPlayerSelect').value = 'V Kohli';
document.getElementById('compA').value = 'V Kohli';
document.getElementById('compB').value = 'RG Sharma';

renderOverview();
renderPlayerCard();
renderCompare();
renderAudit();
</script>
</body>
</html>
"""
    out_file = REPORTS_DIR / "ipl_dashboard_preview.html"
    out_file.write_text(html, encoding="utf-8")
    print(f"Generated interactive HTML dashboard preview: {out_file} ({out_file.stat().st_size:,} bytes)")


if __name__ == "__main__":
    build_html_dashboard()
