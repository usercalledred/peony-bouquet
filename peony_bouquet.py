#!/usr/bin/env python3
"""
Peony Bouquet - "You are meant to be loved, and to be understood"

Run:   python peony_bouquet.py
Opens: peony_bouquet.html in your browser.

Put these files in the same folder as this script (or pass paths as arguments):
    images__18_.jfif   -> peony photo (blurred soft background)
    ALKEMIA______1_.png -> paper note stuck on the bouquet (needs: pip install pillow)
    ALKEMIA____.png    -> sticker collage (bows, cherries, pixel hearts...)
    song.mp3           -> your background song (any .mp3/.wav/.ogg/.m4a)

Custom paths:
    python peony_bouquet.py --photo my_peony.jpg --collage stickers.png --song love.mp3
"""
import argparse
import base64
import mimetypes
import os
import sys
import webbrowser

HERE = os.path.dirname(os.path.abspath(__file__))
SEARCH_DIRS = [os.getcwd(), HERE, "/mnt/user-data/uploads"]


def find_file(name):
    if not name:
        return None
    if os.path.isabs(name) and os.path.exists(name):
        return name
    for d in SEARCH_DIRS:
        p = os.path.join(d, name)
        if os.path.exists(p):
            return p
    return None


def data_uri(path, fallback_mime):
    if not path:
        return None
    mime = mimetypes.guess_type(path)[0]
    if path.lower().endswith(".jfif"):
        mime = "image/jpeg"
    mime = mime or fallback_mime
    with open(path, "rb") as f:
        return f"data:{mime};base64," + base64.b64encode(f.read()).decode()


