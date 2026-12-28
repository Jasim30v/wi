import os
import sys
import logging
from pathlib import Path

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
log = logging.getLogger("smartnote-bt")

OUT_DIR = Path("www")

MANIFEST = r'''{
  "name": "SmartNote Pro — BT Messenger",
  "short_name": "SmartNote BT",
  "description": "Notes + Bluetooth/Serial messenger. Offline-capable PWA.",
  "start_url": "./index.html",
  "scope": "./",
  "display": "standalone",
  "orientation": "portrait",
  "background_color": "#000000",
  "theme_color": "#c9a84c",
  "icons": [
    {
      "src": "data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCAxOTIgMTkyIj48cmVjdCB3aWR0aD0iMTkyIiBoZWlnaHQ9IjE5MiIgZmlsbD0iIzAwMCIvPjxjaXJjbGUgY3g9Ijk2IiBjeT0iOTYiIHI9IjcwIiBmaWxsPSIjMGQwZDBkIiBzdHJva2U9IiNjOWE4NGMiIHN0cm9rZS13aWR0aD0iNCIvPjx0ZXh0IHg9Ijk2IiB5PSIxMTgiIGZvbnQtc2l6ZT0iNzAiIHRleHQtYW5jaG9yPSJtaWRkbGUiIGZpbGw9IiNjOWE4NGMiPuiuijwvdGV4dD48L3N2Zz4=",
      "sizes": "192x192",
      "type": "image/svg+xml",
      "purpose": "any maskable"
    }
  ]
}
'''

