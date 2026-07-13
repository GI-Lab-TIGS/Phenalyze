def get_login_css():
    return """<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
    @import url('https://fonts.googleapis.com/css2?family=Material+Symbols+Outlined:wght,FILL@100..700,0..1&display=swap');
    html, body, [class*="css"] { font-family: 'Inter', sans-serif !important; }
    .stApp { background: radial-gradient(circle at 50% 50%, #dde8f5 0%, #f0f4fb 100%) !important; }
    #MainMenu, footer { visibility: hidden; }
    [data-testid="stSidebar"] { display: none !important; }
    [data-testid="collapsedControl"] { display: none !important; }
    .block-container { padding: 0 !important; max-width: 100% !important; }
    header[data-testid="stHeader"] { background: rgba(247,249,254,0.9) !important; backdrop-filter: blur(8px); border-bottom: 1px solid #c2c6d4; }

    /* ── Input fields: Material Design style ── */
    .stTextInput > label {
        color: #424752 !important;
        font-weight: 600 !important;
        font-size: 0.72rem !important;
        text-transform: uppercase !important;
        letter-spacing: 0.05em !important;
        margin-bottom: 4px !important;
    }
    .stTextInput input {
        background: #f7f9fe !important;
        color: #181c20 !important;
        border: 1px solid #727783 !important;
        border-radius: 8px !important;
        padding: 12px 16px !important;
        font-size: 0.92rem !important;
        font-family: 'Inter', sans-serif !important;
        transition: all 0.2s ease !important;
    }
    .stTextInput input::placeholder { color: #9aa0ad !important; }
    .stTextInput input:focus {
        border-color: #00478d !important;
        box-shadow: 0 0 0 
1px #00478d !important;
        outline: none !important;
    }

    /* ── Login button: Material blue ── */
    .stButton > button {
        border-radius: 8px !important;
        font-weight: 600 !important;
        background: #00478d !important;
        color: #ffffff !important;
        border: none !important;
        width: 100% !important;
        padding: 13px 24px !important;
        font-size: 0.95rem !important;
        margin-top: 8px !important;
        font-family: 'Inter', sans-serif !important;
        letter-spacing: 0.02em !important;
        transition: all 0.2s ease !important;
        display: flex !important;
        align-items: center !important;
        justify-content: center !important;
        gap: 8px !important;
    }
    .stButton > button:hover {
        background: #003d7a !important;
        transform: scale(0.99) !important;
    }
    .stAlert { border-radius: 8px !important; }

    /* ── Center the whole login block ── */
    [data-testid="stVerticalBlock"] {
        display: flex;
        flex-direction: column;
        align-items: center;
    }

    /* ── Login card ── */
    .ns-card-wrap {
        width: 100%;
        max-width: 440px;
        margin: 72px auto 0;
        background: rgba(247,249,254,0.97);
        backdrop-filter: blur(16px);
        -webkit-backdrop-filter: blur(16px);
        border: 1px solid #c2c6d4;
        border-radius: 8px;
        box-shadow: 0 8px 48px rgba(0,0,0,0.45), 0 2px 8px rgba(0,0,0,0.2);
        padding: 40px 44px 32px;
        position: relative;
        z-index: 10;
    }
    .ns-icon-wrap {
        width: 52px; height: 52px;
        background: #d6e3ff;
        border-radius: 50%;
        display: flex; align-items: center; justify-content: center;
        margin: 0 auto 16px;
    }
    .ns-icon-wrap .material-symbols-outlined {
        color: #00478d;
        font-size: 28px;
        font-variation-settings: 'FILL' 1, 'wght' 400;
    }
    .ns-title {
        font-size: 1.3rem;
        font-weight: 600;
        color: #181c20;
        text-align: center;
        line-height: 1.3;
        margin-bottom: 6px;
    }
    .ns-sub {
        font-size: 0.82rem;
        color: #424752;
        text-align: center;
        margin-bottom: 28px;
        line-height: 1.5;
    }
    .ns-label {
        display: block;
        font-size: 0.72rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        color: #424752;
        margin-bottom: 5px;
    }
    .ns-divider {
        height: 1px;
        background: #c2c6d4;
        margin: 24px 0 20px;
    }
    .ns-disclaimer {
        font-size: 0.68rem;
        color: #727783;
        font-style: italic;
        line-height: 1.5;
        margin-bottom: 20px;
    }
    .ns-warning {
        display: flex;
        gap: 8px;
        align-items: flex-start;
        border-top: 1px solid #c2c6d4;
        padding-top: 16px;
        margin-top: 4px;
    }
    .ns-warning .material-symbols-outlined {
        color: #ba1a1a;
        font-size: 18px;
        flex-shrink: 0;
        margin-top: 1px;
    }
    .ns-warning-text {
        font-size: 0.68rem;
        color: #424752;
        line-height: 1.5;
    }
    .ns-footer-bar {
        position: fixed;
        bottom: 0; left: 0; right: 0;
        background: rgba(241,244,249,0.95);
        backdrop-filter: blur(8px);
        border-top: 1px solid #c2c6d4;
        padding: 14px 32px;
        display: flex;
        justify-content
: space-between;
        align-items: center;
        z-index: 50;
        flex-wrap: wrap;
        gap: 8px;
    }
    .ns-footer-brand { font-weight: 700; color: #00478d; font-size: 0.85rem; }
    .ns-footer-copy  { font-size: 0.75rem; color: #181c20; }
    .ns-footer-links { display: flex; gap: 20px; }
    .ns-footer-links a {
        font-size: 0.72rem; font-weight: 600;
        color: #424752; text-decoration: underline;
    }
    .ns-header {
        position: fixed;
        top: 0; left: 0; right: 0;
        height: 56px;
        background: rgba(247,249,254,0.92);
        backdrop-filter: blur(8px);
        border-bottom: 1px solid #c2c6d4;
        display: flex;
        align-items: center;
        padding: 0 24px;
        z-index: 100;
    }
    .ns-header-title { font-size: 1.25rem; font-weight: 700; color: #00478d; }
    </style>"""