HTML = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>For you</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Caveat:wght@600;700&family=Dancing+Script:wght@600;700&display=swap" rel="stylesheet">
<style>
  :root { --rose:#d6457a; --ink:#8a2c52; }
  * { box-sizing:border-box; }
  html,body { margin:0; height:100%; overflow:hidden; background:#fde7ee;
              font-family: Georgia, "Times New Roman", serif; }

  /* ---------- backgrounds ---------- */
  .bg { position:fixed; inset:0; pointer-events:none; }
  .bg-photo  { inset:-6%; background:__BG_PHOTO__ center/cover no-repeat;
               filter:blur(18px) saturate(.9) brightness(1.12); opacity:.38; }
  .bg-collage{ background:__BG_COLLAGE__ center/cover no-repeat;
               mix-blend-mode:multiply; opacity:.7;
               -webkit-mask-image:radial-gradient(ellipse 34% 52% at 50% 58%, transparent 55%, #000 100%);
               mask-image:radial-gradient(ellipse 34% 52% at 50% 58%, transparent 55%, #000 100%); }
  .bg-veil   { background:radial-gradient(ellipse at 50% 55%,
               rgba(255,248,251,.92) 0%, rgba(255,238,244,.7) 45%, rgba(255,226,236,.35) 100%); }

  /* ---------- intro text ---------- */
  #title {
    position:absolute; left:50%; top:50%; width:min(86vw,760px);
    transform:translate(-50%,-95%); text-align:center;
    font-family:"Dancing Script","Segoe Script","Bradley Hand",cursive; font-weight:700;
    font-size:clamp(1.8rem,5.4vw,3.2rem); line-height:1.3;
    color:var(--ink); text-shadow:0 2px 14px rgba(255,255,255,.9);
    transition: all 1.6s cubic-bezier(.2,.8,.2,1);
    animation: fadeUp 2.2s ease both;
  }
  #title.started { top:3%; transform:translate(-50%,0); font-size:clamp(1.2rem,3vw,1.8rem); opacity:.92; }
  @keyframes fadeUp { from{opacity:0; transform:translate(-50%,-80%);} to{opacity:1;} }

  /* ---------- pop button ---------- */
  #pop {
    position:absolute; left:50%; top:calc(50% + 30px); transform:translateX(-50%);
    padding:16px 46px; border:none; border-radius:999px; cursor:pointer;
    font-family:"Courier New",monospace; font-weight:bold; font-size:1.25rem; letter-spacing:.12em;
    color:#fff; background:radial-gradient(circle at 30% 25%, #ff9cc2, #e8588f 60%, #c93473);
    box-shadow:0 8px 0 #a82a5e, 0 14px 30px rgba(201,52,115,.45), inset 0 3px 8px rgba(255,255,255,.55);
    animation: bob 2.4s ease-in-out infinite, fadeIn 2.5s ease .8s both;
    transition: box-shadow .1s;
  }
  #pop:hover { filter:brightness(1.08); }
  #pop:active { box-shadow:0 2px 0 #a82a5e, 0 4px 12px rgba(201,52,115,.4); }
  #pop.popping { animation:none; pointer-events:none; animation: popAnim .62s cubic-bezier(.2,.9,.3,1) forwards; }
  @keyframes bob   { 0%,100%{transform:translateX(-50%) translateY(0);} 50%{transform:translateX(-50%) translateY(-7px);} }
  @keyframes fadeIn{ from{opacity:0;} to{opacity:1;} }
  @keyframes popAnim {
    0%  { transform:translateX(-50%) scale(1); }
    22% { transform:translateX(-50%) scale(.82,1.14); }
    45% { transform:translateX(-50%) scale(1.3,.8); }
    70% { transform:translateX(-50%) scale(1.65); opacity:1; }
    100%{ transform:translateX(-50%) scale(2.3); opacity:0; }
  }
  .burst { position:fixed; font-family:"Courier New",monospace; font-weight:bold; pointer-events:none; z-index:20; }

  /* ---------- bouquet canvas ---------- */
  #stage   { position:absolute; left:50%; bottom:0; transform:translateX(-50%); display:none; }
  #bouquet { display:block; cursor:pointer; }

  /* ---------- note tucked into the bouquet ---------- */
  #note { position:absolute; left:54%; top:55%; width:34%; container-type:inline-size;
          opacity:0; pointer-events:none; transform-origin:50% 10%; }
  #note.cropped { filter:drop-shadow(0 6px 9px rgba(120,20,60,.35)); }
  #note.show { animation: noteIn 1.3s cubic-bezier(.2,.9,.3,1) forwards, noteSway 5s ease-in-out 1.3s infinite; }
  .note-img  { position:absolute; inset:0; }
  .note-text { position:absolute; left:23%; right:6%; top:30%; bottom:20%;
               display:flex; flex-direction:column; justify-content:center; align-items:center;
               text-align:center; transform:rotate(-1.5deg); color:#8a2c52;
               font-family:"Caveat","Segoe Script","Bradley Hand","Comic Sans MS",cursive; font-weight:700;
               text-shadow:0 0 1px rgba(138,44,82,.35); }
  #nt1 { font-size:2.4vw; font-size:11cqw; line-height:1.05; opacity:.85; }
  #nt2 { font-size:2.6vw; font-size:11.5cqw; line-height:1.1; white-space:nowrap; }
  .caret { display:inline-block; width:.08em; height:.9em; background:#8a2c52; margin-left:2px; vertical-align:-.1em; animation:blink .7s steps(1) infinite; }
  @keyframes blink { 50%{opacity:0;} }
  @keyframes noteIn {
    0%  {opacity:0; transform:translateY(-70px) rotate(-20deg) scale(.7);}
    55% {opacity:1; transform:translateY(6px) rotate(11deg) scale(1.03);}
    100%{opacity:1; transform:rotate(6deg) scale(1);}
  }
  @keyframes noteSway { 0%,100%{transform:rotate(6deg);} 50%{transform:rotate(4deg) translateY(-2px);} }

  /* ---------- music toggle ---------- */
  #music { position:fixed; right:16px; bottom:16px; z-index:30; display:none;
           background:rgba(255,255,255,.7); border:2px solid var(--rose); color:var(--rose);
           border-radius:999px; padding:8px 14px; font-family:"Courier New",monospace; font-weight:bold; cursor:pointer; }
  #hint  { position:fixed; left:50%; bottom:10px; transform:translateX(-50%); z-index:30; font-size:.8rem;
           color:var(--ink); opacity:0; transition:opacity 2s; font-family:"Courier New",monospace; }