SW_JS = r'''// SmartNote BT — service worker: cache-first, network-fallback for app shell.
const CACHE = 'smartnote-bt-v1';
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
<title>SmartNote BT — Messenger</title>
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
      <div class="logo-core">📡</div>
    </div>
    <h1 class="title">SMARTNOTE BT</h1>
    <p class="subtitle">✦ Bluetooth Messenger ✦</p>
  </div>

  <div class="banner" id="featureBanner"></div>

  <div class="tabs" role="tablist">
    <button class="tab active" id="tabNotes" onclick="switchTab('notes')" role="tab">📝 Notes</button>
    <button class="tab" id="tabMsg" onclick="switchTab('msg')" role="tab">📡 Messenger</button>
  </div>

  <div class="card">
    <!-- ===== NOTES PANEL ===== -->
    <div id="panelNotes">
      <div class="notes-section">
        <div class="notes-header">
          <span class="notes-title">✦ My Notes</span>
          <button class="btn-new" onclick="newNote()">+ New</button>
        </div>
        <div class="search-bar">
          <input class="search-input" id="searchInput" placeholder="🔍 Search..." oninput="renderNotesList()">
        </div>
        <div id="notesList"></div>
      </div>
      <div class="editor-section">
        <div class="editor-header">
          <input class="title-input" id="noteTitle" placeholder="Note title..." oninput="autoSave()">
          <div class="color-picker">
            <span class="color-dot active" style="background:#c9a84c" data-color="#c9a84c" onclick="setColor('#c9a84c',this)"></span>
            <span class="color-dot" style="background:#ff6b6b" data-color="#ff6b6b" onclick="setColor('#ff6b6b',this)"></span>
            <span class="color-dot" style="background:#6ba3ff" data-color="#6ba3ff" onclick="setColor('#6ba3ff',this)"></span>
            <span class="color-dot" style="background:#6bff8e" data-color="#6bff8e" onclick="setColor('#6bff8e',this)"></span>
            <span class="color-dot" style="background:#c26bff" data-color="#c26bff" onclick="setColor('#c26bff',this)"></span>
          </div>
        </div>
        <textarea class="editor-textarea" id="noteContent" placeholder="Start writing..." oninput="autoSave()"></textarea>
        <div class="stats-bar">
          <div class="stat"><span class="stat-val" id="wordCount">0</span>Words</div>
          <div class="stat"><span class="stat-val" id="charCount">0</span>Chars</div>
          <div class="stat"><span class="stat-val" id="lineCount">0</span>Lines</div>
          <div class="stat"><span class="stat-val" id="readTime">0s</span>Read</div>
        </div>
        <div class="action-buttons">
          <button class="btn-action btn-save" onclick="saveNote()">💾 Save</button>
          <button class="btn-action" onclick="sendCurrentNote()">📡 Send Note</button>
          <button class="btn-action" onclick="duplicateNote()">📋 Duplicate</button>
          <button class="btn-action" onclick="deleteCurrentNote()">🗑 Delete</button>
        </div>
      </div>
    </div>

    <!-- ===== MESSENGER PANEL ===== -->
    <div id="panelMsg" class="panel hidden">
      <h3 class="section-title">✦ Connection</h3>
      <div class="conn-row">
        <select id="transportSel" class="btn" onchange="onTransportChange()" style="flex:1; min-width:140px">
          <option value="local">Local (same-device)</option>
          <option value="ble">Web Bluetooth (BLE)</option>
          <option value="serial">Web Serial (SPP)</option>
        </select>
        <button class="btn primary" id="btnConnect" onclick="connect()">🔌 Connect</button>
        <button class="btn ghost" id="btnDisconnect" onclick="disconnect()" disabled>✕ Disconnect</button>
      </div>
      <div class="status">
        <span class="dot" id="statusDot"></span>
        <span id="statusText">Disconnected</span>
      </div>

      <div id="bleConfig" class="config-grid hidden">
        <div>
          <label>Service UUID</label>
          <input id="cfgBleService" value="6e400001-b5a3-f393-e0a9-e50e24dcca9e">
        </div>
        <div>
          <label>TX Characteristic (write)</label>
          <input id="cfgBleTx" value="6e400002-b5a3-f393-e0a9-e50e24dcca9e">
        </div>
        <div>
          <label>RX Characteristic (notify)</label>
          <input id="cfgBleRx" value="6e400003-b5a3-f393-e0a9-e50e24dcca9e">
        </div>
        <div>
          <label>Chunk size (bytes, 20 = BLE 4.0 safe)</label>
          <input id="cfgBleChunk" type="number" min="1" max="244" value="20">
        </div>
      </div>

      <div id="serialConfig" class="config-grid hidden">
        <div>
          <label>Baud rate</label>
          <select id="cfgSerialBaud">
            <option value="9600" selected>9600</option>
            <option value="19200">19200</option>
            <option value="38400">38400</option>
            <option value="57600">57600</option>
            <option value="115200">115200</option>
          </select>
        </div>
        <div>
          <label>Line ending</label>
          <select id="cfgSerialEOL">
            <option value="\n" selected>LF (\n)</option>
            <option value="\r\n">CRLF (\r\n)</option>
          </select>
        </div>
      </div>

      <div class="msg-log" id="msgLog"></div>

      <div class="composer">
        <textarea id="msgInput" placeholder="Type message..." onkeydown="if(event.key==='Enter'&&(event.ctrlKey||event.metaKey)){event.preventDefault();sendMessage();}"></textarea>
        <button class="btn primary" onclick="sendMessage()" aria-label="Send">➤</button>
      </div>
    </div>
  </div>

  <p class="footer"><span>◆</span> SmartNote BT <span>◆</span> Notes · Messenger <span>◆</span></p>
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
  const notesTab = document.getElementById('tabNotes');
  const msgTab = document.getElementById('tabMsg');
  const panelNotes = document.getElementById('panelNotes');
  const panelMsg = document.getElementById('panelMsg');
  if (which === 'notes'){
    notesTab.classList.add('active'); msgTab.classList.remove('active');
    panelNotes.classList.remove('hidden'); panelMsg.classList.add('hidden');
  } else {
    msgTab.classList.add('active'); notesTab.classList.remove('active');
    panelMsg.classList.remove('hidden'); panelNotes.classList.add('hidden');
  }
}

// ===================== NOTES (unchanged core) =====================
let notes = [], currentNoteId = null, currentColor = '#c9a84c', saveTimeout = null;

function loadNotes(){
  try{ const raw = Storage.get('smartnotes'); notes = raw ? JSON.parse(raw) : []; if(!Array.isArray(notes)) notes=[]; }
  catch(e){ console.warn('notes load failed', e); notes = []; }
}
function saveNotes(){ try{ Storage.set('smartnotes', JSON.stringify(notes)); }catch(e){} }

function renderNotesList(){
  const term = (document.getElementById('searchInput').value || '').toLowerCase();
  const list = document.getElementById('notesList');
  const filtered = notes.filter(n =>
    (n.title||'').toLowerCase().includes(term) || (n.content||'').toLowerCase().includes(term));
  if (!filtered.length){
    list.innerHTML = '<div class="empty-state"><span class="icon">📭</span><span class="text">No notes</span></div>';
    return;
  }
  list.innerHTML = filtered.map(n => {
    const words = (n.content||'').split(/\s+/).filter(Boolean).length;
    const safeTitle = escapeHtml(n.title || 'Untitled');
    const safeColor = /^#[0-9a-fA-F]{3,8}$/.test(n.color||'') ? n.color : '#c9a84c';
    const safeId = escapeHtml(n.id);
    return `<div class="note-item ${n.id===currentNoteId?'active':''}" onclick="openNote('${safeId}')">
      <div class="note-info">
        <div class="note-title-text"><span class="note-color" style="background:${safeColor}"></span>${safeTitle}</div>
        <div class="note-meta"><span>${escapeHtml(n.date||'')}</span><span>${words} words</span></div>
      </div>
      <button class="btn-delete" onclick="event.stopPropagation();deleteNote('${safeId}')">🗑</button>
    </div>`;
  }).join('');
}

function newNote(){
  const note = { id: String(Date.now())+'-'+Math.floor(Math.random()*1000), title:'', content:'', color:'#c9a84c',
    date: new Date().toLocaleDateString('en-US',{month:'short',day:'numeric',year:'numeric'}) };
  notes.unshift(note); saveNotes(); openNote(note.id); renderNotesList(); showToast('✨ New note');
}
function openNote(id){
  const note = notes.find(n => n.id === id); if (!note) return;
  currentNoteId = id;
  document.getElementById('noteTitle').value = note.title || '';
  document.getElementById('noteContent').value = note.content || '';
  currentColor = note.color || '#c9a84c';
  document.querySelectorAll('.color-dot').forEach(d => d.classList.toggle('active', d.dataset.color === currentColor));
  updateStats(); renderNotesList();
}
function setColor(color, el){
  currentColor = color;
  document.querySelectorAll('.color-dot').forEach(d => d.classList.remove('active'));
  el.classList.add('active'); autoSave();
}
function autoSave(){
  if (!currentNoteId) return;
  clearTimeout(saveTimeout);
  saveTimeout = setTimeout(() => {
    const note = notes.find(n => n.id === currentNoteId); if (!note) return;
    note.title = document.getElementById('noteTitle').value;
    note.content = document.getElementById('noteContent').value;
    note.color = currentColor;
    note.date = new Date().toLocaleDateString('en-US',{month:'short',day:'numeric',year:'numeric'});
    saveNotes(); updateStats(); renderNotesList();
  }, 500);
}
function saveNote(){
  clearTimeout(saveTimeout);
  const note = notes.find(n => n.id === currentNoteId);
  if (note){
    note.title = document.getElementById('noteTitle').value;
    note.content = document.getElementById('noteContent').value;
    note.color = currentColor;
    saveNotes();
  }
  renderNotesList(); showToast('✅ Saved');
}
function deleteNote(id){
  if (!confirm('Delete this note?')) return;
  notes = notes.filter(n => n.id !== id); saveNotes();
  if (currentNoteId === id){ currentNoteId = null; document.getElementById('noteTitle').value=''; document.getElementById('noteContent').value=''; }
  renderNotesList(); showToast('🗑 Deleted');
}
function deleteCurrentNote(){ if (currentNoteId) deleteNote(currentNoteId); else showToast('⚠️ No note'); }
function duplicateNote(){
  if (!currentNoteId) return showToast('⚠️ No note');
  const orig = notes.find(n => n.id === currentNoteId); if (!orig) return;
  const dup = {...orig, id: String(Date.now())+'-'+Math.floor(Math.random()*1000), title: (orig.title||'Untitled')+' (Copy)', date: new Date().toLocaleDateString('en-US',{month:'short',day:'numeric',year:'numeric'})};
  notes.unshift(dup); saveNotes(); openNote(dup.id); renderNotesList(); showToast('📋 Duplicated');
}
function updateStats(){
  const content = document.getElementById('noteContent').value || '';
  const trimmed = content.trim();
  const words = trimmed ? trimmed.split(/\s+/).length : 0;
  const chars = content.length;
  const lines = content ? content.split('\n').length : 0;
  const readTime = words === 0 ? 0 : Math.max(1, Math.ceil(words / 200 * 60));
  document.getElementById('wordCount').textContent = words;
  document.getElementById('charCount').textContent = chars;
  document.getElementById('lineCount').textContent = lines;
  document.getElementById('readTime').textContent = readTime + 's';
}
function sendCurrentNote(){
  if (!currentNoteId) return showToast('⚠️ No note');
  const note = notes.find(n => n.id === currentNoteId); if (!note) return;
  const payload = `[NOTE] ${note.title || 'Untitled'}\n${note.content || ''}`;
  transmit(payload);
}
function showToast(msg){
  const t = document.getElementById('toast'); t.textContent = msg; t.classList.add('show');
  clearTimeout(showToast._t); showToast._t = setTimeout(() => t.classList.remove('show'), 2500);
}

// ===================== MESSAGING CORE =====================
const transports = {
  local: {
    label: 'Local (BroadcastChannel)',
    supported: () => typeof BroadcastChannel !== 'undefined',
    connect: async () => {
      const ch = new BroadcastChannel('smartnote-bt');
      ch.onmessage = (e) => addMessage('recv', e.data?.text || String(e.data), 'Local');
      transports.local._ch = ch;
      return { name: 'BroadcastChannel', write: async (text) => { ch.postMessage({ text, from: 'local' }); } };
    },
    disconnect: () => { try{ transports.local._ch?.close(); }catch(_){} transports.local._ch = null; }
  },
  ble: {
    label: 'Web Bluetooth (BLE)',
    supported: () => 'bluetooth' in navigator && !!navigator.bluetooth?.requestDevice,
    _device: null, _server: null, _tx: null, _rx: null,
    connect: async () => {
      const serviceUuid = document.getElementById('cfgBleService').value.trim().toLowerCase();
      const txUuid = document.getElementById('cfgBleTx').value.trim().toLowerCase();
      const rxUuid = document.getElementById('cfgBleRx').value.trim().toLowerCase();
      const device = await navigator.bluetooth.requestDevice({
        acceptAllDevices: true,
        optionalServices: [serviceUuid]
      });
      device.addEventListener('gattserverdisconnected', () => {
        addMessage('sys', 'Device disconnected', 'BLE');
        disconnect();
      });
      const server = await device.gatt.connect();
      const service = await server.getPrimaryService(serviceUuid);
      let tx, rx;
      try{ tx = await service.getCharacteristic(txUuid); }catch(_){ tx = null; }
      try{ rx = await service.getCharacteristic(rxUuid); }catch(_){ rx = null; }
      if (!tx) throw new Error('TX characteristic not found: ' + txUuid);

      if (rx){
        try{
          await rx.startNotifications();
          rx.addEventListener('characteristicvaluechanged', (ev) => {
            const value = ev.target.value;
            const decoder = new TextDecoder('utf-8');
            const text = decoder.decode(value);
            addMessage('recv', text, 'BLE');
          });
        }catch(e){ console.warn('notify failed', e); }
      }
      transports.ble._device = device;
      transports.ble._server = server;
      transports.ble._tx = tx;
      transports.ble._rx = rx;
      return {
        name: device.name || 'BLE Device',
        write: async (text) => {
          const chunkSize = Math.max(1, Math.min(244, parseInt(document.getElementById('cfgBleChunk').value, 10) || 20));
          const encoder = new TextEncoder();
          const data = encoder.encode(text + '\n');
          for (let i = 0; i < data.length; i += chunkSize){
            const slice = data.slice(i, i + chunkSize);
            if (tx.properties?.writeWithoutResponse && tx.writeValueWithoutResponse){
              await tx.writeValueWithoutResponse(slice);
            } else if (tx.writeValueWithResponse){
              await tx.writeValueWithResponse(slice);
            } else {
              await tx.writeValue(slice);
            }
          }
        }
      };
    },
    disconnect: () => {
      try{ transports.ble._device?.gatt?.disconnect(); }catch(_){}
      transports.ble._device = null; transports.ble._server = null;
      transports.ble._tx = null; transports.ble._rx = null;
    }
  },
  serial: {
    label: 'Web Serial (SPP)',
    supported: () => 'serial' in navigator,
    _port: null, _writer: null, _reader: null, _closed: false,
    connect: async () => {
      const port = await navigator.serial.requestPort();
      const baud = parseInt(document.getElementById('cfgSerialBaud').value, 10) || 9600;
      await port.open({ baudRate: baud });
      const writer = port.writable.getWriter();
      const encoder = new TextEncoder();
      const decoder = new TextDecoder('utf-8');
      const eol = document.getElementById('cfgSerialEOL').value === '\\r\\n' ? '\r\n' : '\n';

      transports.serial._port = port;
      transports.serial._writer = writer;
      transports.serial._closed = false;
      transports.serial._eol = eol;

      // Background reader — reads until the port closes.
      (async () => {
        let buffer = '';
        while (!transports.serial._closed && port.readable){
          const reader = port.readable.getReader();
          transports.serial._reader = reader;
          try{
            while (true){
              const { value, done } = await reader.read();
              if (done) break;
              if (value){
                buffer += decoder.decode(value, { stream: true });
                let idx;
                while ((idx = buffer.indexOf('\n')) >= 0){
                  const line = buffer.slice(0, idx).replace(/\r$/, '');
                  buffer = buffer.slice(idx + 1);
                  if (line.length) addMessage('recv', line, 'Serial');
                }
              }
            }
          }catch(e){ console.warn('reader error', e); }
          finally{ try{ reader.releaseLock(); }catch(_){} }
        }
      })();

      return {
        name: 'Serial @' + baud,
        write: async (text) => {
          await writer.write(encoder.encode(text + eol));
        }
      };
    },
    disconnect: async () => {
      transports.serial._closed = true;
      try{ await transports.serial._reader?.cancel(); }catch(_){}
      try{ transports.serial._reader?.releaseLock(); }catch(_){}
      try{ await transports.serial._writer?.close(); }catch(_){}
      try{ await transports.serial._port?.close(); }catch(_){}
      transports.serial._port = null; transports.serial._writer = null; transports.serial._reader = null;
    }
  }
};

let activeTransport = null;
let activeTransportKey = null;
let connected = false;

function setStatus(state, text){
  const dot = document.getElementById('statusDot');
  const st = document.getElementById('statusText');
  dot.className = 'dot' + (state === 'on' ? ' on' : state === 'wait' ? ' wait' : '');
  st.textContent = text;
}

function onTransportChange(){
  const key = document.getElementById('transportSel').value;
  const bleCfg = document.getElementById('bleConfig');
  const serCfg = document.getElementById('serialConfig');
  bleCfg.classList.toggle('hidden', key !== 'ble');
  serCfg.classList.toggle('hidden', key !== 'serial');
  const supported = transports[key].supported();
  if (!supported){
    document.getElementById('featureBanner').className = 'banner warn';
    document.getElementById('featureBanner').textContent =
      `⚠️ ${transports[key].label} not supported in this browser. Try Chrome/Edge on desktop (Serial) or Android (Bluetooth).`;
  } else {
    document.getElementById('featureBanner').className = 'banner';
    document.getElementById('featureBanner').textContent = '';
  }
}

async function connect(){
  const key = document.getElementById('transportSel').value;
  const t = transports[key];
  if (!t.supported()){
    showToast('⚠️ Not supported'); return;
  }
  try{
    setStatus('wait', 'Connecting…');
    const conn = await t.connect();
    activeTransport = conn;
    activeTransportKey = key;
    connected = true;
    document.getElementById('btnConnect').disabled = true;
    document.getElementById('btnDisconnect').disabled = false;
    document.getElementById('transportSel').disabled = true;
    setStatus('on', 'Connected: ' + (conn.name || t.label));
    addMessage('sys', `Connected via ${t.label}`, 'System');
  }catch(err){
    console.error(err);
    setStatus('', 'Disconnected');
    showToast('❌ ' + (err.message || 'Connect failed'));
  }
}

async function disconnect(){
  if (!activeTransportKey) return;
  try{ await transports[activeTransportKey].disconnect(); }catch(_){}
  activeTransport = null; activeTransportKey = null; connected = false;
  document.getElementById('btnConnect').disabled = false;
  document.getElementById('btnDisconnect').disabled = true;
  document.getElementById('transportSel').disabled = false;
  setStatus('', 'Disconnected');
  addMessage('sys', 'Disconnected', 'System');
}

async function transmit(text){
  if (!connected || !activeTransport){
    showToast('⚠️ Not connected'); return false;
  }
  try{
    await activeTransport.write(text);
    addMessage('sent', text, transports[activeTransportKey]?.label || '');
    return true;
  }catch(err){
    console.error(err);
    showToast('❌ Send failed: ' + (err.message || 'unknown'));
    addMessage('sys', 'Send failed: ' + (err.message || 'unknown'), 'System');
    return false;
  }
}

function sendMessage(){
  const input = document.getElementById('msgInput');
  const text = input.value.trim();
  if (!text) return;
  if (!connected){ showToast('⚠️ Connect first'); return; }
  transmit(text).then(ok => { if (ok) input.value = ''; });
}

// ===================== MESSAGE LOG =====================
let messages = [];

function loadMessages(){
  try{ const raw = Storage.get('smartnote_bt_messages'); messages = raw ? JSON.parse(raw) : []; if(!Array.isArray(messages)) messages=[]; }
  catch(e){ messages = []; }
}
function saveMessages(){
  try{ Storage.set('smartnote_bt_messages', JSON.stringify(messages.slice(-200))); }catch(e){}
}

function addMessage(direction, text, source){
  const entry = {
    dir: direction,
    text: String(text ?? ''),
    source: source || '',
    ts: Date.now()
  };
  messages.push(entry);
  if (messages.length > 200) messages = messages.slice(-200);
  saveMessages();
  renderMessages();
}

function renderMessages(){
  const log = document.getElementById('msgLog');
  if (!log) return;
  if (!messages.length){
    log.innerHTML = '<div class="empty-state"><span class="icon">💬</span><span class="text">No messages</span></div>';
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
  if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 's'){ e.preventDefault(); saveNote(); }
  if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'n'){ e.preventDefault(); newNote(); }
});

// ===================== INIT =====================
loadNotes();
loadMessages();
renderNotesList();
renderMessages();
if (notes.length > 0) openNote(notes[0].id);
else updateStats();
onTransportChange();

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
    print("║  📡 SmartNote BT — Messenger            ║")
    print("║  📝 www/index.html + manifest + sw.js   ║")
    print("╚══════════════════════════════════════════╝")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
