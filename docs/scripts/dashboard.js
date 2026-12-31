(function () {
  const THEME_KEY = "lc-theme";
  const PALETTE_KEY = "lc-palette";
  const SIDEBAR_KEY = "lc-sidebar-collapsed";

  const $ = id => document.getElementById(id);

  function seasonalDefaultPalette() {
    const now = new Date();
    const m = now.getMonth() + 1;
    const d = now.getDate();
    if (m === 12 && d >= 1 && d <= 30) return "christmas";
    if ((m === 12 && d === 31) || (m === 1 && d >= 1 && d <= 7)) return "newyear";
    return "default";
  }

  // Restore saved theme & palette (or automatic seasonal default) immediately
  const savedTheme = localStorage.getItem(THEME_KEY) || "dark";
  const savedPalette = localStorage.getItem(PALETTE_KEY) || seasonalDefaultPalette();
  document.documentElement.setAttribute("data-theme", savedTheme);
  document.documentElement.setAttribute("data-palette", savedPalette);

  function syncThemeControls() {
    const theme = document.documentElement.getAttribute("data-theme") || "dark";
    const pal = document.documentElement.getAttribute("data-palette") || seasonalDefaultPalette();
    const btn = document.getElementById("themeBtn");
    if (btn) btn.textContent = theme === "dark" ? "Light Mode" : "Dark Mode";
    const sel = document.getElementById("paletteSel");
    if (sel) sel.value = pal;
  }

  function wireSidebar() {
    const shell = document.getElementById("appShell");
    const mobileBtn = document.getElementById("mobileMenuBtn");
    const backdrop = document.getElementById("sidebarBackdrop");
    function closeDrawer() {
      if (shell) shell.classList.remove("drawer-open");
    }
    if (mobileBtn && shell) {
      mobileBtn.addEventListener("click", () => shell.classList.toggle("drawer-open"));
    }
    if (backdrop) backdrop.addEventListener("click", closeDrawer);
  }

let snowCanvas = null;
let sctx = null;
let flakes = [], snowRaf = null;
function initSnowEl() {
  if (!snowCanvas) {
    snowCanvas = document.getElementById("snowCanvas");
    sctx = snowCanvas ? snowCanvas.getContext("2d") : null;
  }
}
function resizeSnow() {
  initSnowEl();
  if (!snowCanvas) return;
  snowCanvas.width = window.innerWidth;
  snowCanvas.height = window.innerHeight;
}
function initFlakes() {
  if (!snowCanvas) return;
  const n = Math.min(85, Math.floor(window.innerWidth / 16));
  flakes = Array.from({ length: n }, () => ({
    x: Math.random() * snowCanvas.width,
    y: Math.random() * snowCanvas.height,
    r: 1.2 + Math.random() * 2.6,
    vy: 0.55 + Math.random() * 1.15,
    vx: (Math.random() - 0.5) * 0.45,
    a: 0.35 + Math.random() * 0.5,
  }));
}
function tickSnow() {
  if (!snowCanvas || !sctx) return;
  sctx.clearRect(0, 0, snowCanvas.width, snowCanvas.height);
  const light = document.documentElement.getAttribute("data-theme") === "light";
  const rgb = light ? "180,200,230" : "255,255,255";
  for (const f of flakes) {
    f.y += f.vy;
    f.x += f.vx + Math.sin(f.y * 0.015) * 0.25;
    if (f.y > snowCanvas.height + 6) { f.y = -6; f.x = Math.random() * snowCanvas.width; }
    if (f.x < -6) f.x = snowCanvas.width + 6;
    if (f.x > snowCanvas.width + 6) f.x = -6;
    sctx.fillStyle = `rgba(${rgb},${f.a})`;
    sctx.beginPath();
    sctx.arc(f.x, f.y, f.r, 0, Math.PI * 2);
    sctx.fill();
  }
  snowRaf = requestAnimationFrame(tickSnow);
}
let sparkles = [];
function initSparkles() {
  if (!snowCanvas) return;
  const n = Math.min(56, Math.floor((window.innerWidth * window.innerHeight) / 28000));
  sparkles = Array.from({ length: n }, () => ({
    x: Math.random() * snowCanvas.width,
    y: Math.random() * snowCanvas.height,
    size: 3 + Math.random() * 6,
    phase: Math.random() * Math.PI * 2,
    speed: 0.015 + Math.random() * 0.032,
    silver: Math.random() > 0.42,
  }));
}
function drawFourPointStar(ctx, x, y, r, color, alpha) {
  ctx.save();
  ctx.translate(x, y);
  ctx.globalAlpha = alpha;
  ctx.fillStyle = color;
  ctx.beginPath();
  const inner = r * 0.22;
  for (let i = 0; i < 8; i++) {
    const ang = (i * Math.PI) / 4;
    const rad = i % 2 === 0 ? r : inner;
    const px = Math.cos(ang) * rad;
    const py = Math.sin(ang) * rad;
    if (i === 0) ctx.moveTo(px, py);
    else ctx.lineTo(px, py);
  }
  ctx.closePath();
  ctx.fill();
  ctx.restore();
}
function tickSparkles() {
  if (!snowCanvas || !sctx) return;
  sctx.clearRect(0, 0, snowCanvas.width, snowCanvas.height);
  const light = document.documentElement.getAttribute("data-theme") === "light";
  const silverCol = light ? "#64748b" : "#e2e8f0";
  const blueCol = light ? "#2563eb" : "#93c5fd";
  for (const sp of sparkles) {
    sp.phase += sp.speed;
    // Sharp gentle wink curve: stays dim most of the time, sparkles bright briefly
    const wave = Math.max(0, Math.sin(sp.phase));
    const alpha = Math.pow(wave, 2.6) * (light ? 0.55 : 0.85);
    if (alpha < 0.03) continue;
    const col = sp.silver ? silverCol : blueCol;
    const r = sp.size * (0.65 + 0.55 * wave);
    drawFourPointStar(sctx, sp.x, sp.y, r, col, alpha);
  }
  snowRaf = requestAnimationFrame(tickSparkles);
}
function syncSnow() {
  initSnowEl();
  if (!snowCanvas || !sctx) return;
  const pal = document.documentElement.getAttribute("data-palette");
  const mode = pal === "christmas" ? "snow" : (pal === "newyear" ? "sparkle" : "off");
  if (snowRaf) {
    cancelAnimationFrame(snowRaf);
    snowRaf = null;
  }
  sctx.clearRect(0, 0, snowCanvas.width, snowCanvas.height);
  snowCanvas.style.display = mode === "off" ? "none" : "block";
  if (mode === "snow") {
    resizeSnow();
    if (!flakes.length) initFlakes();
    tickSnow();
  } else if (mode === "sparkle") {
    resizeSnow();
    if (!sparkles.length) initSparkles();
    tickSparkles();
  }
}
window.addEventListener("resize", () => {
  resizeSnow();
  if (flakes.length) initFlakes();
  if (sparkles.length) initSparkles();
});



  function wireGlobalChrome() {
    syncThemeControls();
    wireSidebar();
    syncSnow();
    const themeBtn = document.getElementById("themeBtn");
    if (themeBtn) {
      themeBtn.addEventListener("click", () => {
        const next = document.documentElement.getAttribute("data-theme") === "dark" ? "light" : "dark";
        document.documentElement.setAttribute("data-theme", next);
        localStorage.setItem(THEME_KEY, next);
        syncThemeControls();
      });
    }
    const paletteSel = document.getElementById("paletteSel");
    if (paletteSel) {
      paletteSel.addEventListener("change", (e) => {
        document.documentElement.setAttribute("data-palette", e.target.value);
        localStorage.setItem(PALETTE_KEY, e.target.value);
        syncSnow();
      });
    }
  }

  async function boot() {
    wireGlobalChrome();
    const page = document.body.dataset.page || "static";
    if (page === "static") return;

    const resp = await fetch("/data/dashboard.json");
    const payload = await resp.json();
    const DATA = payload.DATA;
    const ROSTER = payload.ROSTER;
    const ROSTER_8GB = payload.ROSTER_8GB;
    const V2_DATA = payload.V2_DATA;
    const MODEL_CARDS = payload.MODEL_CARDS;
    const VISION = payload.VISION;

const RT_META = {
  loom:   { label: "Loom",   color: "var(--loom)" },
  rocm:   { label: "ROCm",   color: "var(--rocm)" },
  vulkan: { label: "Vulkan", color: "var(--vulkan)" },
};
const KV_META = {
  fp16: { label: "FP16", color: "var(--accent)" },
  q8_0: { label: "q8_0", color: "var(--q8)" },
  q4_0: { label: "q4_0", color: "var(--q4)" },
};
const UNIT = { code: "tok/s", essay: "tok/s", pp1k: "tok/s", ttft_code: "ms", ttft_essay: "ms", ttft_1k: "ms", load: "s" };
const LOWER = new Set(["load", "ttft_code", "ttft_essay", "ttft_1k"]);
const fmt = (v, m) => v == null ? "—" : (m === "load" ? v.toFixed(2) : (m === "pp1k" ? Math.round(v).toLocaleString() : v.toFixed(1)));
const esc = s => String(s).replace(/[&<>"]/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
const $ = id => document.getElementById(id);

const tip = $("tip");
function showTip(ev, html) {
  tip.innerHTML = html;
  tip.style.display = "block";
  const tw = tip.offsetWidth || 260, th = tip.offsetHeight || 110;
  const x = ev.clientX + 14 + tw > window.innerWidth - 8 ? Math.max(8, ev.clientX - tw - 14) : ev.clientX + 14;
  const y = ev.clientY + 14 + th > window.innerHeight - 8 ? Math.max(8, ev.clientY - th - 14) : ev.clientY + 14;
  tip.style.left = x + "px";
  tip.style.top = y + "px";
}
const hideTip = () => { tip.style.display = "none"; };
function modelCardTip(id, extraHtml = "") {
  const c = MODEL_CARDS[id];
  if (!c) return extraHtml;
  const card = `<div class="mc-head"><span class="mc-name">${esc(c.name)}</span><span class="mc-quant">${esc(c.quant)}</span></div>` +
    `<div class="mc-grid">` +
    `<span class="mc-k">Lab</span><span class="mc-v">${esc(c.lab)}</span>` +
    `<span class="mc-k">Family</span><span class="mc-v">${esc(c.family)}</span>` +
    `<span class="mc-k">Params</span><span class="mc-v">${esc(c.params)}</span>` +
    `<span class="mc-k">On Disk</span><span class="mc-v">${Number(c.disk).toFixed(2)} GB</span>` +
    `</div>`;
  return extraHtml ? card + `<div class="mc-sep">${extraHtml}</div>` : card;
}
function wireTips() {
  document.querySelectorAll(".hit").forEach(el => {
    el.addEventListener("mousemove", ev => showTip(ev, el.getAttribute("data-tip")));
    el.addEventListener("mouseleave", hideTip);
  });
}

// Per-GPU state
const gpuState = {};
for (const [k, g] of Object.entries(DATA)) {
  gpuState[k] = {
    metric: "code",
    scX: "ttft_code",
    scY: "code",
    tableGroup: "all",
    openDrawer: "perf",
    subTab: "speed",
    tblModel: "__all__",
    tblRuntime: "__all__",
    tblKv: "__all__",
    sortKey: "code",
    sortDir: -1,
    runtimes: new Set(g.runtimes),
    quants: new Set(g.kvQuants),
    models: new Set(g.rows.map(r => r.id)),
  };
}
const AXIS_OPTS = [
  ["weights", "Weights (GB)"],
  ["code", "Code Decode (tok/s)"],
  ["essay", "Essay Decode (tok/s)"],
  ["pp1k", "1K Prefill (tok/s)"],
  ["ttft_code", "Code TTFT (ms)"],
  ["load", "Cold Load (s)"],
  ["eff", "Efficiency (tok/s/W)"],
  ["vram", "Memory (GiB)"],
];
const axisUnit = k => k === "weights" ? "GB" : k === "eff" ? "tok/s/W" : k === "vram" ? "GiB" : (UNIT[k] || "");
const axisFmt = (v, k) => v == null ? "—" : (k === "weights" || k === "load" || k === "eff" ? v.toFixed(2) : (k === "pp1k" ? Math.round(v).toLocaleString() : v.toFixed(1)));

function bestEntryForModel(row, runtimes, kvQuants, metric) {
  const lower = LOWER.has(metric);
  let best = null;
  for (const rt of runtimes) {
    for (const q of kvQuants) {
      const e = row.runs[rt]?.[q];
      if (!e || e[metric] == null) continue;
      if (!best || (lower ? e[metric] < best.v : e[metric] > best.v)) {
        best = { v: e[metric], rt, q, eff: e.eff, w: e.w };
      }
    }
  }
  return best;
}

function bestInGpuMetric(gk, metric) {
  const g = DATA[gk];
  const lower = LOWER.has(metric);
  let best = null;
  for (const r of g.rows) {
    const b = bestEntryForModel(r, g.runtimes, g.kvQuants, metric);
    if (b && (!best || (lower ? b.v < best.v : b.v > best.v))) {
      best = { ...b, name: r.name };
    }
  }
  return best;
}

function renderOverview() {
  const m = $("ovMetric").value;
  const scale = $("ovScale").value;
  const lower = LOWER.has(m);

  // Winner KPI strip
  const gMeta = [
    ["rx9070", "var(--rx)"],
    ["rx9060", "var(--rx9060)"],
    ["igpu780m", "var(--i780)"],
    ["legion", "var(--z1)"],
  ];
  // Collect union of all models across all 4 GPUs, and identify models tested on ALL 4 GPUs
  const map = new Map();
  for (const [gk] of gMeta) {
    for (const r of DATA[gk].rows) {
      if (!map.has(r.name)) map.set(r.name, { id: r.id, name: r.name, weights: r.weights, quant: r.quant, gpus: {} });
      map.get(r.name).gpus[gk] = bestEntryForModel(r, DATA[gk].runtimes, DATA[gk].kvQuants, m);
    }
  }
  const common4 = [...map.values()].filter(r => gMeta.every(([gk]) => r.gpus[gk] != null));
  const bestCommon = (gk) => {
    let best = null;
    for (const r of common4) {
      const b = r.gpus[gk];
      if (!b) continue;
      if (!best || (lower ? b.v < best.v : b.v > best.v)) {
        best = { name: r.name, v: b.v, rt: b.rt, kv: b.q };
      }
    }
    return best;
  };
  $("ovKpis").innerHTML = gMeta.map(([gk]) => {
    const b = bestCommon(gk);
    return `<div class="kpi">
      <div class="k-label">Best Shared · ${esc(DATA[gk].short)}</div>
      <div class="k-val">${b ? fmt(b.v, m) + " " + UNIT[m] : "—"}</div>
      <div class="k-sub">${b ? `${esc(b.name)} · ${RT_META[b.rt].label}${b.kv && b.kv !== "fp16" ? " ("+b.kv+")" : ""}` : "—"}</div>
    </div>`;
  }).join("");

  const rows = [...map.values()].sort((a, b) => {
    const va = a.gpus.rx9070?.v ?? a.gpus.rx9060?.v ?? a.gpus.legion?.v ?? a.gpus.igpu780m?.v ?? (lower ? 1e9 : -1);
    const vb = b.gpus.rx9070?.v ?? b.gpus.rx9060?.v ?? b.gpus.legion?.v ?? b.gpus.igpu780m?.v ?? (lower ? 1e9 : -1);
    return lower ? (va - vb) : (vb - va);
  });

  const allVals = rows.flatMap(r => gMeta.map(([gk]) => r.gpus[gk]?.v || 0));
  const maxV = Math.max(...allVals, 1) * 1.12;
  const minLog = m === "load" ? 0.5 : (m === "ttft_code" ? 10 : 2);
  const W = 1320, left = 230, right = 95, top = 12, rowH = 46;
  const H = top + rows.length * rowH + 14, inner = W - left - right;
  const sx = v => {
    if (scale === "log") {
      const lv = Math.log10(Math.max(v, minLog));
      return left + ((lv - Math.log10(minLog)) / (Math.log10(Math.max(maxV, minLog * 2)) - Math.log10(minLog))) * inner;
    }
    return left + (v / maxV) * inner;
  };

  let svg = `<svg viewBox="0 0 ${W} ${H}" width="100%" style="display:block">`;
  rows.forEach((r, idx) => {
    const y = top + idx * rowH;
    svg += `<line x1="${left}" y1="${y + rowH - 2}" x2="${W - right}" y2="${y + rowH - 2}" stroke="var(--border)" stroke-opacity="0.4"/>`;
    const useCard = !!MODEL_CARDS[r.id];
    svg += `<text${useCard ? ` class="hit" data-tip="${esc(modelCardTip(r.id))}"` : ""} x="${left - 10}" y="${y + 20}" text-anchor="end" fill="var(--text)" font-size="12" font-weight="700">${esc(r.name)}</text>`;
    svg += `<text x="${left - 10}" y="${y + 34}" text-anchor="end" fill="var(--muted)" font-size="10">${r.weights.toFixed(2)} GB · ${esc(r.quant)}</text>`;
    gMeta.forEach(([gk, color], gi) => {
      const b = r.gpus[gk];
      if (!b) return;
      const by = y + 6 + gi * 12;
      const w = Math.max(3, sx(b.v) - left);
      const ovTip = useCard
        ? modelCardTip(r.id, `${esc(DATA[gk].short)} (${RT_META[b.rt].label}${b.q !== "fp16" ? " "+b.q : ""}): <b>${fmt(b.v, m)} ${UNIT[m]}</b>`)
        : `<b>${esc(r.name)}</b><br/>${esc(DATA[gk].short)} (${RT_META[b.rt].label}${b.q !== "fp16" ? " "+b.q : ""}): <b>${fmt(b.v, m)} ${UNIT[m]}</b>`;
      svg += `<rect class="hit" data-tip="${esc(ovTip)}" x="${left}" y="${by}" width="${w.toFixed(1)}" height="9" rx="2.5" fill="${color}"/>`;
      svg += `<text x="${(left + w + 5).toFixed(1)}" y="${by + 8}" fill="var(--muted)" font-size="9">${fmt(b.v, m)}</text>`;
    });
  });
  svg += `</svg>`;
  $("ovChart").innerHTML = svg;

  // Overview Scatter: Code Decode (Y) vs Code TTFT (X), Dot size = Model weight (GB)
  const ovScEl = $("ovScatter");
  if (ovScEl) {
    const scPts = [];
    for (const [gk, color] of gMeta) {
      for (const r of DATA[gk].rows) {
        const bCode = bestEntryForModel(r, DATA[gk].runtimes, DATA[gk].kvQuants, "code");
        if (!bCode) continue;
        const e = r.runs[bCode.rt]?.[bCode.q];
        if (!e || e.code == null || e.ttft_code == null) continue;
        scPts.push({
          id: r.id, name: r.name, gpu: DATA[gk].short, rt: RT_META[bCode.rt].label,
          q: bCode.q, x: e.ttft_code, y: e.code, w: r.weights, color,
        });
      }
    }
    const SW = 1120, SH = 320, sl = 62, sr = 28, stp = 18, sb = 44;
    const xs = scPts.map(p => p.x), ys = scPts.map(p => p.y), ws = scPts.map(p => p.w);
    const minX = xs.length ? Math.max(10, Math.min(...xs) * 0.85) : 10;
    const maxX = xs.length ? Math.max(...xs) * 1.15 : 1000;
    const minY = 0;
    const maxY = ys.length ? Math.max(...ys) * 1.12 : 100;
    const minW = ws.length ? Math.min(...ws) : 4;
    const maxW = ws.length ? Math.max(...ws) : 14;
    const lx = x => Math.log10(Math.max(x, 1));
    const px = x => sl + ((lx(x) - lx(minX)) / Math.max(lx(maxX) - lx(minX), 1e-6)) * (SW - sl - sr);
    const py = y => SH - sb - ((y - minY) / Math.max(maxY - minY, 1e-6)) * (SH - stp - sb);
    const pr = w => {
      if (w == null || maxW - minW < 1e-6) return 7;
      return 4.8 + ((Math.sqrt(w) - Math.sqrt(minW)) / (Math.sqrt(maxW) - Math.sqrt(minW))) * 7.5;
    };
    let scSvg = `<svg viewBox="0 0 ${SW} ${SH}" width="100%" style="display:block">`;
    for (let i = 0; i <= 4; i++) {
      const yv = minY + ((maxY - minY) * i) / 4;
      const yy = py(yv);
      scSvg += `<line x1="${sl}" y1="${yy.toFixed(1)}" x2="${SW - sr}" y2="${yy.toFixed(1)}" stroke="var(--border)" stroke-opacity="0.45"/>`;
      scSvg += `<text x="${sl - 8}" y="${(yy + 4).toFixed(1)}" text-anchor="end" fill="var(--muted)" font-size="10">${Math.round(yv)}</text>`;
    }
    const xTicks = [20, 40, 80, 150, 300, 600, 1200, 2400].filter(v => v >= minX * 0.9 && v <= maxX * 1.1);
    for (const xv of xTicks) {
      const xx = px(xv);
      if (xx < sl || xx > SW - sr) continue;
      scSvg += `<line x1="${xx.toFixed(1)}" y1="${stp}" x2="${xx.toFixed(1)}" y2="${SH - sb}" stroke="var(--border)" stroke-opacity="0.3"/>`;
      scSvg += `<text x="${xx.toFixed(1)}" y="${SH - sb + 16}" text-anchor="middle" fill="var(--muted)" font-size="10">${xv} ms</text>`;
    }
    scSvg += `<text x="${(sl + SW - sr) / 2}" y="${SH - 8}" text-anchor="middle" fill="var(--muted)" font-size="11" font-weight="700">Code TTFT (ms, log scale — lower / left is faster)</text>`;
    scSvg += `<text x="16" y="${(stp + SH - sb) / 2}" transform="rotate(-90 16 ${(stp + SH - sb) / 2})" text-anchor="middle" fill="var(--muted)" font-size="11" font-weight="700">Code Decode (tok/s)</text>`;
    for (const p of scPts) {
      const cx = px(p.x), cy = py(p.y), rad = pr(p.w);
      const useCard = !!MODEL_CARDS[p.id];
      const extra = `${esc(p.gpu)} · ${esc(p.rt)}${p.q !== "fp16" ? " (" + esc(p.q) + ")" : ""}<br/>Code TTFT: <b>${p.x.toFixed(1)} ms</b><br/>Code Decode: <b>${p.y.toFixed(1)} tok/s</b><br/>Weights: <b>${p.w.toFixed(2)} GB</b>`;
      const rawTip = useCard ? modelCardTip(p.id, extra) : `<b>${esc(p.name)}</b><br/>${extra}`;
      scSvg += `<circle class="hit" data-tip="${esc(rawTip)}" cx="${cx.toFixed(1)}" cy="${cy.toFixed(1)}" r="${rad.toFixed(1)}" fill="${p.color}" fill-opacity="0.86" stroke="var(--bg)" stroke-width="1.3"/>`;
    }
    scSvg += `</svg>`;
    ovScEl.innerHTML = scSvg;
  }

  const renderRosterCard = c => {
    const title = c.hf
      ? `<a class="roster-link" href="${esc(c.hf)}" target="_blank" rel="noopener">${esc(c.name)}<span class="roster-hf-ext" title="Open on Hugging Face">↗</span></a>`
      : esc(c.name);
    return `
    <div class="roster-card">
      <div class="roster-head">
        <h3>${title}</h3>
        <span class="roster-meta">${esc(c.quant)} · ${c.weights.toFixed(2)} GB · ${esc(c.arch)}</span>
      </div>
      <div class="roster-cols">
        <ul class="roster-list">
          ${c.specs.map(s => `<li>${esc(s)}</li>`).join("")}
        </ul>
        <ul class="roster-list">
          ${c.why.map(w => `<li>${esc(w)}</li>`).join("")}
        </ul>
      </div>
    </div>
  `;
  };
  $("rosterGrid").innerHTML = ROSTER.map(renderRosterCard).join("");
  $("rosterGrid8gb").innerHTML = ROSTER_8GB.map(renderRosterCard).join("");
  wireTips();
}

function renderGpuPanel(gk) {
  const g = DATA[gk];
  const st = gpuState[gk];
  const m = st.metric;
  const lower = LOWER.has(m);
  const panel = $("panel-" + gk);

  const activeSeries = [];
  for (const rt of g.runtimes) {
    if (!st.runtimes.has(rt)) continue;
    for (const q of g.kvQuants) {
      if (!st.quants.has(q)) continue;
      if (rt === "loom" && q !== "fp16") continue;
      activeSeries.push({
        rt, q, key: `${rt}_${q}`,
        label: q === "fp16" ? RT_META[rt].label : `${RT_META[rt].label} (${q})`,
        color: q === "fp16" ? RT_META[rt].color : KV_META[q].color,
      });
    }
  }
  const activeRows = g.rows.filter(r => st.models.has(r.id));

  // Breakout Winner Boxes (4 callouts: Code, Essay, 1K Prefill, Lowest TTFT)
  const kpiDefs = [
    ["code", "Fastest Code Decode"],
    ["essay", "Fastest Essay Decode"],
    ["pp1k", "Peak 1K Prefill"],
    ["ttft_code", "Lowest Code TTFT"],
  ];
  const kpisHtml = kpiDefs.map(([km, label]) => {
    const kl = LOWER.has(km);
    let best = null;
    for (const r of activeRows) for (const s of activeSeries) {
      const v = r.runs[s.rt]?.[s.q]?.[km];
      if (v != null && (!best || (kl ? v < best.v : v > best.v))) best = { v, name: r.name, sLabel: s.label };
    }
    return `<div class="kpi">
      <div class="k-label">${label}</div>
      <div class="k-val">${best ? fmt(best.v, km) + " " + UNIT[km] : "—"}</div>
      <div class="k-sub">${best ? `${esc(best.name)} · ${esc(best.sLabel)}` : "—"}</div>
    </div>`;
  }).join("");

  // Main Grouped Bar Chart
  const barSorted = [...activeRows].sort((a, b) => {
    const score = r => {
      const vs = activeSeries.map(s => r.runs[s.rt]?.[s.q]?.[m]).filter(v => v != null);
      if (!vs.length) return lower ? 1e9 : -1;
      return lower ? Math.min(...vs) : Math.max(...vs);
    };
    return lower ? (score(a) - score(b)) : (score(b) - score(a));
  });
  const maxV = Math.max(...barSorted.flatMap(r => activeSeries.map(s => r.runs[s.rt]?.[s.q]?.[m] || 0)), 1) * 1.14;
  const barH = activeSeries.length > 4 ? 7.5 : 10.5, gap = 2.5;
  const rowH = Math.max(42, activeSeries.length * (barH + gap) + 16);
  const W = 760, left = 195, right = 60, top = 12;
  const H = top + Math.max(barSorted.length, 1) * rowH + 12, inner = W - left - right;
  const sx = v => left + (v / maxV) * inner;
  let barSvg = `<svg viewBox="0 0 ${W} ${H}" width="100%" style="display:block">`;
  if (!barSorted.length || !activeSeries.length) {
    barSvg += `<text x="${W/2}" y="34" text-anchor="middle" fill="var(--muted)" font-size="13">Select at least one model, runtime, and quant.</text>`;
  } else {
    barSorted.forEach((r, idx) => {
      const y = top + idx * rowH;
      const useCard = !!MODEL_CARDS[r.id];
      barSvg += `<line x1="${left}" y1="${y + rowH - 2}" x2="${W - right}" y2="${y + rowH - 2}" stroke="var(--border)" stroke-opacity="0.4"/>`;
      barSvg += `<text${useCard ? ` class="hit" data-tip="${esc(modelCardTip(r.id))}"` : ""} x="${left - 8}" y="${y + rowH/2 - 1}" text-anchor="end" fill="var(--text)" font-size="11.5" font-weight="700">${esc(r.name)}</text>`;
      barSvg += `<text x="${left - 8}" y="${y + rowH/2 + 12}" text-anchor="end" fill="var(--muted)" font-size="9.5">${r.weights.toFixed(2)} GB</text>`;
      activeSeries.forEach((s, si) => {
        const e = r.runs[s.rt]?.[s.q];
        const v = e ? e[m] : null;
        if (v == null) return;
        const by = y + 6 + si * (barH + gap);
        const w = Math.max(3, sx(v) - left);
        const effStr = e.eff && m === "code" ? `<br/>Efficiency: ${e.eff.toFixed(2)} tok/s/W (${e.w} W)` : "";
        const rawTip = useCard
          ? modelCardTip(r.id, `${esc(s.label)}: <b>${fmt(v, m)} ${UNIT[m]}</b>${effStr}`)
          : `<b>${esc(r.name)}</b><br/>${esc(s.label)}: <b>${fmt(v, m)} ${UNIT[m]}</b>${effStr}`;
        barSvg += `<rect class="hit" data-tip="${esc(rawTip)}" x="${left}" y="${by}" width="${w.toFixed(1)}" height="${barH}" rx="2" fill="${s.color}"/>`;
        barSvg += `<text x="${(left + w + 4).toFixed(1)}" y="${by + barH - 1}" fill="var(--muted)" font-size="9">${fmt(v, m)}</text>`;
      });
    });
  }
  barSvg += `</svg>`;

  // Scatter Plot: selectable X and Y axes (original full-featured style with point labels + grid)
  const scX = st.scX, scY = st.scY;
  const SW = 600, SH = 380, sl = 64, sr = 26, stp = 24, sb = 46;
  const pts = [];
  for (const r of activeRows) for (const s of activeSeries) {
    const e = r.runs[s.rt]?.[s.q];
    if (!e) continue;
    const xv = scX === "weights" ? r.weights : e[scX];
    const yv = scY === "weights" ? r.weights : e[scY];
    if (xv != null && yv != null) {
      pts.push({ id: r.id, x: xv, y: yv, w: r.weights, name: r.name, label: s.label, color: s.color });
    }
  }
  const ws = pts.map(p => p.w).filter(w => w != null);
  const minW = ws.length ? Math.min(...ws) : 4;
  const maxW = ws.length ? Math.max(...ws) : 14;
  const pr = w => {
    if (w == null) return 6.5;
    if (maxW - minW < 1e-6) return 7.5;
    const t = (Math.sqrt(w) - Math.sqrt(minW)) / (Math.sqrt(maxW) - Math.sqrt(minW));
    return 4.8 + t * 7.2;
  };
  const xs = pts.map(p => p.x), ys = pts.map(p => p.y);
  const minX = xs.length ? Math.max(0, Math.min(...xs) * 0.88) : 0;
  const maxX = xs.length ? Math.max(...xs) * 1.12 : 10;
  const minY = ys.length ? Math.max(0, Math.min(...ys) * 0.88) : 0;
  const maxY = ys.length ? Math.max(...ys) * 1.14 : 10;
  const px = x => sl + ((x - minX) / Math.max(maxX - minX, 1e-6)) * (SW - sl - sr);
  const py = y => SH - sb - ((y - minY) / Math.max(maxY - minY, 1e-6)) * (SH - stp - sb);
  let scSvg = `<svg viewBox="0 0 ${SW} ${SH}" width="100%" style="display:block">`;
  for (let i = 0; i <= 4; i++) {
    const yv = minY + ((maxY - minY) * i) / 4;
    const yy = py(yv);
    scSvg += `<line x1="${sl}" y1="${yy.toFixed(1)}" x2="${SW - sr}" y2="${yy.toFixed(1)}" stroke="var(--border)" stroke-opacity="0.45"/>`;
    scSvg += `<text x="${sl - 7}" y="${(yy + 4).toFixed(1)}" text-anchor="end" fill="var(--muted)" font-size="10">${axisFmt(yv, scY)}</text>`;
    const xv = minX + ((maxX - minX) * i) / 4;
    const xx = px(xv);
    scSvg += `<line x1="${xx.toFixed(1)}" y1="${stp}" x2="${xx.toFixed(1)}" y2="${SH - sb}" stroke="var(--border)" stroke-opacity="0.3"/>`;
    scSvg += `<text x="${xx.toFixed(1)}" y="${SH - sb + 15}" text-anchor="middle" fill="var(--muted)" font-size="10">${axisFmt(xv, scX)}</text>`;
  }
  const xLabel = (AXIS_OPTS.find(o => o[0] === scX) || [scX, scX])[1];
  const yLabel = (AXIS_OPTS.find(o => o[0] === scY) || [scY, scY])[1];
  scSvg += `<text x="${(sl + SW - sr) / 2}" y="${SH - 8}" text-anchor="middle" fill="var(--muted)" font-size="11" font-weight="700">${esc(xLabel)}</text>`;
  scSvg += `<text x="15" y="${(stp + SH - sb) / 2}" transform="rotate(-90 15 ${(stp + SH - sb) / 2})" text-anchor="middle" fill="var(--muted)" font-size="11" font-weight="700">${esc(yLabel)}</text>`;
  if (!pts.length) {
    scSvg += `<text x="${SW / 2}" y="${SH / 2}" text-anchor="middle" fill="var(--muted)" font-size="12">No data for this axis pair on ${esc(g.short)}.</text>`;
  } else {
    pts.forEach(p => {
      const cx = px(p.x), cy = py(p.y);
      const rad = pr(p.w);
      const useCard = !!MODEL_CARDS[p.id];
      const wLine = p.w != null ? `<br/>Weights: <b>${p.w.toFixed(2)} GB</b>` : "";
      const rawTip = useCard
        ? modelCardTip(p.id, `${esc(p.label)}<br/>${esc(xLabel)}: <b>${axisFmt(p.x, scX)} ${axisUnit(scX)}</b><br/>${esc(yLabel)}: <b>${axisFmt(p.y, scY)} ${axisUnit(scY)}</b>${wLine}`)
        : `<b>${esc(p.name)}</b><br/>${esc(p.label)}<br/>${esc(xLabel)}: <b>${axisFmt(p.x, scX)} ${axisUnit(scX)}</b><br/>${esc(yLabel)}: <b>${axisFmt(p.y, scY)} ${axisUnit(scY)}</b>${wLine}`;
      scSvg += `<circle class="hit" data-tip="${esc(rawTip)}" cx="${cx.toFixed(1)}" cy="${cy.toFixed(1)}" r="${rad.toFixed(1)}" fill="${p.color}" fill-opacity="0.86" stroke="var(--bg)" stroke-width="1.3"/>`;
      if (pts.length <= 18) {
        scSvg += `<text x="${(cx + rad + 3).toFixed(1)}" y="${(cy + 3).toFixed(1)}" fill="var(--muted)" font-size="9">${esc(p.name.split(" ")[0])}</text>`;
      }
    });
  }
  scSvg += `</svg>`;

  // Detailed Sortable Table with dedicated Model, Runtime & KV Quant filters
  const tg = st.tableGroup;
  const colsByGroup = {
    all:     [["load","Load (s)"],["code","Code (t/s)"],["essay","Essay (t/s)"],["pp1k","1K pp"],["ttft_code","TTFT (ms)"],["eff","t/s/W"]],
    speed:   [["code","Code (t/s)"],["essay","Essay (t/s)"],["pp1k","1K pp"],["pp2k","2K pp"],["pp8k","8K pp"]],
    latency: [["load","Load (s)"],["ttft_code","Code TTFT (ms)"],["ttft_essay","Essay TTFT (ms)"],["ttft_1k","1K TTFT (ms)"],["warm8k","Warm 8K (ms)"]],
    eff:     [["w","Watts"],["eff","tok/s/W"],["vram","Mem (GiB)"],["n4","N=4 Agg"]],
  };
  const cols = colsByGroup[tg] || colsByGroup.all;
  const flatRows = [];
  for (const r of g.rows) {
    if (st.tblModel !== "__all__" && r.id !== st.tblModel) continue;
    for (const rt of g.runtimes) {
      if (st.tblRuntime !== "__all__" && rt !== st.tblRuntime) continue;
      for (const q of g.kvQuants) {
        if (rt === "loom" && q !== "fp16") continue;
        if (st.tblKv !== "__all__" && q !== st.tblKv) continue;
        const e = r.runs[rt]?.[q];
        if (!e) continue;
        const sLabel = q === "fp16" ? RT_META[rt].label : `${RT_META[rt].label} (${q})`;
        const color = q === "fp16" ? RT_META[rt].color : KV_META[q].color;
        flatRows.push({ id: r.id, name: r.name, quant: r.quant, weights: r.weights, sLabel, color, e });
      }
    }
  }
  const sk = st.sortKey, sd = st.sortDir;
  flatRows.sort((a, b) => {
    if (sk === "name") return sd * a.name.localeCompare(b.name);
    if (sk === "weights") return sd * (a.weights - b.weights);
    const va = a.e[sk], vb = b.e[sk];
    if (va == null && vb == null) return 0;
    if (va == null) return 1;
    if (vb == null) return -1;
    return sd * (va - vb);
  });
  const arrow = k => sk === k ? (sd > 0 ? " ▲" : " ▼") : "";

  const kvRowHtml = g.kvQuants.length > 1 ? `
    <div class="filter-row">
      <span class="filter-label">KV Quant</span>
      ${g.kvQuants.map(q => `<button class="chip ${st.quants.has(q) ? "on" : ""}" data-gk="${gk}" data-kv="${q}" type="button"><span class="dot" style="background:${KV_META[q].color}"></span>${KV_META[q].label}</button>`).join("")}
    </div>` : "";

  const renderUsabilitySplash = (rows) => {
    const items = rows.map(r => {
      const v2 = (V2_DATA || {})[r.id] || {};
      const u = v2.usability;
      if (!u) return null;
      const jt = u.json_tool_passed != null ? u.json_tool_passed : (u.json_tool ? parseInt(String(u.json_tool).split("/")[0], 10) : 0);
      const ife = u.ifeval_passed != null ? u.ifeval_passed : (u.ifeval ? parseInt(String(u.ifeval).split("/")[0], 10) : 0);
      const tot = u.passed != null ? u.passed : (jt + ife);
      let bestCode = 0;
      for (const rt of g.runtimes) {
        for (const q of g.kvQuants) {
          const e = ((r.runs[rt] || {})[q]);
          if (e && e.code != null && e.code > bestCode) bestCode = e.code;
        }
      }
      const short = r.name.replace("IBM ", "").replace(" Instruct", "").replace(" Thinking", "").replace(" MTP", "");
      return { id: r.id, name: r.name, short, gb: r.weights, jt, ife, tot, code: bestCode };
    }).filter(Boolean).sort((a, b) => (b.tot - a.tot) || (b.code - a.code));

    // Left: Vertical stacked bars with generous headroom above 18 so labels never touch the legend
    const bwSvg = 460, bhSvg = 320, bp = { l: 34, r: 10, t: 50, b: 74 };
    const bpw = bwSvg - bp.l - bp.r, bph = bhSvg - bp.t - bp.b;
    const step = bpw / Math.max(items.length, 1);
    const barW = step * 0.62;
    const by = v => bp.t + (1 - v / 18) * bph;
    let bsvg = `<svg viewBox="0 0 ${bwSvg} ${bhSvg}" style="width:100%;height:auto;display:block">`;
    bsvg += `<rect x="${bp.l}" y="6" width="10" height="10" rx="2" fill="var(--vulkan)"/><text x="${bp.l+15}" y="15" font-size="11" fill="var(--muted)">JSON / Tools (8)</text>`;
    bsvg += `<rect x="${bp.l+125}" y="6" width="10" height="10" rx="2" fill="var(--loom)"/><text x="${bp.l+140}" y="15" font-size="11" fill="var(--muted)">IFEval (10)</text>`;
    for (const t of [0, 6, 12, 18]) {
      const y = by(t);
      bsvg += `<line x1="${bp.l}" y1="${y}" x2="${bwSvg-bp.r}" y2="${y}" stroke="var(--border)" stroke-width="1" stroke-dasharray="${t===0?"":"2,2"}"/>`;
      bsvg += `<text x="${bp.l-6}" y="${y+4}" font-size="11" text-anchor="end" fill="var(--muted)">${t}</text>`;
    }
    items.forEach((m, i) => {
      const cx = bp.l + i * step + step / 2, x = cx - barW / 2;
      const jtH = (m.jt / 18) * bph, ifH = (m.ife / 18) * bph;
      const yJt = bp.t + bph - jtH, yIf = yJt - ifH;
      const useCard = !!MODEL_CARDS[m.id];
      const jtTip = useCard ? modelCardTip(m.id, `JSON / Tools: <b>${m.jt}/8</b> · Total: <b>${m.tot}/18</b>`) : `<b>${esc(m.name)}</b><br/>JSON / Tools: <b>${m.jt}/8</b>`;
      const ifTip = useCard ? modelCardTip(m.id, `IFEval: <b>${m.ife}/10</b> · Total: <b>${m.tot}/18</b>`) : `<b>${esc(m.name)}</b><br/>IFEval: <b>${m.ife}/10</b>`;
      bsvg += `<rect class="hit" data-tip="${esc(jtTip)}" x="${x}" y="${yJt}" width="${barW}" height="${jtH}" rx="2" fill="var(--vulkan)"/>`;
      bsvg += `<rect class="hit" data-tip="${esc(ifTip)}" x="${x}" y="${yIf}" width="${barW}" height="${ifH}" rx="2" fill="var(--loom)"/>`;
      const tc = m.tot === 18 ? "var(--loom)" : m.tot >= 15 ? "var(--text)" : "var(--q8)";
      bsvg += `<text x="${cx}" y="${yIf-6}" font-size="11" font-weight="700" text-anchor="middle" fill="${tc}">${m.tot}</text>`;
      bsvg += `<text${useCard ? ` class="hit" data-tip="${esc(modelCardTip(m.id, `Score: <b>${m.tot}/18</b> (${m.jt}/8 JSON/Tools, ${m.ife}/10 IFEval)`))}"` : ""} x="${cx}" y="${bhSvg-bp.b+12}" font-size="10.5" text-anchor="end" fill="var(--muted)" transform="rotate(-38 ${cx} ${bhSvg-bp.b+12})">${esc(m.short)}</text>`;
    });
    bsvg += `</svg>`;

    // Right: Speed vs. Usability Pareto scatter (log-distance Y scale from 18 to spread the top cluster & shrink the gap to 10)
    const sw = 460, sh = 320, sp = { l: 38, r: 22, t: 32, b: 44 };
    const spw = sw - sp.l - sp.r, sph = sh - sp.t - sp.b;
    const maxC = Math.max(100, ...items.map(m => m.code)) * 1.1;
    const minU = Math.min(10, ...items.map(m => m.tot));
    const maxLog = Math.log1p(18 - minU);
    const sx = c => sp.l + (c / maxC) * spw;
    const sy = u => sp.t + (Math.log1p(Math.max(0, 18 - u)) / Math.max(maxLog, 0.01)) * sph;
    let ssvg = `<svg viewBox="0 0 ${sw} ${sh}" style="width:100%;height:auto;display:block">`;
    for (const yv of [18, 17, 16, 15, 13, 10]) {
      if (yv < minU) continue;
      const y = sy(yv);
      ssvg += `<line x1="${sp.l}" y1="${y}" x2="${sw-sp.r}" y2="${y}" stroke="var(--border)" stroke-width="1" stroke-dasharray="${yv===18?"":"2,2"}"/>`;
      ssvg += `<text x="${sp.l-6}" y="${y+4}" font-size="11" text-anchor="end" fill="var(--muted)">${yv}</text>`;
    }
    const xStep = maxC > 220 ? 100 : 50;
    for (let xv = 0; xv <= maxC; xv += xStep) {
      const x = sx(xv);
      ssvg += `<line x1="${x}" y1="${sp.t}" x2="${x}" y2="${sh-sp.b}" stroke="var(--border)" stroke-width="1"/>`;
      ssvg += `<text x="${x}" y="${sh-sp.b+15}" font-size="11" text-anchor="middle" fill="var(--muted)">${xv}</text>`;
    }
    ssvg += `<text x="${sp.l+spw/2}" y="${sh-6}" font-size="11" text-anchor="middle" fill="var(--muted)">Best Code Decode (tok/s) · log Y (18−score) · size = GB</text>`;
    // Compute Pareto frontier (non-dominated in speed & usability)
    const bySpd = [...items].sort((a, b) => b.code - a.code);
    const frontier = [];
    let bestU = -1;
    for (const pt of bySpd) {
      if (pt.tot > bestU) { frontier.push(pt); bestU = pt.tot; }
    }
    frontier.reverse();
    if (frontier.length) {
      const pts = [[0, frontier[0].tot], ...frontier.map(p => [p.code, p.tot])].map(([c, u]) => `${sx(c).toFixed(1)},${sy(u).toFixed(1)}`).join(" ");
      ssvg += `<polyline points="${pts}" fill="none" stroke="var(--loom)" stroke-width="1.6" stroke-dasharray="4,3" opacity="0.75"/>`;
    }
    const labelMap = {
      "Gemma 4 E4B": [0, -12, "middle"],
      "Gemma 4 12B": [10, -10, "start"],
      "Qwen3.5 9B": [10, 14, "start"],
      "Gemma 4 E2B": [-8, -10, "end"],
      "Granite-4.0-H-Tiny": [0, 19, "middle"],
      "Mellum2.1": [0, 20, "middle"],
      "Qwen3.5 4B": [-10, -8, "end"],
      "Qwen3 8B": [10, 15, "start"],
      "LFM2 8B-A1B": [-8, 17, "end"],
      "Qwen2.5-Coder 7B": [12, 4, "start"],
    };
    items.forEach((m, i) => {
      const x = sx(m.code), y = sy(m.tot);
      const r = 4.5 + Math.max(0, m.gb - 3) * 1.1;
      const fill = m.tot === 18 ? "var(--loom)" : m.tot >= 15 ? "var(--vulkan)" : "var(--q8)";
      const [dx, dy, anch] = labelMap[m.short] || [0, (i % 2 === 0 ? -r - 4 : r + 11), m.code > maxC * 0.78 ? "end" : m.code < maxC * 0.22 ? "start" : "middle"];
      const useCard = !!MODEL_CARDS[m.id];
      const ptTip = useCard
        ? modelCardTip(m.id, `Usability: <b>${m.tot}/18</b> (${m.jt}/8 JSON, ${m.ife}/10 IFEval)<br/>Best Code: <b>${m.code.toFixed(1)} tok/s</b>`)
        : `<b>${esc(m.name)}</b><br/>Usability: <b>${m.tot}/18</b><br/>Best Code: <b>${m.code.toFixed(1)} tok/s</b>`;
      ssvg += `<circle class="hit" data-tip="${esc(ptTip)}" cx="${x}" cy="${y}" r="${r.toFixed(1)}" fill="${fill}" fill-opacity="0.85" stroke="var(--bg)" stroke-width="1.4"/>`;
      ssvg += `<text x="${x+dx}" y="${y+dy}" font-size="10.5" text-anchor="${anch}" fill="var(--text)">${esc(m.short)}</text>`;
    });
    ssvg += `</svg>`;
    return { bsvg, ssvg };
  };

  const perfTableCard = `
    <div class="card">
      <div class="card-head">
        <h2>Detailed Results Table — Click Any Header to Sort</h2>
        <div class="controls">
          <label>Model
            <select data-tm-gk="${gk}">
              <option value="__all__" ${st.tblModel==="__all__"?"selected":""}>All Models (${g.rows.length})</option>
              ${g.rows.map(r => `<option value="${r.id}" ${st.tblModel===r.id?"selected":""}>${esc(r.name)}</option>`).join("")}
            </select>
          </label>
          <label>Runtime
            <select data-tr-gk="${gk}">
              <option value="__all__" ${st.tblRuntime==="__all__"?"selected":""}>All Runtimes</option>
              ${g.runtimes.map(rt => `<option value="${rt}" ${st.tblRuntime===rt?"selected":""}>${RT_META[rt].label}</option>`).join("")}
            </select>
          </label>
          ${g.kvQuants.length > 1 ? `<label>KV Quant
            <select data-tkv-gk="${gk}">
              <option value="__all__" ${st.tblKv==="__all__"?"selected":""}>All KV</option>
              ${g.kvQuants.map(q => `<option value="${q}" ${st.tblKv===q?"selected":""}>${KV_META[q].label}</option>`).join("")}
            </select>
          </label>` : ""}
          <label>Columns
            <select data-tg-gk="${gk}">
              <option value="all" ${tg==="all"?"selected":""}>All Key Metrics</option>
              <option value="speed" ${tg==="speed"?"selected":""}>Speed &amp; Prefill</option>
              <option value="latency" ${tg==="latency"?"selected":""}>Load &amp; TTFT</option>
              <option value="eff" ${tg==="eff"?"selected":""}>Efficiency &amp; Memory</option>
            </select>
          </label>
        </div>
      </div>
      <div style="overflow-x:auto">
        <table>
          <thead>
            <tr>
              <th class="left sortable" data-sort="name">Model${arrow("name")}</th>
              <th class="left">Runtime</th>
              <th class="sortable" data-sort="weights">Weights${arrow("weights")}</th>
              ${cols.map(([ck, cl]) => `<th class="sortable" data-sort="${ck}">${cl}${arrow(ck)}</th>`).join("")}
            </tr>
          </thead>
          <tbody>
            ${flatRows.map(fr => {
              const useCard = !!MODEL_CARDS[fr.id];
              const mCell = useCard
                ? `<td class="left hit" data-tip="${esc(modelCardTip(fr.id))}"><strong class="mc-trigger">${esc(fr.name)}</strong> <span style="color:var(--muted);font-size:10.5px">${esc(fr.quant)}</span></td>`
                : `<td class="left"><strong>${esc(fr.name)}</strong> <span style="color:var(--muted);font-size:10.5px">${esc(fr.quant)}</span></td>`;
              return `<tr>
              ${mCell}
              <td class="left"><span class="dot" style="background:${fr.color}"></span> ${esc(fr.sLabel)}</td>
              <td>${fr.weights.toFixed(2)} GB</td>
              ${cols.map(([ck]) => {
                const v = fr.e[ck];
                if (v == null) return `<td><span style="color:var(--muted)">—</span></td>`;
                if (ck === "load" || ck === "eff") return `<td>${v.toFixed(2)}</td>`;
                if (ck === "w" || ck === "vram") return `<td>${v.toFixed(1)}</td>`;
                if (ck === "pp1k" || ck === "pp2k" || ck === "pp8k") return `<td>${Math.round(v).toLocaleString()}</td>`;
                return `<td>${v.toFixed(1)}</td>`;
              }).join("")}
            </tr>`;
            }).join("")}
          </tbody>
        </table>
      </div>
    </div>`;

  const usabilityTableBody = `
    <div style="overflow-x:auto">
      <table>
        <thead>
          <tr>
            <th class="left">Model</th>
            <th>Usability</th>
            <th>JSON / Tools</th>
            <th>IFEval</th>
            <th>Think Leaks</th>
            <th>NIAH Recall</th>
            <th>Max NIAH Ctx</th>
            <th class="left notes-col">Notes / Failed Cases</th>
          </tr>
        </thead>
        <tbody>
          ${g.rows.map(r => {
            const v2 = (V2_DATA || {})[r.id] || {};
            const u = v2.usability;
            const n = v2.niah;
            const uBadge = u ? `<span class="${u.passed===u.total?"pill-pass":"pill-warn"}">${u.passed}/${u.total}</span>` : `<span class="pill-muted">—</span>`;
            const nBadge = n ? `<span class="${n.passed===n.total?"pill-pass":"pill-warn"}">${n.passed}/${n.total}</span>` : `<span class="pill-muted">—</span>`;
            const jt = u && u.json_tool ? esc(u.json_tool) : `<span style="color:var(--muted)">—</span>`;
            const ie = u && u.ifeval ? esc(u.ifeval) : `<span style="color:var(--muted)">—</span>`;
            const tl = u && u.think_leaks != null ? `<span class="${u.think_leaks===0?"pill-pass":"pill-warn"}">${u.think_leaks}</span>` : `<span style="color:var(--muted)">—</span>`;
            const mctx = n && n.max_ctx ? `${Math.round(n.max_ctx/1024)}K` : `<span style="color:var(--muted)">—</span>`;
            const notes = u ? (u.failed && u.failed.length ? `Failed: ${esc(u.failed.join(", "))}` : "All passed") : "—";
            const useCard = !!MODEL_CARDS[r.id];
            const mCell = useCard
              ? `<td class="left hit" data-tip="${esc(modelCardTip(r.id))}"><strong class="mc-trigger">${esc(r.name)}</strong> <span style="color:var(--muted);font-size:10.5px">${esc(r.quant)}</span></td>`
              : `<td class="left"><strong>${esc(r.name)}</strong> <span style="color:var(--muted);font-size:10.5px">${esc(r.quant)}</span></td>`;
            return `<tr>
              ${mCell}
              <td>${uBadge}</td>
              <td>${jt}</td>
              <td>${ie}</td>
              <td>${tl}</td>
              <td>${nBadge}</td>
              <td>${mctx}</td>
              <td class="left notes-col" style="color:var(--muted);font-size:11.5px">${notes}</td>
            </tr>`;
          }).join("")}
        </tbody>
      </table>
    </div>`;

  const speedCard = `
    <div class="card">
      <div class="card-head">
        <div>
          <h2>${esc(g.label)}</h2>
          <div style="font-size:12px;color:var(--muted);margin-top:2px">${esc(g.subtitle)}</div>
        </div>
        <div class="controls">
          <label>Chart Metric
            <select data-metric-gk="${gk}">
              <option value="code" ${m==="code"?"selected":""}>Code Decode (tok/s)</option>
              <option value="essay" ${m==="essay"?"selected":""}>Essay Decode (tok/s)</option>
              <option value="pp1k" ${m==="pp1k"?"selected":""}>1K Prefill (tok/s)</option>
              <option value="ttft_code" ${m==="ttft_code"?"selected":""}>Code TTFT (ms)</option>
              <option value="load" ${m==="load"?"selected":""}>Cold Load (s)</option>
            </select>
          </label>
        </div>
      </div>
      <div class="filter-bar">
        <div class="filter-row">
          <span class="filter-label">Runtimes</span>
          ${g.runtimes.map(rt => `<button class="chip ${st.runtimes.has(rt) ? "on" : ""}" data-gk="${gk}" data-rt="${rt}" type="button"><span class="dot" style="background:${RT_META[rt].color}"></span>${RT_META[rt].label}</button>`).join("")}
        </div>
        ${kvRowHtml}
        <div class="filter-row">
          <span class="filter-label">Models</span>
          ${g.rows.map(r => `<button class="chip ${st.models.has(r.id) ? "on" : ""}" data-gk="${gk}" data-mid="${r.id}" type="button">${esc(r.name)}</button>`).join("")}
          <button class="chip-mini" data-gk="${gk}" data-mall="1" type="button">All</button>
          <button class="chip-mini" data-gk="${gk}" data-mall="0" type="button">None</button>
        </div>
      </div>
      <div class="grid-2">
        <div>${barSvg}</div>
        <div style="background:var(--card-2);border:1px solid var(--border);border-radius:10px;padding:12px">
          <div style="display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:6px;margin-bottom:8px">
            <span style="font-size:12px;font-weight:700;color:var(--text)">Scatter Explorer</span>
            <div class="controls">
              <label>X
                <select data-scx-gk="${gk}">
                  ${AXIS_OPTS.map(([ak, al]) => `<option value="${ak}" ${scX===ak?"selected":""}>${al}</option>`).join("")}
                </select>
              </label>
              <label>Y
                <select data-scy-gk="${gk}">
                  ${AXIS_OPTS.map(([ak, al]) => `<option value="${ak}" ${scY===ak?"selected":""}>${al}</option>`).join("")}
                </select>
              </label>
            </div>
          </div>
          ${scSvg}
        </div>
      </div>
    </div>`;

  const us = renderUsabilitySplash(g.rows);
  const usabilityView = `
    <div class="card">
      <div class="card-head">
        <div>
          <h2>${esc(g.label)} — Usability Index</h2>
          <div style="font-size:12px;color:var(--muted);margin-top:2px">18-case deterministic v2 suite (8 JSON/Tools + 10 IFEval) vs. best code decode speed</div>
        </div>
      </div>
      <div class="grid-2">
        <div style="background:var(--card-2);border:1px solid var(--border);border-radius:10px;padding:12px">
          <div style="font-size:12px;font-weight:700;color:var(--text);margin-bottom:6px">Score Breakdown (Vertical Stacked / 18)</div>
          ${us.bsvg}
        </div>
        <div style="background:var(--card-2);border:1px solid var(--border);border-radius:10px;padding:12px">
          <div style="font-size:12px;font-weight:700;color:var(--text);margin-bottom:6px">Speed vs. Usability (Pareto Frontier)</div>
          ${us.ssvg}
        </div>
      </div>
    </div>
    <div class="card">
      <div class="card-head">
        <h2>v2 Usability, JSON/Tool Calling, IFEval &amp; NIAH Recall</h2>
      </div>
      ${usabilityTableBody}
    </div>`;
  panel.innerHTML = `
    <div class="kpis">${kpisHtml}</div>
    <div class="subtabs">
      <button class="subtab ${st.subTab==="speed"?"active":""}" type="button" data-subtab="speed">Speed &amp; Feeds</button>
      <button class="subtab ${st.subTab==="usability"?"active":""}" type="button" data-subtab="usability">Usability</button>
    </div>
    ${st.subTab === "usability" ? usabilityView : (speedCard + perfTableCard)}
  `;

  const bind = (sel, ev, fn) => { const el = panel.querySelector(sel); if (el) el.addEventListener(ev, fn); };
  bind(`[data-metric-gk="${gk}"]`, "change", e => { st.metric = e.target.value; renderGpuPanel(gk); });
  bind(`[data-scx-gk="${gk}"]`, "change", e => { st.scX = e.target.value; renderGpuPanel(gk); });
  bind(`[data-scy-gk="${gk}"]`, "change", e => { st.scY = e.target.value; renderGpuPanel(gk); });
  bind(`[data-tm-gk="${gk}"]`, "change", e => { st.tblModel = e.target.value; renderGpuPanel(gk); });
  bind(`[data-tr-gk="${gk}"]`, "change", e => { st.tblRuntime = e.target.value; renderGpuPanel(gk); });
  bind(`[data-tkv-gk="${gk}"]`, "change", e => { st.tblKv = e.target.value; renderGpuPanel(gk); });
  bind(`[data-tg-gk="${gk}"]`, "change", e => { st.tableGroup = e.target.value; renderGpuPanel(gk); });
  panel.querySelectorAll("[data-subtab]").forEach(btn => btn.addEventListener("click", () => {
    st.subTab = btn.dataset.subtab;
    renderGpuPanel(gk);
  }));
  panel.querySelectorAll("[data-rt]").forEach(b => b.addEventListener("click", () => {
    st.runtimes.has(b.dataset.rt) ? st.runtimes.delete(b.dataset.rt) : st.runtimes.add(b.dataset.rt); renderGpuPanel(gk);
  }));
  panel.querySelectorAll("[data-kv]").forEach(b => b.addEventListener("click", () => {
    st.quants.has(b.dataset.kv) ? st.quants.delete(b.dataset.kv) : st.quants.add(b.dataset.kv); renderGpuPanel(gk);
  }));
  panel.querySelectorAll("[data-mid]").forEach(b => b.addEventListener("click", () => {
    st.models.has(b.dataset.mid) ? st.models.delete(b.dataset.mid) : st.models.add(b.dataset.mid); renderGpuPanel(gk);
  }));
  panel.querySelectorAll("[data-mall]").forEach(b => b.addEventListener("click", () => {
    st.models = b.dataset.mall === "1" ? new Set(g.rows.map(r => r.id)) : new Set(); renderGpuPanel(gk);
  }));
  panel.querySelectorAll("th[data-sort]").forEach(th => th.addEventListener("click", () => {
    const k = th.dataset.sort;
    if (st.sortKey === k) st.sortDir *= -1;
    else { st.sortKey = k; st.sortDir = (k === "name" || LOWER.has(k)) ? 1 : -1; }
    renderGpuPanel(gk);
  }));
  panel.querySelectorAll("[data-drawer]").forEach(btn => btn.addEventListener("click", () => {
    const d = btn.dataset.drawer;
    st.openDrawer = st.openDrawer === d ? null : d;
    renderGpuPanel(gk);
  }));
  wireTips();
}

const TAB_COPY = {
  overview: {
    cols: [
      { title: "Hardware", items: ["RX 9070 XT (16 GB) & RX 9060 XT (8 GB)", "Radeon 780M iGPU (DDR5)", "Legion Go Z1E (12.5 GB GTT)"] },
      { title: "Runtimes", items: ["HRX Loom v0.3.0 (@rdna4/@rdna3)", "llama.cpp ROCm b12973", "llama.cpp Vulkan RADV b12973"] },
      { title: "Tests", items: ["Cold load & essay/code tok/s", "1K–8K prefill & TTFT", "KV quant (FP16/q8/q4) & watts"] },
    ],
    surprise: `<strong>New experiment:</strong> First native <code>amdgpu</code> text embedding bundles for <strong>EmbeddingGemma-2</strong> on stock HRX Loom <code>v0.3.0</code> — hitting <strong>31.8×</strong> (BF16, <strong>31.0K tok/s</strong>) and <strong>34.6×</strong> (Q8_0, <strong>28.6K tok/s</strong>) faster than <code>llama-server</code> ROCm on 4-row batches with <strong>&gt;0.99985 cosine parity</strong>! <a href="/experiments/embedding-gemma/" style="color:var(--accent);font-weight:700;text-decoration:none;white-space:nowrap;">See EmbeddingGemma-2 →</a>`,
  },
  rx9060: {
    cols: [
      { title: "Hardware", items: ["RX 9060 XT (gfx1200, Navi 44)", "7.95 GiB GDDR6 VRAM (izanami.local)", "CachyOS Linux · 8K ctx"] },
      { title: "Runtimes", items: ["HRX Loom v0.3.0 (@rdna4)", "ROCm b12973 (TheRock 10.2)", "llama.cpp Vulkan RADV (Vulkan0)"] },
      { title: "Tests", items: ["Cold load, essay & code decode", "1K prompt prefill & TTFT", "Live card1 watts & VRAM/GTT"] },
    ],
    surprise: `<strong>Gemma 4 E2B MTP</strong> hit <strong>288.6 tok/s code (3.15 tok/s/W)</strong> on HRX Loom (<strong>2.67× faster</strong> than ROCm's 108.2), while ROCm topped 1K prefill at <strong>12,079 tok/s</strong>!`,
  },
  rx9070: {
    cols: [
      { title: "Hardware", items: ["RX 9070 XT (gfx1201, 64 CUs)", "15.92 GiB GDDR6 VRAM", "CachyOS Linux · Lemonade 2026.51.5"] },
      { title: "Runtimes", items: ["HRX Loom v0.3.0 (@rdna4)", "ROCm b12973 (TheRock 10.2)", "Vulkan RADV b12973"] },
      { title: "Tests", items: ["Cold load, essay & code decode", "1K/2K/8K prefill & N=4 batching", "Warm 8K cache, watts, NIAH & 18-pt"] },
    ],
    surprise: `On <strong>Qwen3-Coder-REAP-25B</strong> (<code>IQ4_XS</code> MoE), Vulkan RADV hit <strong>177.1 tok/s (1.11/W)</strong> vs ROCm's <strong>98.4 tok/s (0.49/W)</strong> — Vulkan was <strong>1.80× faster</strong> and <strong>2.25× more efficient</strong>!`,
  },
  igpu780m: {
    cols: [
      { title: "Hardware", items: ["Radeon 780M iGPU (gfx1103)", "12 CUs · ~40 GB/s DDR5", "2 GB UMA + 14.6 GB GTT"] },
      { title: "Runtimes", items: ["Standalone Loom v0.3.0 (@rdna3)", "Lemonade Vulkan1 (b12973)", "renderD129 dedicated iGPU path"] },
      { title: "Tests", items: ["8K context cold load", "Essay & code decode (tok/s)", "1K prompt prefill & TTFT"] },
    ],
    surprise: `A 20B MoE (<strong>gpt-oss-20b</strong> at <strong>16.1 tok/s</strong>) ran <strong>3.3× faster</strong> than 14B dense models (<strong>4.9 tok/s</strong>) on DDR5 — active parameters completely beat total weight size on bandwidth-bound APUs!`,
  },
  legion: {
    cols: [
      { title: "Hardware", items: ["Legion Go Z1 Extreme (gfx1103)", "16 GB LPDDR5X · 12.5 GB GTT", "Headless multi-user + Performance"] },
      { title: "Runtimes", items: ["Standalone Loom v0.3.0 (@rdna3)", "ROCm gfx1103 (TheRock 10.2)", "Vulkan RADV · Lemonade 2026.52.0"] },
      { title: "Tests", items: ["8K ctx load, decode & 1K prefill", "Live amdgpu watts & tok/s/W", "FP16 vs q8_0 vs q4_0 KV quant"] },
    ],
    surprise: `Turning on <strong>q4_0 KV cache quant</strong> didn't just save RAM — it <strong>boosted Vulkan 1K prefill by +40%</strong> on Gemma 4 E4B MTP (<strong>519 → 726 tok/s</strong>) and +12% on Ling-mini-2.0, while Mamba-2 Granite-4.2-8B dropped −10.5%!`,
  },
};

TAB_COPY.vision = {
    cols: [
      { title: "Models", items: ["Qwen3.5 9B Vision (A, drafter-free)", "Qwen3.5 9B Vision + DFlash2 d3 (B)", "Gemma 4 E2B / E4B Vision + MTP d3"] },
      { title: "Runtimes × Devices", items: ["Loom 0.3.0 · ROCm b12973 · Vulkan b12973", "RX 9070 XT · RX 9060 XT · 780M · Legion Go Z1E", "6-image golden gate + image TTFT + decode"] },
      { title: "Extras", items: ["KV-quant sweeps @ 9K & 32K ctx", "18/18 usability + 3/3 NIAH (both 9B bundles)", "DFlash2 spec-decode parity vs base"] },
    ],
    surprise: `<strong>Roster swap:</strong> <strong>Qwen3.5 9B Vision + DFlash2</strong> replaced text-only <strong>Qwen3.5 9B (Q6_K)</strong> on the Core Lineup — jumping to <strong>219.6 tok/s code</strong> on RX 9070 XT Loom (<strong>~3× faster</strong>) with <strong>18/18 usability</strong>, <strong>6/6 NIAH</strong>, and <strong>6/6 vision gates</strong> across all 4 GPUs.`,
  };

function updateStrip(tab) {
  const c = TAB_COPY[tab] || TAB_COPY.overview;
  const ib = $("introBlurb") || $("introBox");
  if (ib) {
    ib.innerHTML = c.cols.map(col => `
      <div class="intro-col">
        <div class="intro-col-title">${esc(col.title)}</div>
        <ul>${col.items.map(i => `<li>${esc(i)}</li>`).join("")}</ul>
      </div>
    `).join("");
  }
  const st = $("surpriseText");
  if (st) st.innerHTML = c.surprise;
}

function visionDecodeChartSVG() {
  const W = 560, H = 330, padL = 46, padR = 14, padT = 28, padB = 52;
  const rts = ["loom", "rocm", "vulkan"];
  const RTc = { loom: "var(--loom)", rocm: "var(--rocm)", vulkan: "var(--vulkan)" };
  const RTl = { loom: "Loom", rocm: "ROCm", vulkan: "Vulkan" };
  const short = { "qwen35-9b-v": "9B Vision (A)", "qwen35-9b-vdflash": "9B +DFlash2 (B)", "gemma4-e2b": "Gemma E2B", "gemma4-e4b": "Gemma E4B" };
  const series = VISION.models.map(m => ({
    label: short[m.key] || m.key,
    full: m.label,
    vals: rts.map(rt => { const row = (VISION.decode_tok_s[m.key] || {})[rt] || {}; const v = row["9070XT"]; return v == null ? null : v; }),
  }));
  const maxV = Math.max(...series.flatMap(s => s.vals.filter(v => v != null)));
  const yMax = Math.ceil(maxV / 50) * 50;
  const plotW = W - padL - padR, plotH = H - padT - padB;
  const y = v => padT + plotH - (v / yMax) * plotH;
  const groupW = plotW / series.length;
  const barW = Math.min(30, (groupW - 20) / 3);
  let s = `<svg viewBox="0 0 ${W} ${H}" style="width:100%;height:auto;display:block" role="img" aria-label="Decode tok/s by model and runtime on RX 9070 XT">`;
  for (let g = 0; g <= yMax; g += 50) {
    s += `<line x1="${padL}" y1="${y(g)}" x2="${W - padR}" y2="${y(g)}" style="stroke:var(--border)" stroke-width="1"/>`;
    s += `<text x="${padL - 6}" y="${y(g) + 4}" text-anchor="end" font-size="10" style="fill:var(--muted)">${g}</text>`;
  }
  series.forEach((sr, i) => {
    const gx = padL + i * groupW;
    const present = sr.vals.map((v, j) => [v, j]).filter(([v]) => v != null);
    const totalW = present.length * barW + (present.length - 1) * 5;
    let bx = gx + (groupW - totalW) / 2;
    for (const [v, j] of present) {
      s += `<rect x="${bx.toFixed(1)}" y="${y(v).toFixed(1)}" width="${barW}" height="${(padT + plotH - y(v)).toFixed(1)}" rx="3" style="fill:${RTc[rts[j]]}"><title>${esc(sr.full)} · ${RTl[rts[j]]}: ${v} tok/s</title></rect>`;
      s += `<text x="${(bx + barW / 2).toFixed(1)}" y="${(y(v) - 5).toFixed(1)}" text-anchor="middle" font-size="9.5" style="fill:var(--text)">${v}</text>`;
      bx += barW + 5;
    }
    s += `<text x="${(gx + groupW / 2).toFixed(1)}" y="${H - padB + 18}" text-anchor="middle" font-size="10.5" font-weight="700" style="fill:var(--text)">${esc(sr.label)}</text>`;
  });
  let lx = padL;
  for (const rt of rts) {
    s += `<rect x="${lx}" y="${H - 18}" width="10" height="10" rx="2" style="fill:${RTc[rt]}"/><text x="${lx + 14}" y="${H - 9}" font-size="10" style="fill:var(--muted)">${RTl[rt]}</text>`;
    lx += 20 + RTl[rt].length * 6.2;
  }
  s += `</svg>`;
  return s;
}

function renderVision() {
  const P = $("panel-vision");
  if (!VISION) { P.innerHTML = `<div class="card"><h2>Vision dataset not found</h2><p>Run .local/scripts/build_vision_results.py first.</p></div>`; return; }
  const devs = VISION.devices, models = VISION.models, cases = VISION.cases;
  const devLabel = k => (devs.find(d => d.key === k) || { label: k }).label;
  const modelLabel = k => (models.find(m => m.key === k) || { label: k }).label;
  const RT = { loom: "Loom", rocm: "ROCm", vulkan: "Vulkan" };
  let h = "";

  // headline KPIs
  let passCount = 0, gateTotal = 0;
  for (const m of models) for (const d of devs) {
    const g = (VISION.gates[m.key] || {})[d.key];
    if (g && g.status === "pass") { passCount++; gateTotal++; }
    else if (g) gateTotal++;
  }
  const bGain = (() => {
    const a = VISION.decode_tok_s["qwen35-9b-v"].loom["9070XT"], b = VISION.decode_tok_s["qwen35-9b-vdflash"].loom["9070XT"];
    return a && b ? Math.round((b / a - 1) * 100) : null;
  })();
  h += `<div class="kpis">
    <div class="kpi"><div class="k-label">Models × Runtimes × GPUs</div><div class="k-val">${models.length}×3×${devs.length}</div><div class="k-sub">vision round matrix</div></div>
    <div class="kpi"><div class="k-label">Vision Gates Passed</div><div class="k-val">${passCount}/${gateTotal}</div><div class="k-sub">6 images each, vs llama.cpp --mmproj</div></div>
    <div class="kpi"><div class="k-label">DFlash2 Decode Gain (9070 XT)</div><div class="k-val">+${bGain}%</div><div class="k-sub">vs drafter-free twin, greedy-identical</div></div>
    <div class="kpi"><div class="k-label">q8_0 KV Identical @ 32K ctx</div><div class="k-val">6/6</div><div class="k-sub">identical replies on all swept models</div></div>
  </div>`;

  // left graph + right gates table (half width each)
  const devShort = { "9070XT": "9070 XT", "9060XT": "9060 XT", "780M": "780M", "Z1E": "Z1E" };
  h += `<div style="display:flex;gap:16px;flex-wrap:wrap;align-items:stretch;margin-bottom:16px">`;
  h += `<div style="flex:1 1 400px;min-width:300px"><div class="card" style="height:100%;margin-bottom:0"><div class="card-head"><h2>Decode tok/s — RX 9070 XT</h2></div>${visionDecodeChartSVG()}<div style="font-size:11px;color:var(--muted);margin-top:6px">256-token greedy essay, median of 3 · B's ROCm/Vulkan cells equal A's (identical base GGUF) — Loom bar only</div></div></div>`;
  h += `<div style="flex:1 1 400px;min-width:300px"><div class="card" style="height:100%;margin-bottom:0"><div class="card-head"><h2>Vision Gate — 6-image correctness</h2>
    <span style="font-size:11.5px;color:var(--muted)">vs llama.cpp --mmproj · hover cells for notes</span></div>
    <table><thead><tr><th class="left">Model</th>${devs.map(d => `<th>${esc(devShort[d.key] || d.label)}</th>`).join("")}</tr></thead><tbody>`;
  for (const m of models) {
    h += `<tr><td class="left">${esc(m.label)}<div style="font-size:10.5px;color:var(--muted)">${esc(m.note)}</div></td>`;
    for (const d of devs) {
      const g = (VISION.gates[m.key] || {})[d.key];
      if (!g) { h += `<td>—</td>`; continue; }
      const cell = g.status === "pass" ? `✅ ${esc(g.cases)}` : (g.status === "nofit" ? `❌ no fit` : esc(g.status));
      const tip = [g.ref ? `ref: llama.cpp ${RT[g.ref] || g.ref}` : "", g.note || ""].filter(Boolean).join(" · ");
      h += `<td title="${esc(tip)}" style="${g.status === "pass" ? "" : "color:var(--muted)"}">${cell}</td>`;
    }
    h += `</tr>`;
  }
  h += `</tbody></table></div></div>`;
  h += `</div>`;

  // TTFT + decode tables
  const matrixTable = (title, data, isTtft, footnote) => {
    let s = `<div class="card"><div class="card-head"><h2>${title}</h2></div>
      <table><thead><tr><th class="left">Model</th><th class="left">Runtime</th>${devs.map(d => `<th>${esc(d.label)}</th>`).join("")}</tr></thead><tbody>`;
    for (const m of models) {
      for (const rt of ["loom", "rocm", "vulkan"]) {
        const row = (data[m.key] || {})[rt] || {};
        const any = Object.values(row).some(v => v != null);
        if (!any && rt !== "loom") continue;
        s += `<tr><td class="left">${rt === "loom" ? esc(m.label) : ""}</td><td class="left">${RT[rt]}</td>`;
        for (const d of devs) {
          const v = row[d.key];
          if (v == null) {
            const isB = m.key === "qwen35-9b-vdflash" && rt !== "loom" && d.key === "9070XT";
            s += `<td style="color:var(--muted)" title="${isB ? "identical base GGUF as A — not re-run" : "not measured"}">${isB ? "＝A*" : "—"}</td>`;
          } else if (isTtft) {
            s += `<td>${v.map(x => Math.round(x)).join(" / ")}</td>`;
          } else {
            s += `<td>${Number(v).toFixed(1)}</td>`;
          }
        }
        s += `</tr>`;
      }
    }
    s += `</tbody></table>${footnote ? `<div style="font-size:11px;color:var(--muted);margin-top:8px">${footnote}</div>` : ""}</div>`;
    return s;
  };
  h += matrixTable("Image TTFT (ms, median of 5 — encoder + image prefill + first token; shapes / chart / photo)",
    VISION.ttft_ms, true,
    "＊ B·ROCm/Vulkan on 9070 XT: identical base GGUF as A (spec decode is Loom-side) — not re-run. Z1E gemma photo cells: llama.cpp encoded 284 image tokens vs Loom's 354 (see notes).");
  h += matrixTable("Decode (tok/s, 256-token greedy essay, median of 3)",
    VISION.decode_tok_s, false, "");

  // KV sweeps
  for (const sw of VISION.kv_sweeps) {
    h += `<div class="card"><div class="card-head"><h2>KV-cache quant sweep — ${esc(devLabel(sw.device))} · ctx ${sw.ctx.toLocaleString()} · Vulkan b12973</h2>
      <span style="font-size:11.5px;color:var(--muted)">identical replies vs fp16 · Δ ${sw.delta_field === "gtt" ? "GTT" : "VRAM"} vs fp16</span></div>
      <table><thead><tr><th class="left">Model</th><th class="left">Condition</th><th>Identical replies</th><th>Δ ${sw.delta_field === "gtt" ? "GTT" : "VRAM"} (GiB)</th><th>Decode (tok/s)</th><th>Δ decode</th></tr></thead><tbody>`;
    for (const r of sw.rows) {
      const good = r.identical.startsWith("6/") || r.identical.startsWith("5/");
      h += `<tr><td class="left">${esc(modelLabel(r.model))}</td><td class="left"><code>${esc(r.cond)}</code></td>
        <td style="${good ? "font-weight:700" : "color:var(--muted)"}">${esc(r.identical)}</td>
        <td>${r.delta_gib == null ? "—" : r.delta_gib.toFixed(2)}</td>
        <td>${r.decode == null ? "—" : Number(r.decode).toFixed(1)}</td>
        <td style="color:var(--muted)">${r.decode_delta == null ? "—" : (r.decode_delta > 0 ? "+" : "") + r.decode_delta.toFixed(1)}</td></tr>`;
    }
    h += `</tbody></table><div style="font-size:11px;color:var(--muted);margin-top:8px">q8_0 near-safe (6/6 @ 32K ctx on all 3 models, 5–6/6 @ 9K); q4_0 and k8-v4 diverge on 2–4 of 6 replies — k8-v4 saves the same memory as uniform q4_0 with no quality or speed benefit (pointless in this setup; mixed-precision-K hypothesis not confirmed). Deterministic answers correct in all conditions.</div></div>`;
  }

  // notes & caveats — collapsed drawer
  h += `<div class="drawer" id="visionNotesDrawer">
    <button class="drawer-head" id="visionNotesBtn" type="button" aria-expanded="false">
      <span class="drawer-title"><span class="drawer-chev">▸</span> Round notes & caveats</span>
      <span class="drawer-meta">Click to expand</span>
    </button>
    <div class="drawer-body"><ul style="font-size:12.5px;line-height:1.7;margin:0;padding-left:20px">`;
  for (const n of VISION.notes) h += `<li>${esc(n)}</li>`;
  h += `</ul></div></div>`;

  P.innerHTML = h;
  const nb = $("visionNotesBtn");
  if (nb) nb.addEventListener("click", () => {
    const dr = $("visionNotesDrawer");
    const open = dr.classList.toggle("open");
    nb.setAttribute("aria-expanded", open);
    nb.querySelector(".drawer-meta").textContent = open ? "Click to collapse" : "Click to expand";
  });
}



    if (typeof updateStrip === "function") {
      updateStrip(page);
    }

    if (page === "overview") {
      const ovM = document.getElementById("ovMetric");
      const ovS = document.getElementById("ovScale");
      if (ovM) ovM.addEventListener("change", renderOverview);
      if (ovS) ovS.addEventListener("change", renderOverview);
      const dBtn = document.getElementById("drawer8gbBtn");
      if (dBtn) {
        dBtn.addEventListener("click", () => {
          const dr = document.getElementById("drawer8gb");
          const open = dr.classList.toggle("open");
          dBtn.setAttribute("aria-expanded", open ? "true" : "false");
          dBtn.querySelector(".drawer-meta").textContent = open ? "Click to collapse" : "Click to expand";
        });
      }
      renderOverview();
    } else if (page === "vision") {
      renderVision();
    } else if (DATA[page]) {
      renderGpuPanel(page);
    }
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", boot);
  } else {
    boot();
  }
})();