</style>
</head>
<body>
  <div class="bg bg-photo"></div>
  <div class="bg bg-collage"></div>
  <div class="bg bg-veil"></div>

  <div id="title">You are meant to be loved,<br>and to be understood</div>
  <button id="pop">pop me</button>
  <div id="stage">
    <canvas id="bouquet"></canvas>
    __NOTE_HTML__
  </div>
  <button id="music">&#9834; music on</button>
  <div id="hint">click the bouquet to watch it bloom again</div>
  __AUDIO_TAG__

<script>
/* =====================================================
   ASCII PEONY BOUQUET  -  procedural, grown cell by cell
   ===================================================== */
const COLS = 96, ROWS = 62, ASP = 1.67, CX = COLS/2, S = 96/72;   // S scales the original 72x46 layout
const cv = document.getElementById('bouquet'), ctx = cv.getContext('2d');
let cw, chh, fs;

function resize(){
  const dpr = window.devicePixelRatio || 1;
  const W = innerWidth*0.98, H = innerHeight*0.87;
  fs = Math.min(W/(COLS*0.6), H/ROWS);
  cw = fs*0.6; chh = fs;
  cv.style.width  = COLS*cw+'px';  cv.style.height = ROWS*chh+'px';
  cv.width = COLS*cw*dpr;          cv.height = ROWS*chh*dpr;
  ctx.setTransform(dpr,0,0,dpr,0,0);
  ctx.font = `bold ${fs}px "Courier New", monospace`;
  ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
}
addEventListener('resize', resize); resize();

/* ---------- helpers ---------- */
const clamp=(v,a=0,b=1)=>Math.max(a,Math.min(b,v));
const lerp=(a,b,t)=>a+(b-a)*t;
const mix=(c1,c2,t)=>[lerp(c1[0],c2[0],t),lerp(c1[1],c2[1],t),lerp(c1[2],c2[2],t)];
const smooth=t=>t*t*(3-2*t);
const rgb=c=>`rgb(${c[0]|0},${c[1]|0},${c[2]|0})`;
function dirChar(a){ a=((a%Math.PI)+Math.PI)%Math.PI; return ['-','\\','|','/'][Math.round(a/(Math.PI/4))%4]; }

let CH = new Array(COLS*ROWS), CL = new Array(COLS*ROWS), BG = new Array(COLS*ROWS);
function put(x,y,c,col,bg){
  x=Math.round(x); y=Math.round(y);
  if(x<0||y<0||x>=COLS||y>=ROWS) return;
  CH[y*COLS+x]=c; CL[y*COLS+x]=col; BG[y*COLS+x]=bg||null;
}

/* ---------- palette ---------- */
const DEEP=[150,18,72], MID=[206,50,112], PALE=[238,112,160], WHITE=[255,196,220];
const GREEN=[52,124,60], DGREEN=[30,84,46], LGREEN=[90,160,70];
const PAPER_BACK=[214,84,134], PAPER_FRONT=[196,64,116], RIBBON=[170,30,86];
const RAMP = ".,:;+oO&%#@";

/* ---------- bouquet layout ---------- */
const FLOWERS = [
  {x:36,y:9, R:11,  d:.34}, {x:23,y:13,R:9.5, d:.20}, {x:49,y:13,R:9.5, d:.27},
  {x:12,y:21,R:8,   d:.12}, {x:60,y:21,R:8,   d:.16}, {x:30,y:19,R:10,  d:.30},
  {x:43,y:19,R:10,  d:.22}, {x:20,y:27,R:8.5, d:.10}, {x:52,y:27,R:8.5, d:.14},
  {x:36,y:26,R:10.5,d:.38}
].map((f,i)=>({...f, x:f.x*S, y:f.y*S, R:f.R*S*0.92, ph:i*1.93+.7}));
FLOWERS.sort((a,b)=>a.y-b.y);

