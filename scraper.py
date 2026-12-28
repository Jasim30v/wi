import os
import sys
import logging
from pathlib import Path

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
log = logging.getLogger("netpulse-bt")

OUT_DIR = Path("www")

MANIFEST = r'''{
  "name": "NetPulse — Network Speed Test",
  "short_name": "NetPulse",
  "description": "Offline-capable PWA network speed tester: latency, jitter, download, upload.",
  "start_url": "./index.html",
  "scope": "./",
  "display": "standalone",
  "orientation": "portrait",
  "background_color": "#000000",
  "theme_color": "#c9a84c",
  "icons": [
    {
      "src": "data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAxOTIgMTkyIj48cmVjdCB3aWR0aD0iMTkyIiBoZWlnaHQ9IjE5MiIgZmlsbD0iIzAwMCIvPjxjaXJjbGUgY3g9Ijk2IiBjeT0iOTYiIHI9IjcwIiBmaWxsPSIjMGQwZDBkIiBzdHJva2U9IiNjOWE4NGMiIHN0cm9rZS13aWR0aD0iNCIvPjxwYXRoIGQ9Ik05NiA1MHY2MGwzNC0yMCIgc3Ryb2tlPSIjYzlhODRjIiBzdHJva2Utd2lkdGg9IjYiIHN0cm9rZS1saW5lY2FwPSJyb3VuZCIgZmlsbD0ibm9uZSIvPjxjaXJjbGUgY3g9Ijk2IiBjeT0iOTYiIHI9IjYiIGZpbGw9IiNjOWE4NGMiLz48L3N2Zz4=",
      "sizes": "192x192",
      "type": "image/svg+xml",
      "purpose": "any maskable"
    }
  ]
}
'''

SW_JS = r'''// NetPulse — service worker: cache-first, network-fallback for app shell.
const CACHE = 'netpulse-v1';
const ASSETS = ['./', './index.html', './manifest.webmanifest'];

self.addEventListener('install', (event) => {
  event.waitUntil(
    caches.open(CACHE).then(c => c.addAll(ASSETS)).then(() => self.skipWaiting())
  );
});

self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches.keys()
      .then(keys => Promise.all(keys.filter(k => k !== CACHE).map(k => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', (event) => {
  const req = event.request;
  if (req.method !== 'GET') return;
  event.respondWith(
    caches.match(req).then(hit => hit || fetch(req).then(resp => {
      const copy = resp.clone();
      caches.open(CACHE).then(c => c.put(req, copy)).catch(() => {});
      return resp;
    }).catch(() => caches.match('./index.html')))
  );
});
'''

