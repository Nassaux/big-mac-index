"""Build docs/index.html, the public Big Mac index page (hosted on GitHub Pages).

    python scripts/build_site.py           # Plotly from CDN (what gets published)
    python scripts/build_site.py --local   # Plotly inlined, for offline preview

Run scripts/update_data.py first: it writes docs/data.json, which gets embedded here.
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CDN = '<script src="https://cdn.jsdelivr.net/npm/plotly.js-dist-min@2.35.2/plotly.min.js"></script>'


def build(local: bool = False) -> Path:
    data = (ROOT / "docs" / "data.json").read_text(encoding="utf-8")
    if local:
        import plotly
        tag = "<script>" + (Path(plotly.__file__).parent / "package_data" / "plotly.min.js").read_text() + "</script>"
    else:
        tag = CDN
    out = ROOT / "docs" / ("index.local.html" if local else "index.html")
    out.write_text(PAGE.replace("__PLOTLY__", tag).replace("__DATA__", data), encoding="utf-8")
    return out


PAGE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>How much should your Big Mac cost? The Big Mac index, explained</title>
<meta name="description" content="Which currencies are over- or undervalued, according to the price of a burger. Interactive Big Mac index, raw and GDP-adjusted.">
__PLOTLY__
<style>
  :root { --ink:#1d1d1b; --ink2:#5f5e5a; --line:#e6e2d8; --bg:#fbf8f1; --card:#fff; --mustard:#e8a317; --under:#2b6cb0; --over:#c53030; }
  * { box-sizing:border-box; }
  body { margin:0; background:var(--bg); color:var(--ink); font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif; line-height:1.45; }
  .wrap { max-width:1440px; margin:0 auto; padding:0 18px 40px; }
  /* First screen: everything interactive fits in the viewport; explanations sit below */
  .screen { height:100vh; min-height:640px; display:flex; flex-direction:column; gap:10px; padding-top:12px; }
  header { border-bottom:3px solid var(--mustard); padding-bottom:8px; display:flex; flex-wrap:wrap; align-items:baseline; gap:4px 18px; }
  .kicker { font-size:12px; letter-spacing:.08em; text-transform:uppercase; color:var(--ink2); margin:0; }
  h1 { font-size:24px; line-height:1.15; margin:0; }
  .lede { font-size:14px; color:var(--ink2); margin:0; flex-basis:100%; }
  .lede a { color:var(--ink2); }
  .controls { display:flex; flex-wrap:wrap; gap:8px 20px; align-items:flex-end; background:var(--card); border:1px solid var(--line); padding:8px 12px; }
  .controls label { display:block; font-size:11px; color:var(--ink2); margin-bottom:3px; text-transform:uppercase; letter-spacing:.05em; }
  select { font-size:14px; font-family:inherit; padding:5px 7px; border:1px solid #cfcabd; background:#fff; color:var(--ink); min-width:140px; }
  .seg { display:inline-flex; border:1px solid #cfcabd; }
  .seg button { border:0; background:#fff; padding:6px 11px; font-size:13px; font-family:inherit; cursor:pointer; color:var(--ink); }
  .seg button.on { background:var(--ink); color:#fff; }
  .hint { font-size:12px; color:var(--ink2); margin-left:auto; align-self:center; }
  .grid { flex:1; min-height:0; display:grid; grid-template-columns:1.6fr 1fr; grid-template-rows:1.15fr 1fr; gap:10px; }
  .card { background:var(--card); border:1px solid var(--line); padding:10px 12px; display:flex; flex-direction:column; min-height:0; min-width:0; }
  .card h2 { font-size:14px; margin:0 0 1px; }
  .card .sub { font-size:12px; color:var(--ink2); margin:0 0 4px; }
  .plot { flex:1; min-height:0; }
  .mapcard { grid-column:1; grid-row:1; }
  .pair { grid-column:1; grid-row:2; display:grid; grid-template-columns:1fr 1fr; gap:10px; min-height:0; }
  .side { grid-column:2; grid-row:1 / span 2; display:flex; flex-direction:column; gap:10px; min-height:0; }
  .barsbox { flex:1; min-height:0; overflow-y:auto; }
  .you { font-size:13.5px; flex:none; }
  .you h2 { font-size:16px; }
  .you .big { font-size:32px; font-weight:700; line-height:1.1; margin:4px 0 0; }
  .you .big.under { color:var(--under); } .you .big.over { color:var(--over); }
  .you p { margin:4px 0; }
  .method { font-size:14px; color:var(--ink2); margin-top:28px; display:grid; grid-template-columns:1fr 1fr; gap:16px 28px; }
  .method h3 { font-size:14px; color:var(--ink); margin:0 0 4px; }
  footer { margin-top:24px; padding-top:12px; border-top:1px solid var(--line); font-size:13px; color:var(--ink2); }
  a { color:var(--ink); }
  @media (max-width:900px), (max-height:600px) {
    .screen { height:auto; min-height:0; }
    .grid { display:flex; flex-direction:column; }
    .pair { grid-template-columns:1fr; }
    .mapcard .plot { height:340px; flex:none; } .pair .plot { height:240px; flex:none; }
    .barsbox { max-height:520px; flex:none; }
    .method { grid-template-columns:1fr; } .hint { display:none; }
  }
</style>
</head>
<body>
<div class="wrap">
 <div class="screen">
  <header>
    <p class="kicker">The Big Mac index 🍔</p>
    <h1>How much should your Big Mac cost?</h1>
    <p class="lede">If exchange rates were "fair", a Big Mac would cost the same everywhere. It doesn't, and the gap says whether a currency looks cheap or expensive. <a href="#method">How it works ↓</a></p>
  </header>

  <div class="controls">
    <div><label for="country">Your country</label><select id="country"></select></div>
    <div><label>Currency</label><div class="seg" id="base"><button data-v="USD" class="on">US dollar</button><button data-v="EUR">Euro</button></div></div>
    <div><label>Index</label><div class="seg" id="kind"><button data-v="raw" class="on">Raw</button><button data-v="adjusted">GDP-adjusted</button></div></div>
    <div><label for="date">Release</label><select id="date"></select></div>
    <div><label for="compare">Compare price with</label><select id="compare"></select></div>
    <span class="hint">Tip: click a country on the map or in the ranking</span>
  </div>

  <div class="grid">
    <div class="card mapcard"><h2 id="mapTitle"></h2><p class="sub">Blue: currency looks undervalued (cheap Big Mac). Red: overvalued.</p><div id="map" class="plot"></div></div>
    <div class="pair">
      <div class="card"><h2 id="priceTitle"></h2><p class="sub" id="priceSub"></p><div id="price" class="plot"></div></div>
      <div class="card"><h2 id="histTitle"></h2><p class="sub">Positive: overvalued; negative: undervalued.</p><div id="hist" class="plot"></div></div>
    </div>
    <div class="side">
      <div class="card you" id="you"></div>
      <div class="card" style="flex:1"><h2>Every country, ranked</h2><p class="sub" id="barsSub"></p><div class="barsbox"><div id="bars"></div></div></div>
    </div>
  </div>
 </div>

<div class="method" id="method">
    <div><h3>Raw index</h3>Converts each country's Big Mac price into the base currency at the market exchange rate and compares it with the price in the base country. A Big Mac costing 20% less than in the US suggests the currency is 20% undervalued against the dollar.</div>
    <div><h3>GDP-adjusted index</h3>Burgers are cheaper in poorer countries partly because labour costs less. This version compares each price with the price you'd expect for that country's income, using the same regression as The Economist.</div>
    <div><h3>Take it lightly</h3>One burger is not a cost-of-living survey: taxes, rents, competition and local tastes all move the price. The index is a fun lens on purchasing power, not a trading signal.</div>
    <div><h3>Data and code</h3>Prices, exchange rates and GDP from <a href="https://github.com/TheEconomist/big-mac-data">The Economist's Big Mac data</a> (MIT licence). Calculations reproduce their published index. Code, API and Tableau version: <a href="https://github.com/Nassaux/big-mac-index">github.com/Nassaux/big-mac-index</a>.</div>
  </div>
  <footer>Built by Antoine Nassaux · Data: The Economist · Not affiliated with McDonald's or The Economist.</footer>
</div>

<script>
const D = __DATA__;
const rows = D.date.map((_, i) => ({ date:D.date[i], iso:D.iso_a3[i], name:D.name[i], cur:D.currency_code[i], local:D.local_price[i], usd:D.dollar_price[i],
  USD_raw:D.USD_raw[i], EUR_raw:D.EUR_raw[i], USD_adjusted:D.USD_adjusted[i], EUR_adjusted:D.EUR_adjusted[i] }));
const dates = [...new Set(rows.map(r => r.date))].sort().reverse();
const names = {}; rows.forEach(r => names[r.iso] = r.name);
const state = { country:"ESP", base:"USD", kind:"raw", date:dates[0], compare:"BASE" };
const FONT = { family:'-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif', size:12, color:"#5f5e5a" };
const SCALE = [[0,"#1e4e8c"],[0.25,"#6f9fd8"],[0.5,"#f4f1ea"],[0.75,"#e58b7f"],[1,"#a32020"]];
const CFG = { displayModeBar:false, responsive:true };
const fmtDate = d => new Date(d + "T00:00:00").toLocaleDateString("en-GB", { month:"long", year:"numeric" });
const pct = v => (v > 0 ? "+" : "") + Math.round(v * 100) + "%";
const baseName = { USD:"US dollar", EUR:"euro" };
const baseIso = { USD:"USA", EUR:"EUZ" };
const place = r => r.iso === "USA" ? "the US" : (r.iso === "EUZ" ? "the euro area" : r.name);

const csel = document.getElementById("country");
Object.entries(names).sort((a, b) => a[1].localeCompare(b[1])).forEach(([iso, n]) => csel.add(new Option(n, iso)));
csel.value = state.country;
const dsel = document.getElementById("date");
dates.forEach(d => dsel.add(new Option(fmtDate(d), d)));
const cmp = document.getElementById("compare");
cmp.add(new Option("Base (US / euro area)", "BASE")); cmp.add(new Option("Nothing", ""));
Object.entries(names).sort((a, b) => a[1].localeCompare(b[1])).forEach(([iso, n]) => cmp.add(new Option(n, iso)));
cmp.onchange = () => { state.compare = cmp.value; render(); };
const pick = iso => { if (!names[iso]) return; state.country = iso; csel.value = iso; render(); };
csel.onchange = () => pick(csel.value);
dsel.onchange = () => { state.date = dsel.value; render(); };
document.querySelectorAll(".seg").forEach(seg => seg.querySelectorAll("button").forEach(b => b.onclick = () => {
  seg.querySelectorAll("button").forEach(x => x.classList.toggle("on", x === b));
  state[seg.id] = b.dataset.v; render();
}));

// Big Mac price in USD or EUR for one row (EUR via the euro area's exchange rate at that release)
const euz = {}; rows.forEach(r => { if (r.iso === "EUZ") euz[r.date] = r.local / r.usd; });
const priceIn = (r, cur) => cur === "USD" ? r.usd : (euz[r.date] ? r.usd * euz[r.date] : null);

function render() {
  const col = `${state.base}_${state.kind}`;
  const snap = rows.filter(r => r.date === state.date && r[col] != null);
  const label = `${state.kind === "raw" ? "Raw" : "GDP-adjusted"} index vs the ${baseName[state.base]}, ${fmtDate(state.date)}`;

  // Map (euro area aggregate has no shape: shown via member countries)
  const geo = snap.filter(r => r.iso !== "EUZ");
  document.getElementById("mapTitle").textContent = label;
  Plotly.react("map", [{ type:"choropleth", locations:geo.map(r => r.iso), z:geo.map(r => r[col] * 100), text:geo.map(r => r.name),
    colorscale:SCALE, zmid:0, zmin:-70, zmax:70, marker:{ line:{ color:"#fff", width:0.4 } },
    colorbar:{ title:{ text:"%", side:"right" }, thickness:10, len:0.7, ticksuffix:"%" },
    hovertemplate:"<b>%{text}</b><br>%{z:+.0f}% vs " + state.base + "<extra></extra>" }],
    { geo:{ showframe:false, showcoastlines:false, projection:{ type:"natural earth" }, bgcolor:"rgba(0,0,0,0)", landcolor:"#e9e5dc", showland:true, lataxis:{ range:[-58, 85] } },
      margin:{ l:0, r:0, t:0, b:0 }, paper_bgcolor:"rgba(0,0,0,0)", font:FONT }, CFG);

  // Ranked bars
  const sorted = [...snap].sort((a, b) => a[col] - b[col]);
  document.getElementById("barsSub").textContent = `${sorted.length} countries · ${label}`;
  Plotly.react("bars", [{ type:"bar", orientation:"h", y:sorted.map(r => r.name), x:sorted.map(r => r[col] * 100),
    marker:{ color:sorted.map(r => r.iso === state.country ? "#e8a317" : (r[col] < 0 ? "#6f9fd8" : "#e58b7f")) },
    hovertemplate:"%{y}: %{x:+.0f}%<extra></extra>" }],
    { margin:{ l:120, r:10, t:6, b:30 }, font:FONT, paper_bgcolor:"rgba(0,0,0,0)", plot_bgcolor:"rgba(0,0,0,0)", bargap:0.25,
      xaxis:{ ticksuffix:"%", zeroline:true, zerolinecolor:"#5f5e5a", gridcolor:"#eee9de" }, yaxis:{ automargin:true, tickfont:{ size:10.5 }, dtick:1 }, height: sorted.length * 15 + 40 }, CFG);
  bindClicks();

  // Your country
  const you = rows.find(r => r.iso === state.country && r.date === state.date);
  const box = document.getElementById("you");
  if (!you) { box.innerHTML = `<h2>${names[state.country]}</h2><p>No Big Mac price for this release. Try another date.</p>`; }
  else {
    const v = you[col], b = rows.find(r => r.iso === baseIso[state.base] && r.date === state.date);
    const sym = state.base === "USD" ? "$" : "€";
    const basePrice = state.base === "USD" ? b.usd : b.local;
    const priceInBase = state.base === "USD" ? you.usd : you.usd * (b.local / b.usd);
    if (state.country === baseIso[state.base]) {
      box.innerHTML = `<h2>${you.name}</h2><p>This is the base. A Big Mac costs <b>${sym}${basePrice.toFixed(2)}</b>; every other country is compared with this price.</p>`;
    } else if (v != null && you.cur === state.base) {
      const cls = Math.abs(v) < 0.05 ? "" : (v < 0 ? "under" : "over");
      box.innerHTML = `<h2>${you.name}</h2>
        <p>A Big Mac costs <b>${sym}${you.local.toFixed(2)}</b>, against ${sym}${basePrice.toFixed(2)} on average in the ${b.name.toLowerCase()}.</p>
        <div class="big ${cls}">${Math.abs(v) < 0.05 ? "≈ 0%" : pct(v)}</div>
        <p>${you.name} uses the ${baseName[state.base]} too, so this compares burger prices, not currencies: a Big Mac is <b>${Math.abs(v) < 0.05 ? "about the same price as" : (v < 0 ? "cheaper than" : "dearer than")}</b> the euro-area average${state.kind === "adjusted" ? ", once income levels are taken into account" : ""}. Switch to the US dollar to see the euro itself.</p>`;
    } else if (v == null) {
      box.innerHTML = `<h2>${you.name}</h2><p>A Big Mac costs <b>${you.local.toLocaleString("en")} ${you.cur}</b> (${sym}${priceInBase.toFixed(2)}). No GDP-adjusted value for this country: switch to the raw index.</p>`;
    } else {
      const word = Math.abs(v) < 0.05 ? "about fairly valued" : (v < 0 ? "undervalued" : "overvalued");
      const cls = Math.abs(v) < 0.05 ? "" : (v < 0 ? "under" : "over");
      const fair = you.local / basePrice;  // exchange rate that would equalise burger prices
      box.innerHTML = `<h2>${you.name}</h2>
        <p>A Big Mac costs <b>${you.local.toLocaleString("en")} ${you.cur}</b>, or <b>${sym}${priceInBase.toFixed(2)}</b> at today's exchange rate, against ${sym}${basePrice.toFixed(2)} in ${place(b)}.</p>
        <div class="big ${cls}">${Math.abs(v) < 0.05 ? "≈ 0%" : pct(v)}</div>
        <p>The burger says the ${you.cur} is <b>${word}</b> against the ${baseName[state.base]}${state.kind === "adjusted" ? ", once income levels are taken into account" : ""}.</p>
        ${state.kind === "raw" && you.cur !== state.base ? `<p class="sub">For a Big Mac to cost the same as in ${place(b)}, the exchange rate would be ${fair.toFixed(fair > 100 ? 0 : 2)} ${you.cur} per ${state.base}.</p>` : ""}`;
    }
  }

  // Price over time, in the chosen currency
  const sym = state.base === "USD" ? "$" : "€";
  const series = iso => rows.filter(r => r.iso === iso).sort((a, b) => a.date < b.date ? -1 : 1)
    .map(r => ({ d:r.date, p:priceIn(r, state.base) })).filter(o => o.p != null);
  const cIso = state.compare === "BASE" ? baseIso[state.base] : state.compare;
  const traces = [];
  if (cIso && cIso !== state.country) {
    const c = series(cIso);
    traces.push({ type:"scatter", mode:"lines", name:names[cIso], x:c.map(o => o.d), y:c.map(o => o.p), line:{ color:"#9a968c", width:1.6, dash:"dot" },
      hovertemplate:`${names[cIso]}<br>%{x|%b %Y}: ${sym}%{y:.2f}<extra></extra>` });
  }
  const mine = series(state.country);
  traces.push({ type:"scatter", mode:"lines+markers", name:names[state.country], x:mine.map(o => o.d), y:mine.map(o => o.p), line:{ color:"#e8a317", width:2.4 }, marker:{ size:4, color:"#e8a317" },
    hovertemplate:`${names[state.country]}<br>%{x|%b %Y}: ${sym}%{y:.2f}<extra></extra>` });
  const sel = mine.find(o => o.d === state.date);
  if (sel) traces.push({ type:"scatter", mode:"markers", x:[sel.d], y:[sel.p], marker:{ color:"#e8a317", size:10, line:{ color:"#1d1d1b", width:1 } }, hoverinfo:"skip", showlegend:false });
  document.getElementById("priceTitle").textContent = `Big Mac price in ${names[state.country]}, in ${state.base === "USD" ? "US dollars" : "euros"}`;
  document.getElementById("priceSub").textContent = `At each release's exchange rate${cIso && cIso !== state.country ? ` · dotted: ${names[cIso]}` : ""}.`;
  Plotly.react("price", traces,
    { margin:{ l:40, r:10, t:6, b:28 }, font:FONT, showlegend:false, paper_bgcolor:"rgba(0,0,0,0)", plot_bgcolor:"rgba(0,0,0,0)",
      yaxis:{ tickprefix:sym, rangemode:"tozero", gridcolor:"#eee9de" }, xaxis:{ gridcolor:"#eee9de" } }, CFG);

  // History for the country
  const h = rows.filter(r => r.iso === state.country && r[col] != null).sort((a, b) => a.date < b.date ? -1 : 1);
  document.getElementById("histTitle").textContent = `${names[state.country]} over time (${state.kind === "raw" ? "raw" : "GDP-adjusted"} vs ${state.base})`;
  Plotly.react("hist", [
    { type:"scatter", mode:"lines", x:h.map(r => r.date), y:h.map(r => r[col] * 100), line:{ color:"#1d1d1b", width:2 }, fill:"tozeroy", fillcolor:"rgba(232,163,23,0.15)", hovertemplate:"%{x|%b %Y}: %{y:+.0f}%<extra></extra>" },
    { type:"scatter", mode:"markers", x:[state.date], y:[(h.find(r => r.date === state.date) || {})[col] * 100], marker:{ color:"#e8a317", size:10, line:{ color:"#1d1d1b", width:1 } }, hoverinfo:"skip" }],
    { margin:{ l:46, r:10, t:6, b:30 }, font:FONT, showlegend:false, paper_bgcolor:"rgba(0,0,0,0)", plot_bgcolor:"rgba(0,0,0,0)",
      yaxis:{ ticksuffix:"%", zeroline:true, zerolinecolor:"#5f5e5a", gridcolor:"#eee9de" }, xaxis:{ gridcolor:"#eee9de" } }, CFG);
}
let bound = false;
function bindClicks() {
  if (bound) return; bound = true;
  document.getElementById("map").on("plotly_click", e => pick(e.points[0].location));
  const byName = {}; Object.entries(names).forEach(([iso, n]) => byName[n] = iso);
  document.getElementById("bars").on("plotly_click", e => pick(byName[e.points[0].y]));
}
render();
</script>
</body>
</html>
"""

if __name__ == "__main__":
    print(build(local="--local" in sys.argv))