const LEAVES = [
  {x:10,y:12,rx:8,ry:3.2,rot:-.6}, {x:62,y:12,rx:8,ry:3.2,rot:.6},
  {x:26,y:4, rx:7,ry:2.6,rot:-.9}, {x:47,y:4, rx:7,ry:2.6,rot:.9},
  {x:36,y:2, rx:6,ry:2.2,rot:0},   {x:5, y:22,rx:7,ry:2.8,rot:-.25},
  {x:67,y:22,rx:7,ry:2.8,rot:.25}
].map(l=>({x:l.x*S,y:l.y*S,rx:l.rx*S,ry:l.ry*S,rot:l.rot}));

const wrapL = y => (10 + (y/S-16)*0.667)*S;
const inWrap = (x,y) => y>=16*S && x>wrapL(y) && x<COLS-wrapL(y);
const inFront= (x,y) => inWrap(x,y) && y > 28*S + Math.abs(x-CX)*0.22;

/* ---------- parts ---------- */
function drawWrapBack(T){
  const wp = smooth(clamp(T/0.2));
  const top = ROWS - wp*(ROWS-16*S);
  for(let y=Math.ceil(top); y<ROWS; y++) for(let x=0;x<COLS;x++){
    if(!inWrap(x,y)) continue;
    const edge = x<wrapL(y)+1.6 || x>COLS-wrapL(y)-1.6;
    const c = edge ? (x<CX?'/':'\\') : ".:/\\|"[(x*3+y*5)%5];
    put(x,y,c, edge?mix(PAPER_BACK,DEEP,.35):PAPER_BACK, 'rgba(255,214,230,.75)');
  }
}
function drawWrapFront(T){
  const wp = smooth(clamp(T/0.2));
  const top = ROWS - wp*(ROWS-16*S);
  for(let y=Math.ceil(top); y<ROWS; y++) for(let x=0;x<COLS;x++){
    if(!inFront(x,y)) continue;
    const edge = x<wrapL(y)+1.4 || x>COLS-wrapL(y)-1.4;
    const topEdge = !inFront(x,y-1);
    let c, col;
    if(edge){ c = x<CX?'/':'\\'; col = mix(PAPER_FRONT,DEEP,.4); }
    else if(topEdge){ c = x<CX?'\\':'/'; col = mix(PAPER_FRONT,DEEP,.3); }
    else { c = ((x+y)%4===0)?'/':((x+y)%4===2?'|':'.'); col = mix(PAPER_FRONT,DEEP,((x*7+y*3)%5)/14); }
    put(x,y,c,col,'rgba(255,240,246,.9)');
  }
  // ribbon + bow
  if(wp>0.9){
    const rp = smooth(clamp((T-0.18)/0.12));
    const y0 = Math.round(37*S);
    for(let x=0;x<COLS;x++){
      if(!inFront(x,y0)||Math.abs(x-CX)>rp*18*S) continue;
      put(x,y0,'=',RIBBON,'rgba(255,200,222,.95)'); put(x,y0+1,'=',mix(RIBBON,DEEP,.25),'rgba(255,200,222,.95)');
    }
    if(rp>.5){
      const bow = [" ,--.   ,--. ","(  ,'\\ /'.  )"," `-'  O  `-' ","   /  / \\  \\   ","  /__/   \\__\\  "];
      bow.forEach((row,i)=>{ for(let j=0;j<row.length;j++){ if(row[j]!==' ') put(CX-7+j,y0-2+i,row[j],i==2&&j==6?DEEP:RIBBON,'rgba(255,200,222,.95)');} });
    }
  }
}
function drawStems(T){
  const sp = smooth(clamp((T-0.02)/0.3));
  FLOWERS.forEach(f=>{
    const fy = f.y + f.R/ASP*0.35;
    const n = 100;
    for(let i=0;i<=n;i++){
      const t = i/n; if(t>sp) break;
      const x = lerp(CX, f.x, t) + Math.sin(t*Math.PI)*((f.x-CX)*0.04);
      const y = lerp(ROWS-1, fy, t);
      const nx = lerp(CX, f.x, Math.min(1,t+.02)), slope = (nx-x);
      put(x,y, Math.abs(slope)<.12?'|':(slope>0?'/':'\\'), i%7===0?LGREEN:GREEN);
    }
  });
}
function drawLeaves(T,t){
  const lp = smooth(clamp((T-0.08)/0.35));
  if(lp<=0) return;
  LEAVES.forEach((L,i)=>{
    const rx=L.rx*lp, ry=L.ry*lp, c=Math.cos(L.rot), s=Math.sin(L.rot);
    const sway = Math.sin(t*0.0014+i)*0.25*lp;
    for(let y=L.y-rx-2;y<=L.y+rx+2;y++) for(let x=L.x-rx-2;x<=L.x+rx+2;x++){
      const dx=x-L.x, dy=(y-L.y)*ASP;
      const u= dx*c+dy*s+sway, v=-dx*s+dy*c;
      const q = (u*u)/(rx*rx) + (v*v)/((ry*ASP)*(ry*ASP));
      if(q>1) continue;
      let ch, col;
      if(Math.abs(v)<.9)               { ch='|'; col=LGREEN; }
      else if(q>.78)                   { ch=dirChar(Math.atan2(v,u)+Math.PI/2); col=DGREEN; }
      else                             { ch=(Math.floor(x*3+y)%2)?'"':';'; col=mix(GREEN,LGREEN,(1-q)*.6); }
      put(x,y,ch,col,'rgba(214,240,196,.28)');
    }
  });
}