def get_login_canvas_html():
    return """<!DOCTYPE html><html><head>
<style>
  * { margin:0; padding:0; box-sizing:border-box; }
  html, body { width:100%; height:100%; overflow:hidden; background:transparent; }
  canvas { display:block; position:fixed; top:0; left:0; width:100vw; height:100vh; z-index:0; pointer-events:all; }
</style>
</head><body>
<canvas id="bg"></canvas>
<script>
var canvas = document.getElementById('bg');
var ctx = canvas.getContext('2d');
var W, H, nodes=[], helices=[], dataStreams=[], t=0, mouse={x:-9999,y:-9999}, ripples=[];
var TEAL='#00B4A0', GENE_BASES=['A','C','T','G'];

function resize(){ W=canvas.width=window.innerWidth; H=canvas.height=window.innerHeight; }
function rnd(a,b){ return a+Math.random()*(b-a); }

function initAll(){
  nodes=[];
  for(var i=0;i<60;i++){
    nodes.push({
      x:rnd(0,W), y:rnd(0,H),
      vx:rnd(-0.2,0.2), vy:rnd(-0.2,0.2),
      r:rnd(1,4), alpha:rnd(0.2,0.6), pulse:rnd(0,Math.PI*2)
    });
  }
  helices=[];
  var count=8;
  for(var i=0;i<count;i++){
    helices.push({
      x:(W/count)*(i+0.5)+rnd(-30,30),
      speed:rnd(0.008,0.015),
      phase:rnd(0,Math.PI*2),
      height:rnd(400,600),
      startY:rnd(-200,H),
      alpha:rnd(0.1,0.25)
    });
  }
  dataStreams=[];
  for(var i=0;i<25;i++){
    dataStreams.push({
      x:rnd(0,W), y:rnd(-H,0),
      speed:rnd(1,3),
      char:GENE_BASES[Math.floor(rnd(0,4))],
      alpha:rnd(0.05,0.18)
    });
  }
}

function drawHelix(h){
  var steps=100, amp=30;
  for(var pass=0;pass<2;pass++){
    ctx.beginPath();
    for(var i=0;i<=steps;i++){
      var y=h.startY+i*(
h.height/steps);
      var angle=(i/steps)*Math.PI*6+h.phase+t*h.speed*(pass===0?1:-1);
      var x=h.x+Math.cos(angle)*amp*(pass===0?1:-1);
      if(i===0) ctx.moveTo(x,y); else ctx.lineTo(x,y);
    }
    ctx.strokeStyle='rgba(0,180,160,'+h.alpha+')';
    ctx.lineWidth=1; ctx.stroke();
  }
  var rungs=24;
  for(var i=0;i<=rungs;i++){
    var frac=i/rungs, y=h.startY+frac*h.height;
    var angle=frac*Math.PI*6+h.phase+t*h.speed;
    var x1=h.x+Math.cos(angle)*amp, x2=h.x+Math.cos(angle)*amp*-1;
    ctx.beginPath(); ctx.moveTo(x1,y); ctx.lineTo(x2,y);
    ctx.strokeStyle='rgba(0,210,190,'+(h.alpha*0.4)+')';
    ctx.lineWidth=0.8; ctx.stroke();
    ctx.fillStyle='rgba(0,180,160,'+(h.alpha*1.5)+')';
    ctx.beginPath(); ctx.arc(x1,y,2,0,Math.PI*2); ctx.fill();
    ctx.beginPath(); ctx.arc(x2,y,2,0,Math.PI*2); ctx.fill();
  }
}

function drawNodes(){
  for(var i=0;i<nodes.length;i++){
    var n=nodes[i];
    var dist=Math.hypot(n.x-mouse.x,n.y-mouse.y);
    if(dist<200){
      var angle=Math.atan2(mouse.y-n.y,mouse.x-n.x);
      var force=(200-dist)/2000;
      n.vx+=Math.cos(angle)*force;
      n.vy+=Math.sin(angle)*force;
    }
    for(var j=i+1;j<nodes.length;j++){
      var m=nodes[j], d=Math.hypot(n.x-m.x,n.y-m.y);
      if(d<130){
        ctx.beginPath(); ctx.moveTo(n.x,n.y); ctx.lineTo(m.x,m.y);
        ctx.strokeStyle='rgba(0,180,160,'+(0.06*(1-d/130))+')';
        ctx.lineWidth=0.5; ctx.stroke();
      }
    }
    n.x+=n.vx; n.y+=n.vy;
    n.vx*=0.99; n.vy*=0.99;
    if(n.x<0||n.x>W) n.vx*=-1;
    if(n.y<0||n.y>H) n.vy*=-1;
    ctx.beginPath(); ctx.arc(n.x,n.y,n.r,0,Math.PI*2);
    ctx.fillStyle='rgba(0,180,160,'+n.alpha+')';
    ctx.fill();
  }
}

function drawDataStreams(){
  ctx.font='11px monospace';
  for(var i=0;i<dataStreams.length;i++){
    var s=dataStreams[i];
    ctx.fillStyle='rgba(0,180,160,'+s.alpha+')';
    ctx.fillText(s.char,s.x,s.y);
    s.y+=s.speed;
    if(s.y>H){ s.y=-20; s.char=GENE_BASES[Math.floor(rnd(0,4))]; }
  }
}

function frame(){
  ctx.clearRect(0,0,W,H);
  ctx.fillStyle='rgba(244,247,251,0.85)'; ctx.fillRect(0,0,W,H);
  drawDataStreams();
  helices.forEach(drawHelix);
  drawNodes();
  ripples=ripples.filter(function(r){return r.a>0.01;});
  for(var i=0;i<ripples.length;i++){
    var r=ripples[i];
    ctx.beginPath(); ctx.arc(r.x,r.y,r.r,0,Math.PI*2);
    ctx.strokeStyle='rgba(0,180,160,'+r.a+')';
    ctx.lineWidth=4; ctx.stroke();
    r.r+=6; r.a*=0.92;
  }
  t++; requestAnimationFrame(frame);
}

resize(); initAll(); frame();
window.addEventListener('resize',function(){resize();initAll();});
window.addEventListener('mousemove',function(e){mouse.
x=e.clientX;mouse.y=e.clientY;});
window.addEventListener('click',function(e){
  ripples.push({x:e.clientX,y:e.clientY,r:2,a:0.8});
});
</script>
</body></html>"""