HTML = r'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
<meta name="theme-color" content="#000000">
<link rel="manifest" href="./manifest.webmanifest">
<title>NetPulse — Speed Test</title>
<style>
:root{
  --bg:#000; --surface:#080808; --card:#0d0d0d; --border:#1a1a1a;
  --gold:#c9a84c; --gold-light:#e2c97e; --gold-dark:#8b7300;
  --gold-glow:rgba(201,168,76,.5);
  --text:#e0d5c0; --text-dim:#6b6355;
  --green:#6bff8e; --red:#ff6b6b; --blue:#6ba3ff; --purple:#c26bff;
}
*{margin:0;padding:0;box-sizing:border-box}
body{
  background:#000; color:var(--text);
  font-family:'Segoe UI',system-ui,-apple-system,sans-serif;
  min-height:100vh; display:flex; align-items:center; justify-content:center;
  padding:12px; overflow-x:hidden;
  background-image:
    radial-gradient(ellipse at 30% 0%,rgba(201,168,76,.06) 0%,transparent 50%),
    radial-gradient(ellipse at 70% 100%,rgba(201,168,76,.04) 0%,transparent 50%);
}
.app{width:100%; max-width:520px; position:relative; z-index:1}
.header{text-align:center; margin-bottom:16px}
.logo-container{width:72px; height:72px; margin:0 auto 10px; position:relative}
.logo-ring{position:absolute; inset:-6px; border:1px solid rgba(201,168,76,.2); border-radius:50%; animation:spin 20s linear infinite}
.logo-ring2{position:absolute; inset:-3px; border:1px dashed rgba(201,168,76,.15); border-radius:50%; animation:spin 15s linear infinite reverse}
@keyframes spin{to{transform:rotate(360deg)}}
.logo-core{
  width:100%; height:100%; background:radial-gradient(circle at 40% 40%,#1a1a0a,#000);
  border:2px solid var(--gold); border-radius:50%;
  display:flex; align-items:center; justify-content:center; font-size:30px;
  position:relative; z-index:3;
  animation:pulse 3s ease-in-out infinite;
}
@keyframes pulse{
  0%,100%{box-shadow:0 0 30px var(--gold-glow)}
  50%{box-shadow:0 0 50px var(--gold-glow)}
}
.title{
  font-size:24px; font-weight:900; letter-spacing:4px;
  background:linear-gradient(180deg,var(--gold-light),var(--gold) 40%,var(--gold-dark));
  -webkit-background-clip:text; -webkit-text-fill-color:transparent; background-clip:text;
  filter:drop-shadow(0 0 16px rgba(201,168,76,.4));
}
.subtitle{font-size:9px; color:var(--text-dim); letter-spacing:5px; text-transform:uppercase; margin-top:2px}
.tabs{display:flex; gap:4px; margin-bottom:10px; background:var(--card); border:1px solid var(--border); border-radius:14px; padding:4px}
.tab{flex:1; padding:10px; background:transparent; border:none; color:var(--text-dim); cursor:pointer; border-radius:10px; font-family:inherit; font-size:11px; font-weight:700; letter-spacing:2px; text-transform:uppercase; transition:.25s}
.tab.active{background:linear-gradient(135deg,rgba(201,168,76,.2),rgba(201,168,76,.05)); color:var(--gold); border:1px solid var(--gold); box-shadow:0 0 12px var(--gold-glow)}
.banner{padding:8px 12px; margin-bottom:10px; border-radius:10px; font-size:10px; letter-spacing:1px; display:none}
.banner.warn{display:block; background:rgba(255,107,107,.1); border:1px solid rgba(255,107,107,.4); color:var(--red)}
.banner.info{display:block; background:rgba(107,163,255,.1); border:1px solid rgba(107,163,255,.4); color:var(--blue)}
.card{background:var(--card); border:1px solid var(--border); border-radius:18px; overflow:hidden; box-shadow:0 20px 50px rgba(0,0,0,.7); position:relative}
.card::before{content:''; position:absolute; top:0; left:15%; right:15%; height:1px; background:linear-gradient(90deg,transparent,rgba(201,168,76,.5),var(--gold),rgba(201,168,76,.5),transparent)}
.panel{padding:14px}
.hidden{display:none !important}
h3.section-title{font-size:10px; letter-spacing:4px; color:var(--text-dim); text-transform:uppercase; margin-bottom:10px; display:flex; justify-content:space-between; align-items:center}
.conn-row{display:flex; gap:6px; flex-wrap:wrap; margin-bottom:10px}
.btn{padding:9px 14px; background:var(--bg); border:1px solid var(--border); color:var(--text); cursor:pointer; border-radius:10px; font-family:inherit; font-size:11px; font-weight:700; letter-spacing:1px; transition:.25s}
.btn:hover{border-color:var(--gold); color:var(--gold); background:rgba(201,168,76,.05)}
.btn.primary{background:linear-gradient(135deg,var(--gold-dark),var(--gold),var(--gold-light)); color:#000; border:none; box-shadow:0 4px 14px var(--gold-glow)}
.btn.primary:hover{box-shadow:0 6px 22px var(--gold-glow); transform:translateY(-1px)}
.btn.ghost{background:transparent}
.btn.small{padding:6px 10px; font-size:10px}
.btn:disabled{opacity:.35; cursor:not-allowed}
.btn.danger{border-color:rgba(255,107,107,.5); color:var(--red)}
.btn.danger:hover{background:rgba(255,107,107,.1)}
.status{display:flex; align-items:center; gap:8px; font-size:10px; color:var(--text-dim); letter-spacing:1px; margin-bottom:10px}
.dot{width:8px; height:8px; border-radius:50%; background:#333}
.dot.on{background:var(--green); box-shadow:0 0 10px var(--green)}
.dot.wait{background:var(--gold); box-shadow:0 0 10px var(--gold); animation:blink 1s infinite}
@keyframes blink{50%{opacity:.3}}
.config-grid{display:grid; grid-template-columns:1fr; gap:6px; margin-bottom:10px}
.config-grid label{font-size:9px; color:var(--text-dim); letter-spacing:2px; text-transform:uppercase; display:block; margin-bottom:3px}
.config-grid input, .config-grid select{width:100%; padding:8px 10px; background:var(--bg); border:1px solid var(--border); color:var(--text); font-family:inherit; font-size:11px; border-radius:8px; outline:none}
.config-grid input:focus, .config-grid select:focus{border-color:var(--gold); box-shadow:0 0 0 2px rgba(201,168,76,.1)}
.msg-log{height:280px; overflow-y:auto; background:rgba(0,0,0,.4); border-radius:12px; padding:10px; margin-bottom:10px; border:1px solid var(--border)}
.msg-log::-webkit-scrollbar{width:4px}
.msg-log::-webkit-scrollbar-thumb{background:#222; border-radius:4px}
.msg{display:flex; flex-direction:column; margin-bottom:8px; max-width:85%}
.msg.sent{align-self:flex-end; margin-left:auto; align-items:flex-end}
.msg.recv{align-self:flex-start; margin-right:auto; align-items:flex-start}
.msg.sys{align-self:center; margin:6px auto; align-items:center}
.msg-bubble{padding:8px 12px; border-radius:14px; font-size:12px; line-height:1.5; word-break:break-word; white-space:pre-wrap}
.msg.sent .msg-bubble{background:linear-gradient(135deg,rgba(201,168,76,.25),rgba(201,168,76,.1)); border:1px solid var(--gold); color:var(--gold-light)}
.msg.recv .msg-bubble{background:var(--bg); border:1px solid var(--border); color:var(--text)}
.msg.sys .msg-bubble{background:transparent; color:var(--text-dim); font-size:9px; letter-spacing:2px; padding:4px 10px}
.msg-meta{font-size:8px; color:var(--text-dim); letter-spacing:1px; margin-top:3px}
.composer{display:flex; gap:6px}
.composer textarea{flex:1; padding:10px 12px; background:var(--bg); border:1px solid var(--border); color:var(--text); font-family:inherit; font-size:12px; border-radius:12px; resize:none; height:52px; outline:none}
.composer textarea:focus{border-color:var(--gold); box-shadow:0 0 0 2px rgba(201,168,76,.1)}
.composer .btn{width:52px; padding:0; display:flex; align-items:center; justify-content:center; font-size:18px}
.notes-section{border-bottom:1px solid var(--border); max-height:180px; overflow-y:auto; background:rgba(0,0,0,.3)}
.notes-header{display:flex; justify-content:space-between; align-items:center; padding:12px 16px; border-bottom:1px solid rgba(255,255,255,.03); position:sticky; top:0; background:var(--card); z-index:1}
.notes-title{font-size:9px; letter-spacing:4px; color:var(--text-dim); text-transform:uppercase}
.btn-new{padding:7px 14px; background:linear-gradient(135deg,rgba(201,168,76,.15),rgba(201,168,76,.05)); border:1px solid var(--gold); color:var(--gold); cursor:pointer; border-radius:20px; font-size:10px; font-weight:700; letter-spacing:1px; font-family:inherit}
.btn-new:hover{background:rgba(201,168,76,.25); box-shadow:0 0 15px var(--gold-glow)}
.search-bar{padding:8px 16px; display:flex; gap:6px; position:sticky; top:42px; background:var(--card); z-index:1}
.search-input{flex:1; padding:8px 12px; background:var(--bg); border:1px solid var(--border); color:var(--text); font-size:10px; border-radius:20px; font-family:inherit; outline:none}
.search-input:focus{border-color:var(--gold)}
.note-item{padding:12px 16px; cursor:pointer; border-bottom:1px solid rgba(255,255,255,.02); display:flex; justify-content:space-between; align-items:center}
.note-item:hover{background:rgba(255,255,255,.02)}
.note-item.active{background:linear-gradient(90deg,rgba(201,168,76,.08),transparent); border-left:3px solid var(--gold)}
.note-info{flex:1; min-width:0}
.note-title-text{font-size:12px; font-weight:600; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; display:flex; align-items:center; gap:6px}
.note-color{width:10px; height:10px; border-radius:50%; display:inline-block; flex-shrink:0}
.note-meta{font-size:8px; color:var(--text-dim); letter-spacing:1px; display:flex; gap:8px; margin-top:3px}
.btn-delete{background:none; border:none; color:#ff4444; cursor:pointer; font-size:14px; opacity:.3; transition:.3s; padding:4px 8px}
.note-item:hover .btn-delete{opacity:.7}
.btn-delete:hover{opacity:1}
.editor-section{padding:16px}
.editor-header{display:flex; gap:8px; margin-bottom:10px}
.title-input{flex:1; padding:10px 14px; background:var(--bg); border:1px solid var(--border); color:var(--text); font-size:15px; font-weight:700; border-radius:10px; font-family:inherit; outline:none}
.title-input:focus{border-color:var(--gold)}
.color-picker{display:flex; gap:4px}
.color-dot{width:22px; height:22px; border-radius:50%; cursor:pointer; border:2px solid transparent; transition:.3s}
.color-dot:hover{transform:scale(1.15)}
.color-dot.active{border-color:#fff; transform:scale(1.2); box-shadow:0 0 10px currentColor}
.editor-textarea{width:100%; height:200px; padding:16px; background:var(--bg); border:1px solid var(--border); color:var(--text); font-size:13px; border-radius:12px; font-family:'JetBrains Mono','Courier New',monospace; line-height:1.8; resize:vertical; outline:none}
.editor-textarea:focus{border-color:var(--gold); box-shadow:0 0 0 4px var(--gold-glow)}
.stats-bar{display:grid; grid-template-columns:repeat(4,1fr); gap:6px; margin:10px 0}
.stat{text-align:center; padding:8px 4px; background:var(--bg); border:1px solid var(--border); border-radius:8px; font-size:8px; color:var(--text-dim); letter-spacing:1px; text-transform:uppercase}
.stat-val{font-size:15px; font-weight:700; color:var(--gold); display:block; margin-bottom:2px}
.action-buttons{display:grid; grid-template-columns:repeat(3,1fr); gap:5px}
.btn-action{padding:10px 6px; background:var(--bg); border:1px solid var(--border); color:var(--text-dim); cursor:pointer; border-radius:8px; font-size:8px; font-weight:700; letter-spacing:1px; font-family:inherit; text-transform:uppercase}
.btn-action:hover{border-color:var(--gold); color:var(--gold); background:rgba(201,168,76,.05)}
.btn-save{background:linear-gradient(135deg,var(--gold-dark),var(--gold),var(--gold-light)); color:#000; border:none; font-weight:900; grid-column:span 2; box-shadow:0 4px 15px var(--gold-glow); font-size:10px; letter-spacing:2px}
.btn-save:hover{box-shadow:0 8px 25px var(--gold-glow); transform:translateY(-1px)}
.toast{position:fixed; bottom:30px; left:50%; transform:translateX(-50%) translateY(120px); background:#0a0a0a; border:1px solid var(--gold); color:var(--gold); padding:12px 24px; border-radius:30px; font-size:11px; letter-spacing:2px; z-index:200; transition:transform .5s cubic-bezier(.4,0,.2,1); box-shadow:0 15px 40px rgba(0,0,0,.9), 0 0 30px var(--gold-glow); pointer-events:none}
.toast.show{transform:translateX(-50%) translateY(0)}
.footer{text-align:center; margin-top:14px; font-size:8px; color:#111; letter-spacing:3px}
.footer span{color:var(--gold)}
.empty-state{text-align:center; padding:30px 20px; color:#111}
.empty-state .icon{font-size:40px; display:block; margin-bottom:8px; opacity:.4}
.empty-state .text{font-size:10px; letter-spacing:2px; text-transform:uppercase}
@media (prefers-reduced-motion: reduce){*{animation:none !important; transition:none !important}}
</style>
</head>
<body>
<div class="app">
  <div class="header">
    <div class="logo-container">
      <div class="logo-ring"></div><div class="logo-ring2"></div>
      <div class="logo-core">📶</div>
    </div>
    <h1 class="title">NETPULSE</h1>
    <p class="subtitle">✦ Network Speed Test ✦</p>
  </div>

  <div class="banner" id="featureBanner"></div>

  <div class="tabs" role="tablist">
    <button class="tab active" id="tabTest" onclick="switchTab('test')" role="tab">⚡ Speed Test</button>
    <button class="tab" id="tabHist" onclick="switchTab('hist')" role="tab">📊 History</button>
  </div>

  <div class="card">
    <!-- ===== SPEED TEST PANEL ===== -->
    <div id="panelTest">
      <div class="notes-section">
        <div class="notes-header">
          <span class="notes-title">✦ Recent Runs</span>
          <button class="btn-new" onclick="runSpeedTest()">+ Run</button>
        </div>
        <div class="search-bar">
          <input class="search-input" id="searchInput" placeholder="🔍 Filter history..." oninput="renderHistoryList()">
        </div>
        <div id="historyList"></div>
      </div>
      <div class="editor-section">
        <div class="editor-header">
          <input class="title-input" id="testLabel" placeholder="Run label (optional)..." oninput="autoSaveLabel()">
          <div class="color-picker">
            <span class="color-dot active" style="background:#c9a84c" data-color="#c9a84c" onclick="setColor('#c9a84c',this)"></span>
            <span class="color-dot" style="background:#ff6b6b" data-color="#ff6b6b" onclick="setColor('#ff6b6b',this)"></span>
            <span class="color-dot" style="background:#6ba3ff" data-color="#6ba3ff" onclick="setColor('#6ba3ff',this)"></span>
            <span class="color-dot" style="background:#6bff8e" data-color="#6bff8e" onclick="setColor('#6bff8e',this)"></span>
            <span class="color-dot" style="background:#c26bff" data-color="#c26bff" onclick="setColor('#c26bff',this)"></span>
          </div>
        </div>
        <textarea class="editor-textarea" id="testNotes" placeholder="Notes about this run..." oninput="autoSaveNotes()"></textarea>
        <div class="stats-bar">
          <div class="stat"><span class="stat-val" id="pingVal">--</span>ms</div>
          <div class="stat"><span class="stat-val" id="jitterVal">--</span>ms</div>
          <div class="stat"><span class="stat-val" id="downVal">--</span>Mbps</div>
          <div class="stat"><span class="stat-val" id="upVal">--</span>Mbps</div>
        </div>
        <div class="action-buttons">
          <button class="btn-action btn-save" onclick="runSpeedTest()">⚡ Run Test</button>
          <button class="btn-action" onclick="exportResult()">📤 Export</button>
          <button class="btn-action" onclick="duplicateResult()">📋 Snapshot</button>
          <button class="btn-action" onclick="deleteCurrentResult()">🗑 Delete</button>
        </div>
      </div>
    </div>

    <!-- ===== HISTORY / LIVE LOG PANEL ===== -->
    <div id="panelHist" class="panel hidden">
      <h3 class="section-title">✦ Live Log</h3>
      <div class="conn-row">
        <select id="targetSel" class="btn" onchange="onTargetChange()" style="flex:1; min-width:140px">
          <option value="auto">Auto (Cloudflare)</option>
          <option value="custom">Custom URL…</option>
        </select>
        <button class="btn primary" id="btnRun" onclick="runSpeedTest()">⚡ Run</button>
        <button class="btn ghost" id="btnAbort" onclick="abortTest()" disabled>✕ Abort</button>
      </div>
      <div class="status">
        <span class="dot" id="statusDot"></span>
        <span id="statusText">Idle</span>
      </div>

      <div id="customConfig" class="config-grid hidden">
        <div>
          <label>Custom download URL</label>
          <input id="cfgCustomUrl" placeholder="https://example.com/10mb.bin">
        </div>
        <div>
          <label>Byte budget (MB)</label>
          <input id="cfgBudget" type="number" min="1" max="100" value="10">
        </div>
        <div>
          <label>Samples (ping)</label>
          <input id="cfgSamples" type="number" min="3" max="20" value="8">
        </div>
      </div>

      <div class="msg-log" id="msgLog"></div>

      <div class="composer">
        <textarea id="msgInput" placeholder="Console note (Ctrl+Enter to log)..." onkeydown="if(event.key==='Enter'&&(event.ctrlKey||event.metaKey)){event.preventDefault();sendLogNote();}"></textarea>
        <button class="btn primary" onclick="sendLogNote()" aria-label="Log">➤</button>
      </div>
    </div>
  </div>

  <p class="footer"><span>◆</span> NetPulse <span>◆</span> Ping · Jitter · Down · Up <span>◆</span></p>
</div>

<div class="toast" id="toast"></div>

<script>
'use strict';

// ===================== STORAGE =====================
const Storage = (function(){
  let mem = {}; let ok = true;
  try{ localStorage.setItem('__probe__','1'); localStorage.removeItem('__probe__'); }catch(_){ ok = false; }
  return {
    get(k){ try{ return ok ? localStorage.getItem(k) : mem[k] ?? null; }catch(_){ return mem[k] ?? null; } },
    set(k,v){ try{ if(ok) localStorage.setItem(k,v); else mem[k]=v; }catch(_){ mem[k]=v; } },
    available(){ return ok; }
  };
})();

function escapeHtml(s){
  return String(s ?? '').replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;')
    .replace(/"/g,'&quot;').replace(/'/g,'&#39;');
}

// ===================== TAB SWITCH =====================
function switchTab(which){
  const testTab = document.getElementById('tabTest');
  const histTab = document.getElementById('tabHist');
  const panelTest = document.getElementById('panelTest');
  const panelHist = document.getElementById('panelHist');
  if (which === 'test'){
    testTab.classList.add('active'); histTab.classList.remove('active');
    panelTest.classList.remove('hidden'); panelHist.classList.add('hidden');
  } else {
    histTab.classList.add('active'); testTab.classList.remove('active');
    panelHist.classList.remove('hidden'); panelTest.classList.add('hidden');
  }
}

// ===================== RESULTS (replaces notes) =====================
let results = [], currentResultId = null, currentColor = '#c9a84c', saveTimeout = null;

function loadResults(){
  try{ const raw = Storage.get('netpulse_results'); results = raw ? JSON.parse(raw) : []; if(!Array.isArray(results)) results=[]; }
  catch(e){ console.warn('results load failed', e); results = []; }
}
function saveResults(){ try{ Storage.set('netpulse_results', JSON.stringify(results)); }catch(e){} }

function renderHistoryList(){
  const term = (document.getElementById('searchInput').value || '').toLowerCase();
  const list = document.getElementById('historyList');
  const filtered = results.filter(n =>
    (n.title||'').toLowerCase().includes(term) ||
    (n.notes||'').toLowerCase().includes(term));
  if (!filtered.length){
    list.innerHTML = '<div class="empty-state"><span class="icon">📊</span><span class="text">No runs yet</span></div>';
    return;
  }
  list.innerHTML = filtered.map(n => {
    const safeTitle = escapeHtml(n.title || 'Untitled run');
    const safeColor = /^#[0-9a-fA-F]{3,8}$/.test(n.color||'') ? n.color : '#c9a84c';
    const safeId = escapeHtml(n.id);
    const down = n.metrics?.down ? Number(n.metrics.down).toFixed(1) : '--';
    const ping = n.metrics?.ping ? Number(n.metrics.ping).toFixed(0) : '--';
    return `<div class="note-item ${n.id===currentResultId?'active':''}" onclick="openResult('${safeId}')">
      <div class="note-info">
        <div class="note-title-text"><span class="note-color" style="background:${safeColor}"></span>${safeTitle}</div>
        <div class="note-meta"><span>${escapeHtml(n.date||'')}</span><span>${ping}ms · ${down}Mbps</span></div>
      </div>
      <button class="btn-delete" onclick="event.stopPropagation();deleteResult('${safeId}')">🗑</button>
    </div>`;
  }).join('');
}

function newResult(){
  const r = { id: String(Date.now())+'-'+Math.floor(Math.random()*1000), title:'', notes:'', color:'#c9a84c',
    date: new Date().toLocaleDateString('en-US',{month:'short',day:'numeric',year:'numeric'}),
    metrics: { ping:null, jitter:null, down:null, up:null } };
  results.unshift(r); saveResults(); openResult(r.id); renderHistoryList(); showToast('✨ New run slot');
  return r;
}
function openResult(id){
  const r = results.find(n => n.id === id); if (!r) return;
  currentResultId = id;
  document.getElementById('testLabel').value = r.title || '';
  document.getElementById('testNotes').value = r.notes || '';
  currentColor = r.color || '#c9a84c';
  document.querySelectorAll('.color-dot').forEach(d => d.classList.toggle('active', d.dataset.color === currentColor));
  updateStats(r.metrics || {});
  renderHistoryList();
}
function setColor(color, el){
  currentColor = color;
  document.querySelectorAll('.color-dot').forEach(d => d.classList.remove('active'));
  el.classList.add('active'); autoSaveLabel();
}
function autoSaveLabel(){
  if (!currentResultId) return;
  clearTimeout(saveTimeout);
  saveTimeout = setTimeout(() => {
    const r = results.find(n => n.id === currentResultId); if (!r) return;
    r.title = document.getElementById('testLabel').value;
    r.color = currentColor;
    r.date = new Date().toLocaleDateString('en-US',{month:'short',day:'numeric',year:'numeric'});
    saveResults(); renderHistoryList();
  }, 500);
}
function autoSaveNotes(){
  if (!currentResultId) return;
  clearTimeout(saveTimeout);
  saveTimeout = setTimeout(() => {
    const r = results.find(n => n.id === currentResultId); if (!r) return;
    r.notes = document.getElementById('testNotes').value;
    r.date = new Date().toLocaleDateString('en-US',{month:'short',day:'numeric',year:'numeric'});
    saveResults(); renderHistoryList();
  }, 500);
}
function deleteResult(id){
  if (!confirm('Delete this run?')) return;
  results = results.filter(n => n.id !== id); saveResults();
  if (currentResultId === id){ currentResultId = null;
    document.getElementById('testLabel').value=''; document.getElementById('testNotes').value='';
    updateStats({}); }
  renderHistoryList(); showToast('🗑 Deleted');
}
function deleteCurrentResult(){ if (currentResultId) deleteResult(currentResultId); else showToast('⚠️ No run selected'); }
function duplicateResult(){
  if (!currentResultId) return showToast('⚠️ No run');
  const orig = results.find(n => n.id === currentResultId); if (!orig) return;
  const dup = {...orig,
    id: String(Date.now())+'-'+Math.floor(Math.random()*1000),
    title: (orig.title||'Untitled')+' (Copy)',
    date: new Date().toLocaleDateString('en-US',{month:'short',day:'numeric',year:'numeric'})};
  results.unshift(dup); saveResults(); openResult(dup.id); renderHistoryList(); showToast('📋 Snapshotted');
}
function exportResult(){
  if (!currentResultId) return showToast('⚠️ No run');
  const r = results.find(n => n.id === currentResultId); if (!r) return;
  const json = JSON.stringify(r, null, 2);
  try{
    const blob = new Blob([json], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a'); a.href = url; a.download = 'netpulse-'+r.id+'.json'; a.click();
    setTimeout(() => URL.revokeObjectURL(url), 500);
    showToast('📤 Exported');
  }catch(e){ showToast('❌ Export failed'); }
}
function updateStats(m){
  document.getElementById('pingVal').textContent  = m.ping   != null ? Number(m.ping).toFixed(0) : '--';
  document.getElementById('jitterVal').textContent= m.jitter != null ? Number(m.jitter).toFixed(1) : '--';
  document.getElementById('downVal').textContent  = m.down   != null ? Number(m.down).toFixed(1) : '--';
  document.getElementById('upVal').textContent    = m.up     != null ? Number(m.up).toFixed(1) : '--';
}
function showToast(msg){
  const t = document.getElementById('toast'); t.textContent = msg; t.classList.add('show');
  clearTimeout(showToast._t); showToast._t = setTimeout(() => t.classList.remove('show'), 2500);
}

// ===================== SPEED TEST CORE =====================
// Targets: auto = Cloudflare speed test endpoint (small cached payload), custom = user URL.
const targets = {
  auto: {
    label: 'Cloudflare (auto)',
    ping:  'https://speed.cloudflare.com/__down?bytes=1',
    down:  (mb) => 'https://speed.cloudflare.com/__down?bytes=' + Math.floor(mb * 1024 * 1024),
    up:    'https://speed.cloudflare.com/__up',
    supported: () => true
  },
  custom: {
    label: 'Custom URL',
    ping:  () => document.getElementById('cfgCustomUrl').value.trim(),
    down: (mb) => document.getElementById('cfgCustomUrl').value.trim(),
    up:    () => document.getElementById('cfgCustomUrl').value.trim(),
    supported: () => !!document.getElementById('cfgCustomUrl').value.trim()
  }
};

let activeTargetKey = 'auto';
let running = false;
let abortCtrl = null;

function setStatus(state, text){
  const dot = document.getElementById('statusDot');
  const st = document.getElementById('statusText');
  dot.className = 'dot' + (state === 'on' ? ' on' : state === 'wait' ? ' wait' : '');
  st.textContent = text;
}

function onTargetChange(){
  const key = document.getElementById('targetSel').value;
  activeTargetKey = key;
  document.getElementById('customConfig').classList.toggle('hidden', key !== 'custom');
}

async function timedFetch(url, opts){
  const t0 = performance.now();
  const resp = await fetch(url, opts);
  const blob = await resp.blob();
  const t1 = performance.now();
  return { ms: t1 - t0, bytes: blob.size, status: resp.status };
}

async function measurePing(url, samples, signal){
  const times = [];
  for (let i = 0; i < samples; i++){
    if (signal?.aborted) break;
    try{
      const t0 = performance.now();
      await fetch(url + (url.includes('?') ? '&' : '?') + '_t=' + Date.now(),
                  { method:'GET', cache:'no-store', signal });
      const dt = performance.now() - t0;
      times.push(dt);
      logMessage('sys', `ping sample ${i+1}: ${dt.toFixed(1)}ms`, 'Ping');
    }catch(e){ logMessage('sys', 'ping sample failed: ' + e.message, 'Ping'); }
  }
  if (!times.length) return { ping: null, jitter: null };
  const sorted = [...times].sort((a,b)=>a-b);
  const median = sorted[Math.floor(sorted.length/2)];
  let jsum = 0, jn = 0;
  for (let i = 1; i < times.length; i++){ jsum += Math.abs(times[i]-times[i-1]); jn++; }
  return { ping: median, jitter: jn ? jsum / jn : 0 };
}

async function measureDownload(urlFn, budgetMb, signal){
  const url = urlFn(budgetMb);
  logMessage('sys', `download ${budgetMb}MB from ${url}`, 'Down');
  const { ms, bytes, status } = await timedFetch(url, { cache:'no-store', signal });
  if (status >= 400) throw new Error('HTTP ' + status);
  const secs = ms / 1000;
  const mbps = (bytes * 8) / (secs * 1e6);
  logMessage('sys', `download ${bytes} B in ${ms.toFixed(0)} ms → ${mbps.toFixed(2)} Mbps`, 'Down');
  return { mbps, bytes, ms };
}

async function measureUpload(urlFn, budgetMb, signal){
  const url = urlFn();
  const bytes = Math.floor(budgetMb * 1024 * 1024);
  const payload = new Uint8Array(Math.min(bytes, 2 * 1024 * 1024)); // cap at 2MB for upload
  logMessage('sys', `upload ${payload.length} B → ${url}`, 'Up');
  const t0 = performance.now();
  const resp = await fetch(url, { method:'POST', body: payload, cache:'no-store', signal });
  const t1 = performance.now();
  if (!resp.ok) throw new Error('HTTP ' + resp.status);
  const ms = t1 - t0;
  const mbps = (payload.length * 8) / ((ms / 1000) * 1e6);
  logMessage('sys', `upload ${payload.length} B in ${ms.toFixed(0)} ms → ${mbps.toFixed(2)} Mbps`, 'Up');
  return { mbps, bytes: payload.length, ms };
}

function abortTest(){
  try{ abortCtrl?.abort(); }catch(_){}
  running = false;
  document.getElementById('btnRun').disabled = false;
  document.getElementById('btnAbort').disabled = true;
  setStatus('', 'Aborted');
  logMessage('sys', 'Test aborted by user', 'System');
}

async function runSpeedTest(){
  if (running) return;
  const key = activeTargetKey;
  const t = targets[key];
  if (!t.supported()){ showToast('⚠️ Target not configured'); return; }

  running = true;
  abortCtrl = new AbortController();
  document.getElementById('btnRun').disabled = true;
  document.getElementById('btnAbort').disabled = false;
  setStatus('wait', 'Running…');
  logMessage('sys', `▶ speed test via ${t.label}`, 'System');

  // Ensure we have a slot to write into.
  if (!currentResultId) newResult();
  const slot = results.find(n => n.id === currentResultId);
  if (slot && !slot.title) slot.title = (document.getElementById('testLabel').value || 'Run') + ' — ' + new Date().toLocaleTimeString();

  const samples = Math.max(3, Math.min(20, parseInt(document.getElementById('cfgSamples').value, 10) || 8));
  const budget  = Math.max(1, Math.min(100, parseInt(document.getElementById('cfgBudget').value, 10) || 10));
  const metrics = { ping:null, jitter:null, down:null, up:null };

  try{
    // 1) ping / jitter
    const pingUrl = typeof t.ping === 'function' ? t.ping() : t.ping;
    const p = await measurePing(pingUrl, samples, abortCtrl.signal);
    metrics.ping = p.ping; metrics.jitter = p.jitter;
    updateStats(metrics);

    // 2) download
    const down = await measureDownload(t.down, budget, abortCtrl.signal);
    metrics.down = down.mbps; updateStats(metrics);

    // 3) upload
    try{
      const up = await measureUpload(t.up, budget, abortCtrl.signal);
      metrics.up = up.mbps;
    }catch(e){
      logMessage('sys', 'upload failed (skipped): ' + e.message, 'Up');
    }
    updateStats(metrics);

    // Commit
    if (slot){
      slot.metrics = metrics;
      slot.date = new Date().toLocaleDateString('en-US',{month:'short',day:'numeric',year:'numeric'});
      saveResults(); renderHistoryList();
    }
    setStatus('on', `Done — ping ${metrics.ping?.toFixed(0) ?? '--'}ms · ↓${metrics.down?.toFixed(1) ?? '--'} · ↑${metrics.up?.toFixed(1) ?? '--'}`);
    logMessage('sys', `✅ result: ping=${metrics.ping?.toFixed(1)}ms jitter=${metrics.jitter?.toFixed(1)}ms down=${metrics.down?.toFixed(2)}Mbps up=${metrics.up?.toFixed(2)}Mbps`, 'System');
  }catch(err){
    console.error(err);
    setStatus('', 'Failed');
    logMessage('sys', '❌ test failed: ' + (err.message || 'unknown'), 'System');
    showToast('❌ ' + (err.message || 'Test failed'));
  }finally{
    running = false;
    document.getElementById('btnRun').disabled = false;
    document.getElementById('btnAbort').disabled = true;
  }
}

// ===================== LIVE LOG =====================
let messages = [];

function loadMessages(){
  try{ const raw = Storage.get('netpulse_log'); messages = raw ? JSON.parse(raw) : []; if(!Array.isArray(messages)) messages=[]; }
  catch(e){ messages = []; }
}
function saveMessages(){
  try{ Storage.set('netpulse_log', JSON.stringify(messages.slice(-200))); }catch(e){}
}

function logMessage(direction, text, source){
  const entry = { dir: direction, text: String(text ?? ''), source: source || '', ts: Date.now() };
  messages.push(entry);
  if (messages.length > 200) messages = messages.slice(-200);
  saveMessages();
  renderMessages();
}

function sendLogNote(){
  const input = document.getElementById('msgInput');
  const text = input.value.trim();
  if (!text) return;
  logMessage('sent', text, 'User');
  input.value = '';
}

function renderMessages(){
  const log = document.getElementById('msgLog');
  if (!log) return;
  if (!messages.length){
    log.innerHTML = '<div class="empty-state"><span class="icon">💬</span><span class="text">No log entries</span></div>';
    return;
  }
  log.innerHTML = messages.map(m => {
    const time = new Date(m.ts).toLocaleTimeString('en-US', {hour:'2-digit', minute:'2-digit', second:'2-digit'});
    if (m.dir === 'sys'){
      return `<div class="msg sys"><div class="msg-bubble">${escapeHtml(m.text)}</div></div>`;
    }
    const cls = m.dir === 'sent' ? 'sent' : 'recv';
    const arrow = m.dir === 'sent' ? '▲' : '▼';
    return `<div class="msg ${cls}">
      <div class="msg-bubble">${escapeHtml(m.text)}</div>
      <div class="msg-meta">${arrow} ${time}${m.source ? ' · ' + escapeHtml(m.source) : ''}</div>
    </div>`;
  }).join('');
  log.scrollTop = log.scrollHeight;
}

// ===================== SHORTCUTS =====================
document.addEventListener('keydown', function(e){
  if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 's'){ e.preventDefault(); autoSaveLabel(); showToast('✅ Saved'); }
  if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'r'){ e.preventDefault(); runSpeedTest(); }
});

// ===================== INIT =====================
loadResults();
loadMessages();
renderHistoryList();
renderMessages();
if (results.length > 0) openResult(results[0].id);
else updateStats({});
onTargetChange();

// Show connection hint if available (informational only).
try{
  const conn = navigator.connection || navigator.mozConnection || navigator.webkitConnection;
  if (conn){
    const parts = [];
    if (conn.effectiveType) parts.push('eff ' + conn.effectiveType);
    if (conn.downlink != null) parts.push('~' + conn.downlink + ' Mbps');
    if (conn.rtt != null) parts.push('rtt ' + conn.rtt + 'ms');
    if (parts.length){
      const b = document.getElementById('featureBanner');
      b.className = 'banner info';
      b.textContent = '📡 Network hints: ' + parts.join(' · ');
    }
  }
}catch(_){}

if (!Storage.available()){
  showToast('⚠️ Storage unavailable — session only');
}

// Register service worker (best-effort; failure is non-fatal).
if ('serviceWorker' in navigator){
  window.addEventListener('load', () => {
    navigator.serviceWorker.register('./sw.js').catch(err => console.warn('SW registration failed', err));
  });
}
</script>
</body>
</html>'''


def main(argv: list[str]) -> int:
    out_dir = Path(argv[1]) if len(argv) > 1 else OUT_DIR
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "index.html").write_text(HTML, encoding="utf-8")
    (out_dir / "manifest.webmanifest").write_text(MANIFEST, encoding="utf-8")
    (out_dir / "sw.js").write_text(SW_JS, encoding="utf-8")
    for f in ("index.html", "manifest.webmanifest", "sw.js"):
        p = out_dir / f
        log.info("Wrote %s (%.1f KB)", p, p.stat().st_size / 1024)
    print("╔══════════════════════════════════════════╗")
    print("║  ⚡ NetPulse — Network Speed Test       ║")
    print("║  📝 www/index.html + manifest + sw.js   ║")
    print("╚══════════════════════════════════════════╝")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