function drawFlower(f,T,t){
  const p = clamp((T-f.d)/0.5);
  if(p<=0) return;
  const e = smooth(p), bloomed = p>=1;
  const sway = bloomed ? Math.sin(t*0.0012+f.ph)*0.4 : 0;
  const breathe = bloomed ? 1+0.02*Math.sin(t*0.002+f.ph) : 1;
  const Rc = f.R*(0.14+0.86*e)*breathe;
  const cx = f.x+sway, cy = f.y-(1-e)*1.4;
  const sepal = clamp(1-p*2.6);
  const oc = smooth(clamp((p-0.15)/0.6));            // how far the flower has opened
  const centerR = lerp(1.0,0.30,oc), midR = lerp(1.0,0.62,oc);

  const x0=Math.floor(cx-Rc*1.25), x1=Math.ceil(cx+Rc*1.25);
  const y0=Math.floor(cy-Rc*1.25/ASP), y1=Math.ceil(cy+Rc*1.25/ASP);
  for(let y=y0;y<=y1;y++) for(let x=x0;x<=x1;x++){
    const dx=x-cx, dy=(y-cy)*ASP;
    const r=Math.hypot(dx,dy); if(r>Rc*1.2) continue;
    const th=Math.atan2(dy,dx);
    const lobe = Math.abs(Math.sin(th*4+f.ph));                     // 1 = middle of a big outer petal
    const rb = Rc*(0.84+0.16*Math.pow(lobe,0.55))*(1+0.025*Math.sin(11*th+f.ph*2));
    if(r>rb) continue;
    const u=r/rb;
    const light = 0.9+0.1*Math.cos(th+2.3);
    let ch, col, bg;

    if(u>0.94){                                                      // crisp outline
      ch=dirChar(th+Math.PI/2); col=[96,4,44]; bg=[255,238,245];
    }
    else if(u>midR){                                                 // OUTER: broad, scalloped petals
      const pu=(u-midR)/(1-midR);
      bg = mix([244,168,198],[255,228,240], clamp(pu*0.7+lobe*0.3));
      const vein = Math.abs(Math.sin(th*16+f.ph));
      if(lobe<0.07){ ch=dirChar(th); col=[120,10,56]; }              // gap between petals
      else if(vein<0.12 && pu>0.12){ ch=dirChar(th); col=[196,74,124]; }   // radial veins
      else { ch = pu>0.55?'.':(pu>0.25?',':':'); col=[214,112,152]; }
    }
    else if(u>centerR){                                              // MIDDLE: frilly ruffled layers
      const q=(u-centerR)/(midR-centerR);
      const z=q*3+0.38*Math.sin(th*9+f.ph+q*4), k=Math.floor(z), fr=z-k;
      if(fr<0.2){ ch=dirChar(th+Math.PI/2+0.4*Math.sin(th*9)); col=[146,20,72]; bg=mix([240,150,184],[250,190,212],q); }
      else if(fr<0.5){ ch="%&#"[(k+x)%3]; col=[170,36,92]; bg=mix([236,132,170],[246,172,200],q); }
      else { ch="o:~"[(k+y)%3]; col=[188,56,108]; bg=mix([250,184,208],[255,214,230],q); }
    }
    else {                                                           // CENTRE: tight cupped swirl
      const w=u/centerR;
      const sp=Math.sin(th*2+w*9+f.ph);
      if(w<0.1){ ch='*'; col=[150,20,76]; bg=[255,232,240]; }
      else if(sp>0.7){ ch='@'; col=[112,6,52]; bg=[236,118,164]; }
      else if(sp>0.25){ ch='o'; col=[164,28,80]; bg=[246,158,192]; }
      else { ch=(sp>-0.4)?':':'.'; col=[204,86,134]; bg=[255,214,230]; }
    }
    bg=[bg[0]*light,bg[1]*light,bg[2]*light];
    if(sepal>0 && (u>0.55 || p<.2)){                                 // green bud sepals
      bg=mix(bg,[190,226,160],sepal*.85); col=mix(col,DGREEN,sepal*.85);
      if(p<.2) ch=(Math.floor(x+y)%2)?'(':')';
    }
    put(x,y,ch,col,rgb(bg));
  }
}