def get_login_header_html():
    return """<div class="ns-header">
      <span class="ns-header-title">NeoScreener</span>
    </div>"""

def get_login_card_html():
    return """<div class="ns-card-wrap">
      <div class="ns-icon-wrap">
        <link href="https://fonts.googleapis.com/css2?family=Material+Symbols+Outlined:wght,FILL@100..700,0..1" rel="stylesheet"/>
        <span class="material-symbols-outlined">security</span>
      </div>
      <div class="ns-title">NeoScreen &mdash; Phenotype-Based<br>Gene Prioritization</div>
      <div class="ns-sub">Enter your clinician credentials to access patient screening records.</div>
    </div>"""

def get_login_script_html():
    return """<script>
(function() {
  function attachLoginBehavior() {
    var inputs = window.parent.document.querySelectorAll('input[type="text"], input[type="password"]');
    if (inputs.length < 2) { setTimeout(attachLoginBehavior, 300); return; }

    // Auto-focus the first input (username)
    if (document.activeElement === document.body) {
      inputs[0].focus();
    }

    // Enter key on any login input clicks the login button
    inputs.forEach(function(inp) {
      inp.removeEventListener('keydown', inp._loginHandler || function(){});
      inp._loginHandler = function(e) {
        if (e.key === 'Enter') {
          var btns = window.parent.document.querySelectorAll('button[kind="primary"], button[data-testid="stBaseButton-primary"]');
          if (btns.length > 0) btns[0].click();
        }
      };
      inp.addEventListener('keydown', inp._loginHandler);
    });
  }
  setTimeout(attachLoginBehavior, 400);
})();
</script>"""