/* ---------- falling petals & sparkles ---------- */
let parts = [], lastSpawn = 0;
function spawn(t){
  const f = FLOWERS[Math.floor(Math.random()*FLOWERS.length)];
  parts.push({
    x:f.x+(Math.random()-.5)*f.R, y:f.y+(Math.random()-.2)*f.R/ASP,
    vx:(Math.random()-.5)*.012, vy:.004+Math.random()*.008, ph:Math.random()*6,
    ch:['~','*','`','o','.'][Math.floor(Math.random()*5)],
    col:mix(DEEP,PALE,Math.random()), up:false
  });
  if(Math.random()<.35) parts.push({x:Math.random()*COLS,y:ROWS*.75*Math.random(),vx:0,vy:-.002,ph:0,ch:'+',col:[255,255,255],up:true,life:1});
}
function drawParts(dt,t){
  parts = parts.filter(p=>{
    if(p.up){ p.life-=dt*0.0007; p.y+=p.vy*dt; if(p.life<=0) return false; put(p.x,p.y,p.life>.5?'+':'.',[214,60,120]); return true; }
    p.x += p.vx*dt + Math.sin(t*0.002+p.ph)*0.01; p.y += p.vy*dt;
    if(p.y>=ROWS-1) return false;
    if(!inFront(Math.round(p.x),Math.round(p.y))) put(p.x,p.y,p.ch,p.col);
    return true;
  });
}

/* ---------- main loop ---------- */
const TOTAL = 11000;              // ms for the whole bloom
let startTime = null, last = 0, noteShown = false;
const noteEl = document.getElementById('note');
function typeInto(el, str, speed, done){
  let i=0; el.innerHTML='<span class="caret"></span>';
  (function step(){
    if(i>=str.length){ el.textContent=str; if(done) done(); return; }
    i++; el.textContent=str.slice(0,i); el.insertAdjacentHTML('beforeend','<span class="caret"></span>');
    setTimeout(step,speed+Math.random()*40);
  })();
}
function showNote(){
  if(!noteEl) return;
  noteShown = true; noteEl.classList.add('show');
  setTimeout(()=>typeInto(document.getElementById('nt1'),'From:',90,
    ()=>typeInto(document.getElementById('nt2'),__FROM_JS__,85)),900);
}
function resetNote(){
  noteShown=false;
  if(!noteEl) return;
  noteEl.classList.remove('show'); void noteEl.offsetWidth;
  document.getElementById('nt1').textContent=''; document.getElementById('nt2').textContent='';
}
function frame(now){
  requestAnimationFrame(frame);
  if(startTime===null) return;
  const dt = Math.min(50, now-last); last = now;
  const t = now-startTime, T = clamp(t/TOTAL);
  if(T>0.88 && !noteShown) showNote();
  CH.fill(undefined); BG.fill(null);
  drawWrapBack(T);
  drawStems(T);
  drawLeaves(T,now);
  FLOWERS.forEach(f=>drawFlower(f,T,now));
  drawWrapFront(T);
  if(T>0.85){ if(now-lastSpawn>140){ spawn(now); lastSpawn=now; } }
  drawParts(dt,now);

  ctx.clearRect(0,0,cv.width,cv.height);
  for(let i=0;i<CH.length;i++){
    if(!CH[i]) continue;
    const x=i%COLS, y=(i/COLS)|0;
    if(BG[i]){ ctx.fillStyle = BG[i]; ctx.fillRect(x*cw-.5, y*chh-.5, cw+1, chh+1); }
    ctx.fillStyle = rgb(CL[i]);
    ctx.fillText(CH[i], x*cw+cw/2, y*chh+chh/2);
  }
  if(T>=1) document.getElementById('hint').style.opacity=.75;
}
requestAnimationFrame(frame);

/* ---------- pop interaction ---------- */
const btn = document.getElementById('pop'), title = document.getElementById('title');
const audio = document.getElementById('bgm'), music = document.getElementById('music');

function burst(){
  const r = btn.getBoundingClientRect(), ox = r.left+r.width/2, oy = r.top+r.height/2;
  const glyphs = ['<3','*','~','+','o','@','.'];
  const cols = ['#e8588f','#ff9cc2','#c93473','#ffd1e3','#ffffff'];
  for(let i=0;i<26;i++){
    const el = document.createElement('div'); el.className='burst';
    el.textContent = glyphs[i%glyphs.length];
    el.style.left=ox+'px'; el.style.top=oy+'px';
    el.style.color=cols[i%cols.length]; el.style.fontSize=(14+Math.random()*16)+'px';
    document.body.appendChild(el);
    const a=Math.random()*Math.PI*2, d=90+Math.random()*190;
    el.animate([
      {transform:'translate(-50%,-50%) scale(.3)',opacity:1},
      {transform:`translate(calc(-50% + ${Math.cos(a)*d}px), calc(-50% + ${Math.sin(a)*d-40}px)) scale(1.2) rotate(${Math.random()*200-100}deg)`,opacity:0}
    ],{duration:900+Math.random()*500,easing:'cubic-bezier(.1,.8,.3,1)'}).onfinish=()=>el.remove();
  }
}

function start(){
  parts=[]; lastSpawn=0; resetNote();
  startTime = performance.now();
}