def get_login_footer_html():
    return """<div style="width:100%;max-width:440px;margin:0 auto;padding:0 0 100px;">
      <div style="background:rgba(247,249,254,0.97);backdrop-filter:blur(16px);border:1px solid #c2c6d4;
                  border-top:none;border-radius:0 0 8px 8px;padding:0 44px 28px;box-shadow:0 8px 48px rgba(0,0,0,0.45);">
        <div class="ns-disclaimer">
          NeoScreen does not provide medical diagnoses but is designed to support clinical assessment
          by qualified healthcare professionals.
        </div>
        <div class="ns-warning">
          <link href="https://fonts.googleapis.com/css2?family=Material+Symbols+Outlined:wght,FILL@100..700,0..1" rel="stylesheet"/>
          <span class="material-symbols-outlined">warning</span>
        </div>
      </div>
    </div>
    <div class="ns-footer-bar">
      <div style="display:flex;align-items:center;gap:20px;flex-wrap:wrap;">
        <span class="ns-footer-brand">NeoScreener</span>
        <span class="ns-footer-copy">© 2026 NeoScreen . All rights reserved.</span>
      </div>
      <div class="ns-footer-links">
        <a href="#">Privacy Policy</a>
        <a href="#">Terms of Service</a>
        <a href="#">Security Protocols</a>
        <a href="#">Support</a>
      </div>
    </div>"""