btn.addEventListener('click',()=>{
  btn.classList.add('popping');
  burst();
  if(audio){ audio.volume=.7; audio.play().then(()=>{music.style.display='block';}).catch(()=>{}); }
  setTimeout(()=>{
    title.classList.add('started');
    document.getElementById('stage').style.display='block';
    btn.style.display='none';
    start();
  },520);
});
cv.addEventListener('click',()=>{ document.getElementById('hint').style.opacity=0; start(); });
music.addEventListener('click',()=>{
  if(audio.paused){ audio.play(); music.innerHTML='&#9834; music on'; }
  else { audio.pause(); music.innerHTML='&#9834; music off'; }
});
</script>
</body>
</html>
"""


NOTE_BBOX = (752, 289, 1165, 714)   # fallback crop of the paper note inside the 1920x1080 image


def prepare_note(path):
    """Return (html, ok). Crops the note out of its white page and makes the white transparent."""
    if not path:
        return "", False
    try:
        import io
        from PIL import Image, ImageChops
        im = Image.open(path).convert("RGBA")
        r, g, b, _ = im.split()
        low = ImageChops.darker(ImageChops.darker(r, g), b)          # lowest channel = "whiteness"
        alpha = low.point(lambda v: 0 if v >= 246 else (255 if v <= 236 else int((246 - v) / 10 * 255)))
        im.putalpha(alpha)
        im = im.crop(alpha.getbbox())
        im.thumbnail((800, 800))
        buf = io.BytesIO()
        im.save(buf, "PNG", optimize=True)
        uri = "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()
        w, h = im.size
        # paper area inside the cropped note is tuned for the supplied picture
        style = f"aspect-ratio:{w}/{h};"
        img_style = f'background:url("{uri}") center/100% 100% no-repeat;'
        cls = "cropped"
    except Exception as exc:                                          # Pillow missing, odd image...
        print(f"    (Pillow crop skipped: {exc}; using CSS crop - run `pip install pillow` for the best result)")
        uri = data_uri(path, "image/png")
        x0, y0, x1, y1 = NOTE_BBOX
        W, H = 1920, 1080
        style = f"aspect-ratio:{x1 - x0}/{y1 - y0};"
        img_style = (f'background:url("{uri}") {x0 / (W - (x1 - x0)) * 100:.2f}% {y0 / (H - (y1 - y0)) * 100:.2f}% / '
                     f'{W / (x1 - x0) * 100:.1f}% auto no-repeat; mix-blend-mode:multiply;')
        cls = ""
    html = (f'<div id="note" class="{cls}" style="{style}">'
            f'<div class="note-img" style="{img_style}"></div>'
            f'<div class="note-text"><span id="nt1"></span><span id="nt2"></span></div></div>')
    return html, True


def main():
    ap = argparse.ArgumentParser(description="Build the ASCII peony bouquet page.")
    ap.add_argument("--photo", default="images__18_.jfif", help="peony photo")
    ap.add_argument("--collage", default="ALKEMIA____.png", help="sticker collage image")
    ap.add_argument("--note", default="ALKEMIA______1_.png", help="paper-note image")
    ap.add_argument("--from-name", default="asul cute super", help='name shown after "From:"')
    ap.add_argument("--song", default="song.mp3", help="background song")
    ap.add_argument("--out", default="peony_bouquet.html", help="output html file")
    ap.add_argument("--no-open", action="store_true", help="don't open the browser")
    a = ap.parse_args()

    photo = find_file(a.photo)
    collage = find_file(a.collage)
    song = find_file(a.song)
    note = find_file(a.note)

    for label, p, name in (("peony photo", photo, a.photo),
                           ("sticker collage", collage, a.collage),
                           ("note image", note, a.note),
                           ("song", song, a.song)):
        print(f"[{'ok' if p else '--'}] {label}: {p or name + ' not found (skipped)'}")

    photo_css = f'url("{data_uri(photo, "image/jpeg")}")' if photo else "none"
    collage_css = f'url("{data_uri(collage, "image/png")}")' if collage else "none"
    audio_tag = (f'<audio id="bgm" loop preload="auto" src="{data_uri(song, "audio/mpeg")}"></audio>'
                 if song else "")

    note_html, _ = prepare_note(note)
    import json
    html = (HTML.replace("__BG_PHOTO__", photo_css)
                .replace("__BG_COLLAGE__", collage_css)
                .replace("__AUDIO_TAG__", audio_tag)
                .replace("__NOTE_HTML__", note_html)
                .replace("__FROM_JS__", json.dumps(a.from_name)))

    out = os.path.abspath(a.out)
    with open(out, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"\nSaved: {out}")
    if not a.no_open:
        webbrowser.open("file://" + out)


if __name__ == "__main__":
    sys.exit(main())