def get_global_css():
    return """<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Fraunces:wght@400;500;600&display=swap');

:root {
    --primary-navy: #00478d;
    --primary-teal: #00917A;
    --teal-light: #E6F7F5;
    --background: #F4F7FB;
    --card-bg: #FFFFFF;
    --text-primary: #181c20;
    --text-secondary: #424752;
    --border-color: #C8CDD8;
    --border-radius: 14px;
    --shadow-sm: 0 2px 10px rgba(0, 0, 0, 0.06);
    --shadow-md: 0 6px 24px rgba(0, 0, 0, 0.10);
    --shadow-lg: 0 16px 40px rgba(0, 0, 0, 0.13);
    --accent-blue: #0066CC;
    --accent-green: #16A34A;
    --accent-orange: #D97706;
}

* {
    box-sizing: border-box;
}

/* Global Styles */
html, body, [class*="css"] {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
    color: var(--text-primary);
    line-height: 1.6;
    background: var(--background);
}

.stApp {
    background: var(--background);
}

/* Hide Streamlit elements */
#MainMenu, footer, header[data-testid="stHeader"] {
    visibility: hidden !important;
    display: none !important;
}

[data-testid="collapsedControl"] {
    display: none !important;
}

/* Main Container */
.main {
    padding: 0 !important;
}

[data-testid="stAppViewContainer"] > .main {
    max-width: 100%;
}

/* Page Header - Professional Medical Design */
.page-header {
    text-align: center;
    padding: 48px 40px 56px;
    background: linear-gradient(135deg, #00478d 0%, #006199 100%);
    color: white;
    margin: 0 0 40px 0;
    box-shadow: var(--shadow-md);
    position: relative;
    overflow: hidden;
}

.page-header::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background: radial-gradient(circle at 20% 50%, rgba(0, 180, 160, 0.1) 0%, transparent 50%),
                radial-gradient(circle at 80% 80%, rgba(0, 102, 204, 0.05) 0%, transparent 50%);
    pointer-events: none;
}

.page-header > * {
    position: relative;
    z-index: 1;
}

.ph-eyebrow {
    font-size: 0.75rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.15em;
    color: var(--primary-teal);
    margin-bottom: 12px;
    opacity: 0.95;
}

.ph-title {
    font-family: 'Fraunces', serif;
    font-size: 2.8rem;
    font-weight: 600;
    margin: 0 0 12px 0;
    line-height: 1.1;
    letter-spacing: -0.5px;
}

.ph-sub {
    font-size: 1.05rem;
    color: rgba(255, 255, 255, 0.85);
    max-width: 700px;
    margin: 0 auto;
    line-height: 1.7;
    font-weight: 400;
}

/* Step Labels */
.step-label {
    display: flex;
    align-items: center;
    gap: 12px;
    font-size: 0.8rem;
    font-weight: 700;
    color: var(--primary-teal);
    margin: 40px 0 20px 0;
    text-transform: uppercase;
    letter-spacing: 0.6px;
}

.step-label-dot {
    width: 10px;
    height: 10px;
    background: linear-gradient(135deg, var(--primary-teal) 0%, #00917A 100%);
    border-radius: 50%;
    box-shadow: 0 0 12px rgba(0, 180, 160, 0.3);
}

/* Section Headers */
.section-hdr {
    font-family: 'Fraunces', serif;
    font-size: 1.6rem;
    font-weight: 600;
    color: var(--primary-navy) !important;
    margin: 0 0 8px 0;
    letter-spacing: -0.3px;
}

h2.section-hdr {
    color: var(--primary-navy) !important;
}

.section-desc {
    color: var(--text-secondary);
    font-size: 1rem;
    margin-bottom: 24px;
    line-height: 1.7;
    font-weight: 400;
}

/* Cards - Professional Design */
.card {
    background: var(--card-bg);
    border: 1px solid var(--border-color);
    border-radius: var(--border-radius);
    padding: 28px;
    margin-bottom: 24px;
    box-shadow: var(--shadow-sm);
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    position: relative;
    overflow: hidden;
}

.card::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    height: 3px;
    background: linear-gradient(90deg, var(--primary-teal), transparent);
    opacity: 0;
    transition: opacity 0.3s ease;
}

.card:hover {
    box-shadow: var(--shadow-md);
    border-color: rgba(51, 214, 193, 0.35);
    transform: translateY(-2px);
}

.card:hover::before {
    opacity: 1;
}

.card-accent {
    border-color: rgba(51, 214, 193, 0.25);
    background: linear-gradient(135deg, #EEF8F6 0%, #E0F5F2 100%);
    border-left: 4px solid var(--primary-teal);
}

/* Forms */
.stTextInput > label,
.stTextArea > label,
.stSelectbox > label,
.stMultiSelect > label {
    font-weight: 600 !important;
    color: var(--text-secondary) !important;
    font-size: 0.875rem !important;
    margin-bottom: 10px !important;
    text-transform: none !important;
    letter-spacing: 0.3px;
}

.stTextInput input,
.stTextArea textarea,
.stSelectbox > div > div,
.stMultiSelect > div > div {
    border: 2px solid var(--border-color) !important;
    border-radius: 8px !important;
    padding: 12px 14px !important;
    font-size: 0.95rem !important;
    background: var(--card-bg) !important;
    transition: all 0.2s ease !important;
    color: var(--text-primary) !important;
}

.stTextInput input:focus,
.stTextArea textarea:focus,
.stSelectbox > div > div:focus {
    border-color: var(--primary-teal) !important;
    box-shadow: 0 0 0 4px rgba(0, 180, 160, 0.08) !important;
    outline: none !important;
}

.stTextInput input::placeholder,
.stTextArea textarea::placeholder {
    color: #94A3B8 !important;
    opacity: 0.7;
}

/* Buttons */
.stButton > button {
    background: linear-gradient(135deg, var(--primary-teal) 0%, #008F7E 100%) !important;
    color: white !important;
    border: none !important;
    border-radius: 8px !important;
    padding: 12px 24px !important;
    font-weight: 600 !important;
    font-size: 0.95rem !important;
    transition: all 0.2s ease !important;
    box-shadow: 0 2px 8px rgba(0, 180, 160, 0.2) !important;
    letter-spacing: 0.3px;
}

.stButton > button:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 6px 20px rgba(0, 180, 160, 0.3) !important;
}

.stButton > button:active {
    transform: translateY(0) !important;
}

/* HPO Tags */
.hpo-tag {
    display: inline-block;
    background: var(--teal-light);
    color: #00478d;
    padding: 5px 14px;
    border-radius: 20px;
    font-size: 0.75rem;
    font-weight: 600;
    margin: 3px 5px 3px 0;
    border: 1.5px solid var(--primary-teal);
    transition: all 0.2s ease;
}

.hpo-tag:hover {
    background: var(--primary-teal);
    color: white;
}

.hpo-pool {
    line-height: 2.2;
}

/* Top Diagnosis Banner */
.top-dx {
    background: linear-gradient(135deg, #00478d 0%, #005fa3 100%);
    color: white;
    padding: 32px 40px;
    border-radius: var(--border-radius);
    margin: 32px 0;
    box-shadow: var(--shadow-lg);
    position: relative;
    overflow: hidden;
}

.top-dx::before {
    content: '';
    position: absolute;
    top: -50%;
    right: -10%;
    width: 400px;
    height: 400px;
    background: radial-gradient(circle, rgba(0, 180, 160, 0.1) 0%, transparent 70%);
    pointer-events: none;
}

.top-dx > * {
    position: relative;
    z-index: 1;
}

.top-dx-eyebrow {
    font-size: 0.75rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.1em;
    color: var(--primary-teal);
    margin-bottom: 10px;
}

.top-dx-name {
    font-family: 'Fraunces', serif;
    font-size: 2rem;
    font-weight: 600;
    margin-bottom: 16px;
    line-height: 1.2;
    letter-spacing: -0.5px;
}

.top-dx-desc {
    color: rgba(255, 255, 255, 0.85);
    font-size: 0.95rem;
    line-height: 1.7;
    margin-top: 12px;
}

/* Horizontal Rules */
.nbs-hr {
    border: none;
    height: 1px;
    background: linear-gradient(90deg, transparent 0%, var(--border-color) 50%, transparent 100%);
    margin: 40px 0;
}

/* Metrics */
[data-testid="metric-container"] {
    background: var(--card-bg);
    border: 1px solid var(--border-color);
    border-radius: 8px;
    padding: 20px;
    box-shadow: var(--shadow-sm);
    transition: all 0.2s ease;
}

[data-testid="metric-container"]:hover {
    box-shadow: var(--shadow-md);
    transform: translateY(-1px);
}

[data-testid="stMetricLabel"] {
    color: var(--text-secondary) !important;
    font-size: 0.85rem !important;
    font-weight: 600 !important;
}

[data-testid="stMetricValue"] {
    color: var(--primary-navy) !important;
    font-size: 2rem !important;
    font-weight: 700 !important;
}

/* Tabs */
.stTabs [data-baseweb="tab-list"] {
    gap: 4px !important;
    background: transparent !important;
    border-bottom: 2px solid var(--border-color) !important;
    padding: 0 0 12px 0 !important;
}

.stTabs [data-baseweb="tab"] {
    border-radius: 6px 6px 0 0 !important;
    font-size: 0.875rem !important;
    font-weight: 600 !important;
    padding: 10px 20px !important;
    color: var(--text-secondary) !important;
    border: none !important;
    position: relative;
}

.stTabs [aria-selected="true"] {
    background: transparent !important;
    color: var(--primary-teal) !important;
    border-bottom: 3px solid var(--primary-teal) !important;
    margin-bottom: -2px !important;
}

/* Checkboxes */
.stCheckbox > label {
    color: var(--text-primary) !important;
    font-weight: 500 !important;
}

.stCheckbox > label > div[data-testid="stMarkdownContainer"] p {
    color: var(--text-primary) !important;
}

/* Expanders */
.streamlit-expanderHeader {
    background: linear-gradient(90deg, #EEF2F7 0%, #E8EDF5 100%);
    color: var(--text-primary) !important;
    border-radius: 8px;
    border: 1px solid var(--border-color);
}

/* Alerts */
.stAlert {
    border-radius: 8px !important;
    border-left: 4px solid !important;
}

.stSuccess {
    background: linear-gradient(135deg, #F0FDF4 0%, #DCFCE7 100%) !important;
    border-color: #22C55E !important;
    border-left-color: #16A34A !important;
}

.stError {
    background: linear-gradient(135deg, #FEF2F2 0%, #FECACA 100%) !important;
    border-color: #EF4444 !important;
    border-left-color: #DC2626 !important;
}

.stWarning {
    background: linear-gradient(135deg, #FFFBEB 0%, #FEF3C7 100%) !important;
    border-color: #F59E0B !important;
    border-left-color: #D97706 !important;
}

.stInfo {
    background: linear-gradient(135deg, #EFF6FF 0%, #DBEAFE 100%) !important;
    border-color: #3B82F6 !important;
    border-left-color: #1D4ED8 !important;
}

/* Spinners */
.stSpinner > div {
    border-color: rgba(0, 180, 160, 0.2) !important;
    border-top-color: var(--primary-teal) !important;
}

/* Animations */
@keyframes fadeIn {
    from { opacity: 0; transform: translateY(12px); }
    to { opacity: 1; transform: translateY(0); }
}

@keyframes slideIn {
    from { opacity: 0; transform: translateX(-12px); }
    to { opacity: 1; transform: translateX(0); }
}

.card {
    animation: fadeIn 0.4s ease-out;
}

/* Responsive Design */
@media (max-width: 768px) {
    .ph-title {
        font-size: 2rem;
    }
    
    .section-hdr {
        font-size: 1.3rem;
    }
    
    .top-dx {
        padding: 24px;
    }
    
    .top-dx-name {
        font-size: 1.5rem;
    }
    
    .card {
        padding: 20px;
    }
}

/* Print Styles */
@media print {
    .stTabs, .stButton, .stExpander {
        display: none !important;
    }
    
    .card {
        box-shadow: none !important;
        border: 1px solid #ccc !important;
    }
}

/* Accessibility */
*:focus {
    outline: 2px solid var(--primary-teal);
    outline-offset: 2px;
}

button:focus,
a:focus {
    outline: 2px solid var(--primary-teal);
    outline-offset: 2px;
}

/* Utility Classes */
.primary-accent {
    color: var(--primary-teal);
}

.text-muted {
    color: var(--text-secondary);
}

.text-bold {
    font-weight: 700;
}
</style>"""

def get_dark_mode_css():
    # Dark mode overrides removed — app now uses light mode globally
    return ""