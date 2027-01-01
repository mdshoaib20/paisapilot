import re
import numpy as np
import pandas as pd
import streamlit as st
import base64
from ai import ask_gemini, digits, only_budget, rule_read

st.set_page_config(page_title="PaisaPilot", page_icon="🎯", layout="wide")

# ===== PaisaPilot neon cursor (desktop only) =====
# Native cursor stays available until the custom cursor is ready.
st.html("""<style>
@media (hover: hover) and (pointer: fine) {
  html.pp-orb-active, html.pp-orb-active * { cursor: none !important; }
}
#pp-orb, .pp-orb-trail {
  position: fixed; top: 0; left: 0; pointer-events: none !important;
  z-index: 2147483647; border-radius: 50%; will-change: transform, opacity;
}
#pp-orb {
  width: 20px; height: 20px; opacity: 0;
  background: radial-gradient(circle at 35% 30%, #ffffff 0%, #b9f8ff 15%, #8b5cf6 43%, #5930e8 66%, #22d3ee 85%);
  border: 1px solid #a5f3fc;
  box-shadow: 0 0 7px #67e8f9, 0 0 19px #8b5cf6, 0 0 30px #6366f177;
}
.pp-orb-trail {
  width: 12px; height: 12px; opacity: 0;
  background: radial-gradient(circle, #a5f3fc, #8b5cf6 48%, transparent 75%);
}
@media (prefers-reduced-motion: reduce) { .pp-orb-trail { display: none; } }
</style>""")
st.html("""<script>
(() => {
  if (window.__ppOrbInstalled || !matchMedia('(hover: hover) and (pointer: fine)').matches) return;
  window.__ppOrbInstalled = true;
  const root = document.documentElement;
  const orb = document.createElement('div');
  orb.id = 'pp-orb'; orb.setAttribute('aria-hidden', 'true'); document.body.appendChild(orb);
  const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const trail = [];
  if (!calm) for (let i = 0; i < 7; i++) {
    const el = document.createElement('div'); el.className = 'pp-orb-trail';
    el.setAttribute('aria-hidden', 'true'); document.body.appendChild(el);
    trail.push({el, x: 0, y: 0});
  }
  let x = 0, y = 0, px = 0, py = 0, speed = 0, angle = 0, last = 0;
  let visible = false, down = false, frame = 0;
  function hide() {
    visible = false; down = false; root.classList.remove('pp-orb-active');
    orb.style.opacity = '0'; trail.forEach(t => t.el.style.opacity = '0');
  }
  document.addEventListener('pointermove', e => {
    if (e.pointerType !== 'mouse' && e.pointerType !== 'pen') return;
    const now = performance.now();
    if (!visible) {
      px = x = e.clientX; py = y = e.clientY;
      trail.forEach(t => { t.x = x; t.y = y; });
      speed = 0; visible = true;
    } else {
      const dx = e.clientX - x, dy = e.clientY - y;
      const dt = Math.max(8, now - last);
      speed = Math.min(1, Math.hypot(dx, dy) / dt / 2.2);
      if (dx || dy) angle = Math.atan2(dy, dx) * 180 / Math.PI;
      x = e.clientX; y = e.clientY;
    }
    last = now; root.classList.add('pp-orb-active');
    if (!frame) frame = requestAnimationFrame(tick);
  }, {passive:true, capture:true});
  function tick(now) {
    frame = 0; if (!visible) return;
    if (now - last > 40) speed *= .86;
    const ease = calm ? 1 : .48;
    px += (x - px) * ease; py += (y - py) * ease;
    const stretch = calm ? 0 : speed;
    const scale = down ? .8 : 1;
    orb.style.opacity = '1';
    orb.style.transform = `translate(${px}px,${py}px) translate(-50%,-50%) rotate(${angle}deg) scale(${(1 + stretch * 1.15) * scale},${(1 - stretch * .30) * scale})`;
    let tx = px, ty = py;
    trail.forEach((t, i) => {
      t.x += (tx - t.x) * .38; t.y += (ty - t.y) * .38;
      const a = (1 - i / trail.length) * stretch;
      t.el.style.opacity = String(a * .55);
      t.el.style.transform = `translate(${t.x}px,${t.y}px) translate(-50%,-50%) scale(${.45 + a * .9})`;
      tx = t.x; ty = t.y;
    });
    frame = requestAnimationFrame(tick);
  }
  document.addEventListener('pointerdown', () => { down = true; }, true);
  document.addEventListener('pointerup', () => { down = false; }, true);
  document.documentElement.addEventListener('pointerleave', hide);
  window.addEventListener('blur', hide);
  document.addEventListener('visibilitychange', () => { if (document.hidden) hide(); });
})();
</script>""", unsafe_allow_javascript=True)


# ===== PAISAPILOT: VELOCITY-RESPONSIVE CURSOR =====
# Decorative only; no changes to predictions, data, or controls.
import streamlit.components.v1 as components

components.html(r"""
<script>
(() => {
  const doc = window.parent.document;
  const win = window.parent;
  if (!win.matchMedia('(pointer: fine)').matches ||
      win.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  if (win.__paisaCursorCleanup) win.__paisaCursorCleanup();
  const dot = doc.createElement('div');
  dot.id = 'paisa-motion-cursor';
  dot.setAttribute('aria-hidden', 'true');
  dot.style.cssText = `position:fixed;left:0;top:0;width:34px;height:34px;
    border:1.5px solid #a78bfa;border-radius:50%;pointer-events:none;
    z-index:2147483647;opacity:0;box-sizing:border-box;
    box-shadow:0 0 14px #8b5cf688,inset 0 0 8px #22d3ee44;
    will-change:transform;`;
  const core = doc.createElement('span');
  core.style.cssText = `position:absolute;left:50%;top:50%;width:9px;height:9px;
    transform:translate(-50%,-50%);border-radius:50%;background:#22d3ee;
    box-shadow:0 0 9px #22d3ee,0 0 15px #8b5cf6;`;
  dot.appendChild(core); doc.body.appendChild(dot);
  let x=0,y=0,tx=0,ty=0,stretch=0,angle=0,lastX=0,lastY=0,lastT=0;
  let visible=false, frame=0;
  function move(e) {
    const now=win.performance.now();
    if (!visible) { x=e.clientX; y=e.clientY; lastX=x; lastY=y; lastT=now; }
    const dx=e.clientX-lastX, dy=e.clientY-lastY;
    const speed=Math.hypot(dx,dy)/Math.max(8,now-lastT);
    stretch=Math.min(0.85,Math.max(stretch,speed*0.24));
    if (Math.abs(dx)+Math.abs(dy)>1) angle=Math.atan2(dy,dx)*180/Math.PI;
    tx=e.clientX; ty=e.clientY; lastX=tx; lastY=ty; lastT=now;
    visible=true; dot.style.opacity='1';
  }
  function hide() { visible=false; dot.style.opacity='0'; }
  function tick() {
    if (visible) {
      x+=(tx-x)*0.23; y+=(ty-y)*0.23; stretch*=0.88;
      dot.style.transform=`translate3d(${x}px,${y}px,0) translate(-50%,-50%) rotate(${angle}deg) scale(${1+stretch},${1-stretch*0.35})`;
    }
    frame=win.requestAnimationFrame(tick);
  }
  doc.addEventListener('mousemove',move,{passive:true});
  doc.documentElement.addEventListener('mouseleave',hide);
  win.addEventListener('blur',hide);
  frame=win.requestAnimationFrame(tick);
  win.__paisaCursorCleanup=()=>{
    win.cancelAnimationFrame(frame); doc.removeEventListener('mousemove',move);
    doc.documentElement.removeEventListener('mouseleave',hide);
    win.removeEventListener('blur',hide); dot.remove();
  };
})();
</script>
""", height=0, scrolling=False)
# ===== END CURSOR =====


# category -> (words that show a channel covers it, lowest share needed, topics)
CATEGORIES = {
    "Skincare": ("skin|sunscreen|spf|acne|face|serum|moistur|स्किन|त्वचा|चेहर|ତ୍ୱଚା|ମୁହଁ", 0.10,
                 {"Sunscreen": "sunscreen|spf|सनस्क्रीन", "Acne": "acne|pimple|पिंपल|मुहांस",
                  "Serums": "serum|niacinamide|vitamin c", "Moisturiser": "moistur|cream|क्रीम",
                  "Glow": "glow|bright|निखार"}),
    "Fitness": ("fitness|gym|workout|exercise|protein|yoga|muscle|fat loss|weight|फिटनेस|जिम", 0.0,
                {"Gym": "gym|muscle|जिम", "Home workout": "home workout|exercise|व्यायाम",
                 "Weight loss": "weight loss|fat loss|वजन", "Protein": "protein|whey|प्रोटीन",
                 "Yoga": "yoga|योग"}),
    "Food": ("food|recipe|restaurant|cook|eat|taste|thali|biryani|खाना|रेसिपी", 0.0,
             {"Recipes": "recipe|cook|रेसिपी", "Street food": "street food|chaat",
              "Restaurants": "restaurant|cafe|dhaba", "Biryani": "biryani|बिरयानी",
              "Sweets": "sweet|dessert|cake|मिठाई"}),
    "Drinks": ("drink|juice|tea|coffee|chai|shake|beverage|soda|cola|चाय|जूस", 0.0,
               {"Energy drinks": "energy drink|red bull|sting", "Tea": r"\btea\b|chai|चाय",
                "Coffee": "coffee|कॉफी", "Juice": "juice|जूस",
                "Shakes": "shake|smoothie|शेक"}),
}
# words in the manager's goal that point to a category (first match wins)
GOAL_WORDS = [("Drinks", r"energy drink|soft drink|juice|soda|cola|coffee|\btea\b|chai"),
              ("Fitness", r"fitness|\bgym|workout|protein|yoga|supplement"),
              ("Drinks", r"drink|beverage"),
              ("Food", r"food|restaurant|recipe|snack|biryani|cafe|sweets"),
              ("Skincare", r"skin|sunscreen|spf|face ?wash|serum|acne|moisturi|cream")]
st.session_state.setdefault("category", "Skincare")
category = st.session_state.category
SKIN, MIN_FIT, TOPICS = CATEGORIES[category]

st.markdown("""<style>
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600;700&display=swap');
.stApp{background:radial-gradient(circle at 85% 8%,#3b1d8f55,transparent 40%),radial-gradient(circle at 5% 45%,#0b5cff33,transparent 35%),#050816;color:#eef1ff}
.stApp,.stApp p,.stApp button,.stApp input{font-family:Poppins,sans-serif}
.stApp:before{content:"";position:fixed;inset:0;pointer-events:none;background-image:radial-gradient(#7dd3fc66 1px,transparent 1.5px),radial-gradient(#c084fc55 1px,transparent 1.5px);background-size:170px 190px,260px 230px;animation:drift 60s linear infinite}
@keyframes drift{to{background-position:170px -380px,-260px 460px}}
@keyframes float{50%{transform:translateY(-8px)}}
@keyframes flow{to{background-position:300% 0}}
header[data-testid="stHeader"]{display:none}html{scroll-behavior:smooth}
.block-container{max-width:1180px;padding-top:1.2rem}
h2,h3{color:#eef1ff!important}
.nav{display:flex;flex-wrap:wrap;gap:22px;align-items:center;padding:8px 0 20px;border-bottom:1px solid #ffffff14}
.nav a{color:#c3caf0!important;text-decoration:none!important}.nav a:hover{color:#67e8f9!important}
.logo{font-weight:700;font-size:1.25rem;margin-right:auto}
.logo i{display:inline-block;width:28px;height:28px;margin-right:10px;vertical-align:-6px;border-radius:50%;background:conic-gradient(#7c3aed,#22d3ee,#7c3aed);box-shadow:0 0 18px #7c3aed}
.nav .cta{background:linear-gradient(90deg,#7c3aed,#6366f1);color:#fff!important;padding:9px 20px;border-radius:99px;box-shadow:0 0 18px #6d28d977}
.badge{display:inline-block;border:1px solid #22d3ee77;color:#a5f3fc;border-radius:99px;padding:5px 14px;font-size:.8rem;margin-top:34px;box-shadow:0 0 14px #22d3ee33}
.title{font-size:clamp(2.2rem,4.6vw,3.7rem);font-weight:700;line-height:1.12;margin:18px 0}
.title span{background:linear-gradient(90deg,#c084fc,#22d3ee);-webkit-background-clip:text;color:transparent}
.sub{color:#b4bce0;max-width:48ch;line-height:1.7}
.glass,.card,[data-testid="stMetric"],[data-testid="stForm"]{background:#ffffff0a;backdrop-filter:blur(14px);border:1px solid #8b9cff33;border-radius:20px}
.glass{padding:22px;margin-top:30px}
.donut{width:180px;height:180px;border-radius:50%;margin:14px auto;display:grid;place-items:center}
.donut div{width:122px;height:122px;border-radius:50%;background:#0b1026;display:grid;place-items:center;text-align:center;font-weight:600}
.row{display:flex;gap:10px;justify-content:space-between;text-align:center;font-size:.78rem;color:#aab3da}
.row b{display:block;color:#fff;font-size:.98rem}
.chip{flex:1;background:#7c3aed22;border:1px solid #7c3aed55;border-radius:14px;padding:9px;margin-top:14px;animation:float 5s ease-in-out infinite}
.st-key-samples button{background:#ffffff0a;border:1px solid #8b9cff44;border-radius:18px;padding:20px;min-height:135px;color:#eef1ff;transition:.25s}
.st-key-samples button:hover{transform:translateY(-6px);border-color:#22d3ee;box-shadow:0 10px 30px #22d3ee22;color:#fff}
.st-key-samples button span[data-testid="stIconMaterial"]{color:#67e8f9;font-size:2rem}
[data-testid="stForm"]{padding:20px;border:2px solid transparent;background:linear-gradient(#0b1026,#0b1026) padding-box,linear-gradient(90deg,#7c3aed,#6366f1,#22d3ee,#7c3aed) border-box;background-size:100%,300%;animation:flow 8s linear infinite}
.stTextArea textarea{background:#050816;color:#fff;font-size:1.05rem}
.stButton button,.stFormSubmitButton button{border-radius:14px;font-weight:600}
.stFormSubmitButton button{background:linear-gradient(90deg,#7c3aed,#6366f1,#0891b2);color:#fff;border:0;box-shadow:0 0 20px #6d28d966}
[data-testid="stMetric"]{padding:16px}[data-testid="stMetric"] *{color:#eef1ff!important}
.ribbon{display:flex;height:46px;border-radius:14px;overflow:hidden;gap:2px}
.ribbon div{display:grid;place-items:center;color:#050816;font-weight:700;font-size:.75rem;overflow:hidden}
.card{padding:18px;margin-bottom:14px;border-left:4px solid #22d3ee;transition:.25s}
.card:hover{transform:translateY(-4px)}.card.trial{border-left-color:#c084fc}
.card small{color:#aab3da}.price{float:right;color:#67e8f9;font-weight:600;font-size:1.15rem}
.warn{color:#d8b4fe;font-size:.82rem}
.st-key-samples button,.st-key-samples button>div,.st-key-samples button>div>span{flex-direction:column!important;align-items:flex-start!important;gap:8px;text-align:left}
.st-key-samples button *{white-space:normal!important;overflow:visible!important;text-overflow:clip!important}
.st-key-search{width:52px!important;overflow:hidden;transition:width .35s cubic-bezier(.3,1.3,.5,1)}
.st-key-search:focus-within,.st-key-search:has(input:not(:placeholder-shown)){width:300px!important}
.st-key-send button{background:linear-gradient(90deg,#7c3aed,#6366f1,#0891b2);color:#fff;border:0;box-shadow:0 0 20px #6d28d966;transition:transform .2s ease-out}
.skel{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:14px}
.skel i{height:110px;border-radius:20px;background:linear-gradient(100deg,#ffffff0a 30%,#ffffff22 50%,#ffffff0a 70%);background-size:300% 100%;animation:shim 1.2s linear infinite}
@keyframes shim{from{background-position:100% 0}to{background-position:0 0}}
.st-key-fxtabs [role="tablist"]{position:relative;gap:6px;isolation:isolate}
.st-key-fxtabs [role="tab"]{padding:6px 18px;position:relative;z-index:1}
.st-key-fxtabs [role="tab"][aria-selected="true"] *{color:#fff!important}
.st-key-fxtabs [data-baseweb="tab-highlight"],.st-key-fxtabs [data-baseweb="tab-border"]{display:none}
.fx-pill{position:absolute;top:0;left:0;height:100%;border-radius:99px;z-index:0;background:linear-gradient(90deg,#7c3aed,#6366f1);transition:transform .35s cubic-bezier(.3,1.25,.5,1),width .35s}
.guide{display:flex;gap:16px;align-items:center;margin:8px 0 16px}
.bot{flex:none;width:58px;height:52px;border-radius:20px;background:linear-gradient(140deg,#8b5cf6,#22d3ee);position:relative;box-shadow:0 0 22px #7c3aed88;animation:float 4s ease-in-out infinite}
.bot:before{content:"";position:absolute;left:9px;right:9px;top:13px;height:22px;border-radius:11px;background:#0b1026}
.bot:after{content:"";position:absolute;left:19px;top:20px;width:7px;height:7px;border-radius:50%;background:#67e8f9;box-shadow:13px 0 #67e8f9;animation:blink 4s infinite}
.bot i{position:absolute;left:25px;top:-9px;width:9px;height:9px;border-radius:50%;background:#22d3ee;box-shadow:0 0 10px #22d3ee}
.say{position:relative;background:linear-gradient(120deg,#7c3aed2e,#0891b21f);border:1px solid #8b9cff55;border-radius:18px;padding:12px 18px;line-height:1.6;animation:pop .5s cubic-bezier(.3,1.4,.5,1)}
.say:before{content:"";position:absolute;left:-7px;top:50%;width:12px;height:12px;background:#1d1547;border-left:1px solid #8b9cff55;border-bottom:1px solid #8b9cff55;transform:translateY(-50%) rotate(45deg)}
.say b{color:#67e8f9}
@keyframes blink{46%,50%{transform:scaleY(1)}48%{transform:scaleY(.1)}}
@keyframes pop{from{opacity:0;transform:scale(.85)}}
/* liquid glass: violet and cyan */
.stApp{background:radial-gradient(circle at 12% 18%,#7c3aed55,transparent 32%),radial-gradient(circle at 88% 30%,#06b6d455,transparent 30%),radial-gradient(circle at 55% 92%,#7c3aed44,transparent 38%),#070716;background-attachment:fixed}
.glass,.card,.say,[data-testid="stMetric"],.st-key-ask,.st-key-samples button,[data-testid="stAlert"],[data-testid="stExpander"],.nav{
 background:linear-gradient(135deg,#ffffff1f,#ffffff08 40%,#ffffff05 70%,#22d3ee14)!important;
 backdrop-filter:blur(22px) saturate(180%);-webkit-backdrop-filter:blur(22px) saturate(180%);
 border:1px solid #ffffff2e!important;border-radius:26px!important;
 box-shadow:inset 0 1px 1px #ffffff66,inset 0 -8px 20px #22d3ee12,0 18px 40px #00000055}
.nav{padding:12px 22px;border-radius:99px!important}
.st-key-ask{padding:20px}
.card,.glass,.st-key-samples button{transition:transform .35s,box-shadow .35s}
.card:hover,.glass:hover{transform:perspective(900px) rotateX(3deg) translateY(-6px);box-shadow:inset 0 1px 1px #ffffff88,0 28px 55px #7c3aed44}
.card{border-left:4px solid #22d3ee!important}.card.trial{border-left-color:#8b5cf6!important}
.stButton button{border-radius:99px;border:1px solid #ffffff33;background:linear-gradient(135deg,#8b5cf655,#22d3ee33);color:#fff;box-shadow:inset 0 1px 1px #ffffff66}
.st-key-samples button{border-radius:26px!important}
@media(prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}
</style>""", unsafe_allow_html=True)


# ===== PAISAPILOT MOTION (runs before the no-budget st.stop) =====
st.markdown("""
<style>
@keyframes ppAurora {
  0%,100% { background-position: 0% 50%, 100% 50%, 50% 100%; }
  50% { background-position: 100% 15%, 0% 85%, 50% 0%; }
}
@keyframes ppStars {
  from { background-position: 0 0, 0 0; }
  to { background-position: 170px -380px, -260px 460px; }
}
@keyframes ppMascot {
  0%,100% { transform: translateY(0) rotate(-2deg); }
  50% { transform: translateY(-7px) rotate(2deg); }
}
@keyframes ppPulse {
  0%,100% { box-shadow: 0 0 12px #8b5cf677; }
  50% { box-shadow: 0 0 28px #22d3ee99; }
}
@keyframes ppShine {
  0%,55% { transform: translateX(-150%) skewX(-18deg); opacity: 0; }
  65% { opacity: .35; }
  85%,100% { transform: translateX(350%) skewX(-18deg); opacity: 0; }
}
.stApp {
  background-image: radial-gradient(ellipse at 15% 20%, #7135c480, transparent 45%),
    radial-gradient(ellipse at 85% 30%, #06b6d46b, transparent 42%),
    radial-gradient(ellipse at 50% 90%, #6530bd66, transparent 45%) !important;
  background-color: #070716 !important;
  background-size: 180% 180% !important;
  animation: ppAurora 16s ease-in-out infinite !important;
}
.stApp:before { animation: ppStars 35s linear infinite !important; }
.guide img { animation: ppMascot 3s ease-in-out infinite; }
.logo i { animation: ppPulse 3s ease-in-out infinite; }
.st-key-samples button, .nav .cta, .st-key-send button {
  position: relative; overflow: hidden;
  transition: transform .25s ease, box-shadow .25s ease !important;
}
.st-key-samples button::after, .nav .cta::after, .st-key-send button::after {
  content: ""; position: absolute; top: 0; left: 0; width: 30%; height: 100%;
  pointer-events: none; background: linear-gradient(90deg, transparent, #ffffff66, transparent);
  animation: ppShine 5s ease-in-out infinite;
}
.st-key-samples button:hover, .nav .cta:hover, .st-key-send button:hover {
  transform: translateY(-5px); box-shadow: 0 0 25px #22d3ee66 !important;
}
@media (prefers-reduced-motion: reduce) {
  .stApp, .stApp:before, .guide img, .logo i,
  .st-key-samples button::after, .nav .cta::after, .st-key-send button::after {
    animation: none !important;
  }
}
</style>
""", unsafe_allow_html=True)

# ===== SMOOTH ENTRANCE TRANSITIONS (CSS only, to undo delete this block) =====
st.markdown("""<style>
@keyframes ppRise { from { opacity:0; translate:0 22px; } }
@keyframes ppGrow { from { opacity:0; transform:scaleX(0); } }
.title, .sub, .badge, .glass, [data-testid="stMetric"], .st-key-samples button, [data-testid="stAlert"] {
  animation: ppRise .7s cubic-bezier(.22,1,.36,1) backwards;
}
.sub { animation-delay:.1s; }
.glass { animation-delay:.15s; }
[data-testid="stColumn"]:nth-child(2) [data-testid="stMetric"] { animation-delay:.1s; }
[data-testid="stColumn"]:nth-child(3) [data-testid="stMetric"] { animation-delay:.2s; }
.ribbon div { transform-origin:left; animation: ppGrow .8s cubic-bezier(.22,1,.36,1) backwards; }
.card { animation: ppRise .7s cubic-bezier(.22,1,.36,1) backwards; }
@supports (animation-timeline: view()) {
  .card { animation: ppRise linear both; animation-timeline: view(); animation-range: entry 0% entry 70%; }
}
.stButton button:active, .stFormSubmitButton button:active { scale:.95; }
@media (prefers-reduced-motion: reduce) {
  .title, .sub, .badge, .glass, .card, .ribbon div, [data-testid="stMetric"],
  .st-key-samples button, [data-testid="stAlert"] { animation:none !important; }
}
</style>""", unsafe_allow_html=True)

# ===== COLOUR THEME (delete this block to undo) =====
st.html("""<style>
html { --bg:#790B13; --bg2:#4d060c; --text:#FFF0DC; --soft:#f1d9c4;
       --accent:#FFF0DC; --on:#790B13; --panel:#fff0dc14; --line:#fff0dc44; }
html.pp-light { --bg:#E5E8CE; --bg2:#d5dbbb; --text:#243522; --soft:#43563f;
       --accent:#46603f; --on:#f6f8e8; --panel:#78957524; --line:#78957588; }
html.pp-light, html.pp-light img { filter:none!important; }

html body .stApp { background-color:var(--bg)!important;
  background-image:radial-gradient(ellipse at 15% 20%,var(--bg2),transparent 45%),
   radial-gradient(ellipse at 85% 30%,var(--panel),transparent 42%),
   radial-gradient(ellipse at 50% 90%,var(--bg2),transparent 45%)!important; }
html body .stApp::before { background-image:radial-gradient(var(--line) 1px,transparent 1.5px),
   radial-gradient(var(--line) 1px,transparent 1.5px)!important; }

html body .stApp, html body .stApp :is(p,h1,h2,h3,label,li,b),
html body [role="dialog"] :is(p,h2,b), html body [data-testid="stPopoverBody"] p,
html body [data-testid="stMetric"] * { color:var(--text)!important; }
html body :is(.sub,.row,.card small,.warn,.nav a,.st-key-side a,[data-testid="stCaptionContainer"] p) { color:var(--soft)!important; }
html body :is(.price,.say b,.row b) { color:var(--accent)!important; }
html body .title span { background:none!important; color:var(--accent)!important; opacity:.85; }
html body .badge { border-color:var(--accent)!important; color:var(--accent)!important; box-shadow:none!important; }

html body :is(.glass,.card,.say,.nav,.chip,[data-testid="stMetric"],.st-key-ask,.st-key-samples button,
  [data-testid="stAlert"],[data-testid="stExpander"]) {
  background:var(--panel)!important; border-color:var(--line)!important; }
html body [data-testid="stAlert"] * { background-color:transparent!important; }
html body .card { border-left-color:var(--accent)!important; }
html body .card.trial { border-left-color:#789575!important; }
html body .say::before { background:var(--bg)!important; border-color:var(--line)!important; }
html body .donut div { background:var(--bg)!important; }

html body :is(.stTextArea textarea,.stTextInput input) { background:var(--bg2)!important; color:var(--text)!important; }
html body :is(.st-key-side,[role="dialog"],[data-testid="stPopoverBody"],#pp-menu,#pp-theme) {
  background:var(--bg2)!important; color:var(--text)!important; border-color:var(--line)!important; }
html body .stButton button { background:var(--panel)!important; border-color:var(--line)!important; }
html body :is(.nav .cta,.st-key-send button,.fx-pill) { background:var(--accent)!important; box-shadow:none; }
html body .stApp :is(.nav .cta,.st-key-send button,.st-key-send button p,[role="tab"][aria-selected="true"] *) { color:var(--on)!important; }
html body .logo i { background:conic-gradient(var(--accent),#789575,var(--accent))!important; }
</style>""")

# ===== COLOUR MIX (delete this block to undo) =====
st.html("""<style>
html { --card:#FFF0DC; --ink:#790B13; --c1:#790B13; --c2:#d9534f; --c3:#e0a100; --c4:#789575; --c5:#d98c6a; }
html.pp-light { --card:#46603f; --ink:#f6f8e8; --c1:#E5E8CE; --c2:#b7cc8f; --c3:#e0b040; --c4:#f0c9a0; --c5:#8fbf9f; }
html body .stApp :is(.glass,.card,.st-key-samples button,[data-testid="stMetric"]) {
  background:var(--card)!important; border-color:var(--card)!important; }
html body .stApp :is(.glass,.card,.st-key-samples button,[data-testid="stMetric"]) *:not([style*="color:"]) {
  color:var(--ink)!important; }
html body .stApp .glass .donut div { background:var(--card)!important; }
html body .stApp .glass .chip { background:#78957533!important; border-color:#78957577!important; }
html body .stApp .card { border-left:6px solid var(--c3)!important; }
html body .stApp .card.trial { border-left-color:var(--c4)!important; }
html body .stApp [data-testid="stCaptionContainer"] { opacity:1!important; }
</style>""")


# ===== READABILITY & TYPOGRAPHY =====
# Separate font families for display, interface and numeric information.
st.html("""<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500;600&display=swap');
html body .stApp {font-family:'DM Sans',Arial,sans-serif!important;}
html body .stApp :is(p,label,li,textarea,input,button,select),
html body [role="dialog"] :is(p,button,input,textarea),
html body [data-testid="stPopoverBody"] :is(p,button) {font-family:'DM Sans',Arial,sans-serif!important;}
html body .stApp :is(.title,.logo,h1,h2,h3),
html body [role="dialog"] :is(h1,h2,h3) {font-family:'Space Grotesk',Arial,sans-serif!important;}
html body .stApp :is(.price,.row b,[data-testid="stMetricValue"]),
html body .stApp .donut {font-family:'IBM Plex Mono',Consolas,monospace!important;}
/* Opaque navigation prevents content showing through the links. */
html body .stApp .nav {
 background:#fff0dc!important; border:1px solid #d6bca8!important;
 backdrop-filter:none!important; -webkit-backdrop-filter:none!important;
 box-shadow:0 8px 24px #0003!important; gap:clamp(10px,2vw,26px)!important;
}
html.pp-light body .stApp .nav {background:#46603f!important;border-color:#789575!important;}
html body .stApp .nav :is(a,.logo) {color:#790b13!important;font-size:1.12rem!important;font-weight:700!important;opacity:1!important;}
html.pp-light body .stApp .nav :is(a,.logo) {color:#f6f8e8!important;}
html body .stApp .nav a.cta {background:#790b13!important;color:#fff0dc!important;padding:10px 18px!important;}
html.pp-light body .stApp .nav a.cta {background:#f6f8e8!important;color:#243522!important;}
html body .stApp .nav a:hover {text-decoration:underline!important;}
html body .stApp :is(.say,.sub,.card,.glass,.st-key-samples button,.st-key-ask) {font-size:1.05rem!important;line-height:1.55!important;}
html body .stApp :is(.say,.sub,.card,.glass,.st-key-samples button,.st-key-ask) :is(p,li,label,small) {font-size:1rem!important;line-height:1.55!important;}
html body .stApp .st-key-samples button {min-height:92px!important;}
html body .stApp .st-key-samples button p {font-weight:600!important;}
html body .stApp .stTextArea textarea, html body .stApp .stTextInput input {font-size:1.08rem!important;line-height:1.5!important;}
html body .stApp :is(.badge,.row,.warn,[data-testid="stCaptionContainer"] p) {font-size:.95rem!important;}
html body [role="dialog"] :is(p,label,button),html body [data-testid="stPopoverBody"] :is(p,label,button) {font-size:1rem!important;}
@media(max-width:700px){html body .stApp .nav {gap:10px!important;} html body .stApp .nav :is(a,.logo){font-size:.95rem!important;}}
</style>""")

@st.cache_data
def load(category):
    t = pd.read_csv("test_predictions.csv")
    v = pd.read_csv("videos.csv")
    t, v = t[t.category.str.lower() == category.lower()].copy(), v[v.category.str.lower() == category.lower()].copy()
    t["published"] = pd.to_datetime(t["published"], utc=True)
    v["published"] = pd.to_datetime(v["published"], utc=True)
    today = t["published"].min()  # the past date we treat as "today"

    # Trend Scout: share of titles, last 60 days against the 60 before
    age = (today - v["published"]).dt.days
    now, before = v[(age > 0) & (age <= 60)], v[(age > 60) & (age <= 120)]
    trends = {}
    for name, words in TOPICS.items():
        a = now.title.str.contains(words, case=False).mean()
        b = before.title.str.contains(words, case=False).mean()
        trends[name] = float(np.nan_to_num(a - b))
    rising = [k for k, x in sorted(trends.items(), key=lambda i: -i[1]) if x > 0][:2]
    rising_words = "|".join(TOPICS[k] for k in rising) or "a^"  # matches nothing

    first = t.sort_values("published").groupby("creator").head(1).copy()
    rows = []
    for _, r in first.iterrows():
        h = v[(v.creator == r.creator) & (v.published < r.published)]
        titles = " ".join(h.title.astype(str))
        odia = len(re.findall("[\u0B00-\u0B7F]", titles))
        hindi = len(re.findall("[\u0900-\u097F]", titles))
        letters = max(len(re.findall(r"[A-Za-z]", titles)) + odia + hindi, 1)
        language = ("Odia" if odia / letters > 0.15 else
                    "Hindi" if hindi / letters > 0.15 else "English or romanised")
        rows.append((h.title.str.contains(SKIN, case=False).mean(),
                     (h.likes / h.views.replace(0, np.nan)).median(),
                     h.title.str.contains(rising_words, case=False).mean(), language))
    first[["fit", "rate", "trend", "language"]] = pd.DataFrame(rows, index=first.index)
    lo, hi = first.rate.quantile([0.05, 0.95])
    first["flag"] = (first.rate < lo) | (first.rate > hi)
    first["subs"] = first.subscribers_now.fillna(first.subscribers_now.median())
    first["price"] = (first.subs * 0.10).clip(5000, 200000)  # SIMULATED
    for c in ["low", "mid", "high"]:
        first[c] = np.expm1(first[c].clip(lower=0))
    first["score"] = (first.low / first.price * (1 + 0.2 * first.trend.fillna(0))
                      * np.where(first.flag, 0.5, 1))
    return first, trends, rising, today


data, trends, rising, today = load(category)
s = st.session_state
for key, value in {"budget": None, "excluded": [], "language": None,
                   "approved": False, "reveal": False, "reply": "",
                   "keywords": (), "avoid": (), "pending": None, "last": None}.items():
    s.setdefault(key, value)


def get_key():
    try:  # online: the key is kept in Streamlit secrets
        return st.secrets["GEMINI_API_KEY"]
    except Exception:  # on your laptop: the key file
        with open("gemini_key.txt", encoding="utf-8-sig") as f:
            return f.read().strip()


@st.cache_data(show_spinner=False)
def ai_read(text):
    return ask_gemini(text, get_key())


def title_share(words):
    return creator_share(words, category)


@st.cache_data
def creator_share(words, category):
    """Share of each creator's earlier titles that mention any of the words."""
    v = pd.read_csv("videos.csv")
    v["published"] = pd.to_datetime(v["published"], utc=True)
    pattern = "|".join(re.escape(w) for w in words)
    return pd.Series({i: v[(v.creator == r.creator) & (v.published < r.published)]
                      .title.str.contains(pattern, case=False).mean()
                      for i, r in data.iterrows()}).fillna(0)


def product_topic():
    """The product topic named in the AI's words, if it is one we know."""
    text = " ".join(s.keywords)
    for name, words in TOPICS.items():
        if re.search(words, text, re.I):
            return name
    return None


def covered(topic):
    """Share of each creator's earlier titles that are about this topic."""
    return title_share(tuple(TOPICS[topic].split("|")))


def eligible(excluded):
    pool = data[(data.fit >= MIN_FIT) & ~data.creator.isin(excluded)]
    if s.language:
        pool = pool[pool.language == s.language]
    if s.get("no_flags"):
        pool = pool[~pool.flag]
    if s.avoid:
        pool = pool[title_share(s.avoid).loc[pool.index] <= 0.10]
    topic = product_topic()
    pool = pool.assign(covered=covered(topic).loc[pool.index] > 0 if topic else True)
    if s.keywords:  # creators who have covered this product rank higher
        pool = pool.assign(score=pool.score * (1 + 5 * title_share(s.keywords).loc[pool.index]))
    return pool


def pick(order, budget, excluded):
    spent, chosen = 0, []
    for i, r in eligible(excluded).sort_values(["covered", order], ascending=False).iterrows():
        if r.price <= 0.2 * budget and spent + r.price <= budget:
            chosen.append(i)
            spent += r.price
    return data.loc[chosen].assign(covered=eligible(excluded).loc[chosen, "covered"])


def with_stages(plan, budget):
    plan, spent, stage = plan.copy(), 0, []
    for price in plan.price:
        trial = spent + price <= 0.3 * budget
        stage.append("Trial" if trial else "Release later")
        spent += price if trial else 0
    plan["stage"] = stage
    return plan


def find_budget(text):
    text = text.lower().replace(",", "")
    m = re.search(r"(\d+(\.\d+)?)\s*(lakh|lac)", text)
    if m:
        return float(m.group(1)) * 100000
    m = re.search(r"\d{5,}", text)
    return float(m.group()) if m else None


def why_not(name):
    row = data[data.creator == name]
    if row.empty:
        return "I don't have that creator."
    r = row.iloc[0]
    if name in set(pick("score", s.budget, s.excluded).creator):
        return (f"{name} is in the plan: price ₹{r.price:,.0f} (simulated), likely range "
                f"{r.low:,.0f} to {r.high:,.0f} views, {category.lower()} words in {r.fit:.0%} of past titles.")
    if name in s.excluded:
        return f"You removed {name}."
    if s.language and r.language != s.language:
        return f"{name} mostly titles videos in {r.language}, not {s.language}."
    if r.fit < MIN_FIT:
        return f"{name}: only {r.fit:.0%} of past titles are about {category.lower()}."
    if r.price > 0.2 * s.budget:
        return f"{name} costs ₹{r.price:,.0f} (simulated), above the 20% cap per creator."
    note = " Their like rate is unusual, so I marked them down." if r.flag else ""
    return (f"{name}: cautious estimate {r.low:,.0f} views for ₹{r.price:,.0f}. "
            f"Other creators ranked higher for the money.{note}")


def handle(text):
    """Budget and language changes. Code reads these, never the AI."""
    budget = find_budget(digits(text))
    language = None
    if re.search("odia|odisha", text, re.I):
        language = "Odia"
    elif re.search("hindi", text, re.I):
        language = "Hindi"
    if re.search("all language|any language", text, re.I):
        s.language = None
        s.reply = "Now using all languages."
    elif budget or language:
        if budget:
            s.budget = budget
        note = ""
        if language:
            count = (data[data.fit >= MIN_FIT].language == language).sum()
            s.language = language if count >= 3 else None
            note = (f" Using {count} {language} creators." if count >= 3 else
                    f" I only have {count} {language} {category.lower()} creators, too few, so I used all.")
        if not s.budget:
            s.reply = "What is your budget?" + note
            return
        s.reply = f"Here is your plan for ₹{s.budget:,.0f}." + note
    else:
        s.reply = "Tell me a budget or a product, or ask about a creator."
        return
    s.approved = s.reveal = False


def reset():
    for key, value in {"budget": None, "excluded": [], "language": None, "approved": False,
                       "reveal": False, "reply": "", "keywords": (), "avoid": (), "last": None}.items():
        s[key] = value


def which_creator(brief):
    """Turn what the manager meant into one creator. Our code does the choosing."""
    if brief["creator_number"] is not None:
        return f"Creator_{brief['creator_number']}"
    if brief["which"] == "last":
        return s.last
    if not brief["which"] or not s.budget:
        return None
    plan = pick("score", s.budget, s.excluded)
    if plan.empty:
        return None
    column = "price" if brief["which"] in ("most_expensive", "cheapest") else "mid"
    biggest = brief["which"] in ("most_expensive", "most_views")
    return plan.loc[plan[column].idxmax() if biggest else plan[column].idxmin()].creator


def act(brief, text):
    action = brief["action"]
    if action == "reset":
        reset()
        s.reply = "Started over. What are you launching?"
    elif action == "approve":
        s.approved = bool(s.budget)
        s.reply = ("Plan approved. Open the Time Machine tab to check it." if s.budget
                   else "There is no plan yet. Tell me your budget.")
    elif action in ("why", "remove", "restore"):
        name = which_creator(brief)
        if name is None or data[data.creator == name].empty:
            s.reply = "Which creator do you mean? Give me the number, for example 'Creator 5'."
            return
        s.last = name
        if action == "why":
            s.reply = why_not(name) if s.budget else "There is no plan yet. Tell me your budget."
            return
        if action == "remove" and name not in s.excluded:
            s.excluded.append(name)
            s.reply = f"Removed {name} and planned again."
        elif action == "restore" and name in s.excluded:
            s.excluded.remove(name)
            s.reply = f"{name} can be picked again."
        else:
            s.reply = f"Nothing to change for {name}."
            return
        s.approved = s.reveal = False
    elif action == "change":
        handle(text)
    elif action == "goal":
        if find_budget(digits(text)) or re.search("odia|odisha|hindi|language", text, re.I):
            handle(text)
        else:
            s.reply = "Updated your plan." if s.budget else "What is your budget?"
        if brief["keywords"]:
            s.keywords, s.avoid = tuple(brief["keywords"]), tuple(brief["avoid"])
        elif brief["avoid"]:
            s.avoid = tuple(brief["avoid"])
        else:
            return
        s.approved = s.reveal = False
        audience = f" for {brief['audience']}" if brief["audience"] else ""
        s.reply += (f"  \nI read this as: {brief['product'] or 'your product'}{audience}. "
                    f"Favouring titles about: {', '.join(s.keywords) or category.lower()}. "
                    f"Avoiding: {', '.join(s.avoid) or 'nothing'}.")
    else:
        s.reply = "I can plan a budget, explain a creator choice, remove a creator or approve the plan."


# ===== Persistent glass sidebar: actual navigation element =====
st.html("""<style>
[data-testid="stElementContainer"]:has(.nav) {
 position:fixed!important; left:20px!important; top:50%!important; bottom:auto!important; right:auto!important;
 transform:translateY(-50%)!important; width:232px!important; height:auto!important; z-index:99990!important;
 margin:0!important; padding:0!important; overflow:visible!important;
}
html body .stApp .nav {
 display:flex!important; flex-direction:column!important; align-items:stretch!important; gap:8px!important;
 box-sizing:border-box!important; width:232px!important; padding:18px 12px!important; border-radius:24px!important;
 background:rgba(65,12,25,.72)!important; border:1px solid rgba(255,235,220,.45)!important;
 backdrop-filter:blur(24px) saturate(150%)!important; -webkit-backdrop-filter:blur(24px) saturate(150%)!important;
 box-shadow:0 12px 36px #0004,inset 0 1px 1px #fff5!important;
}
html.pp-light body .stApp .nav {background:rgba(43,65,39,.72)!important;}
html body .stApp .nav .logo {display:flex!important; align-items:center!important; gap:10px!important; margin:0!important; padding:8px 10px 16px!important; border-bottom:1px solid #ffffff55; font:700 26px/1.3 'Space Grotesk',Arial,sans-serif!important; color:#fff8ef!important;}
html body .stApp .nav a {display:flex!important; align-items:center!important; gap:12px!important; padding:12px 10px!important; border-radius:12px!important; color:#fff8ef!important; font:600 22px/1.35 'DM Sans',Arial,sans-serif!important; text-decoration:none!important; opacity:1!important; text-shadow:0 1px 3px #0009!important;}
html body .stApp .nav a:hover,html body .stApp .nav a:focus-visible {background:#ffffff30!important;}
html body .stApp .nav a.cta {background:#ffffff25!important; border:1px solid #ffffff66!important; color:#fff8ef!important; box-shadow:none!important;}
html body .stApp .nav .nav-icon {display:inline!important; font-size:24px!important;}
html body .stApp :is(.sub,.say,.card,.glass,.st-key-samples button,.st-key-ask),
html body .stApp :is(.sub,.say,.card,.glass,.st-key-samples button,.st-key-ask) :is(p,li,label,small) {font-size:22px!important; line-height:1.55!important;}
html body .stApp .stTextArea textarea,html body .stApp .stTextInput input {font-size:24px!important; line-height:1.5!important;}
@media(min-width:901px) {html body .stApp .block-container {box-sizing:border-box!important; max-width:none!important; padding-left:270px!important; padding-right:32px!important;}}
@media(max-width:900px) {
 [data-testid="stElementContainer"]:has(.nav) {top:auto!important; bottom:12px!important; left:50%!important; transform:translateX(-50%)!important; width:max-content!important; max-width:96vw!important;}
 html body .stApp .nav {width:auto!important; flex-direction:row!important; padding:6px!important; gap:3px!important;}
 html body .stApp .nav .logo,html body .stApp .nav a span:not(.nav-icon) {display:none!important;}
 html body .stApp .nav a {padding:10px!important;}
 html body .stApp .block-container {padding-bottom:100px!important;}
}
</style>""")

st.markdown('<div class="nav" role="navigation" aria-label="Main navigation"><span class="logo"><i></i>PaisaPilot</span><a href="#home" target="_self"><span class="nav-icon">⌂</span><span>Home</span></a><a href="#planner" target="_self"><span class="nav-icon">▤</span><span>Budget Planner</span></a><a href="#about" target="_self"><span class="nav-icon">ⓘ</span><span>About</span></a><a class="cta" href="#planner" target="_self"><span class="nav-icon">↗</span><span>Start Planning</span></a></div><div id="home"></div>', unsafe_allow_html=True)

st.html("""<script>
(() => {
 if (window.__fx) return; window.__fx = true;
 const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
 const pill = () => document.querySelectorAll('.st-key-fxtabs [role="tablist"]').forEach(list => {
   const tab = list.querySelector('[role="tab"][aria-selected="true"]'); if (!tab) return;
   let p = list.querySelector('.fx-pill');
   if (!p) { p = document.createElement('span'); p.className = 'fx-pill'; list.appendChild(p); }
   const w = tab.offsetWidth + 'px', t = 'translateX(' + tab.offsetLeft + 'px)';
   if (p.style.width !== w) p.style.width = w;
   if (p.style.transform !== t) {
     p.style.transform = t;
     p.animate([{scale: '1 1'}, {scale: '1.35 .72'}, {scale: '.92 1.08'}, {scale: '1 1'}], {duration: 600, easing: 'ease-out'});
   }
 });
 new MutationObserver(pill).observe(document.body, {subtree: true, childList: true, attributes: true, attributeFilter: ['aria-selected']});
 pill();
 let origin = null;
 document.addEventListener('click', e => {
   const trigger = e.target.closest('[data-testid="stPopover"] button');
   if (!trigger || calm) return;
   origin = trigger.getBoundingClientRect();
   let tries = 0;
   const grow = () => {
     const menu = document.querySelector('[data-testid="stPopoverBody"]');
     if (!menu) { if (++tries < 30) requestAnimationFrame(grow); return; }
     const box = menu.getBoundingClientRect();
     menu.style.transformOrigin = (origin.left + origin.width / 2 - box.left) + 'px ' + (origin.top + origin.height / 2 - box.top) + 'px';
     menu.animate([{scale: '.6', opacity: 0}, {scale: '1', opacity: 1}], {duration: 260, easing: 'cubic-bezier(.3,1.3,.5,1)'});
   };
   requestAnimationFrame(grow);
 }, true);
 if (calm) return;
 document.addEventListener('mousemove', e => {
   document.querySelectorAll('.st-key-send button, .nav .cta').forEach(b => {
     const r = b.getBoundingClientRect(), x = e.clientX - r.left - r.width / 2, y = e.clientY - r.top - r.height / 2;
     const near = Math.abs(x) < r.width / 2 + 50 && Math.abs(y) < r.height / 2 + 40;
     b.style.translate = near ? (x * .2) + 'px ' + (y * .3) + 'px' : '';
   });
 });
})();
</script>""", unsafe_allow_javascript=True)


# ===== 3 EFFECTS: glass top bar, theme wipe, dot trail (to undo delete this block) =====
st.html("""<style>
[data-testid="stElementContainer"]:has(.nav){position:sticky;top:3.75rem;z-index:999}
.nav{background:linear-gradient(135deg,#ffffff2b,#ffffff0a 45%,#22d3ee1f)!important;
 backdrop-filter:blur(14px) saturate(220%) brightness(1.15)!important;-webkit-backdrop-filter:blur(14px) saturate(220%) brightness(1.15)!important;
 box-shadow:inset 0 1px 1px #ffffffaa,inset 0 -1px 1px #ffffff44,inset 0 0 22px #a5f3fc22,0 14px 34px #00000066!important}
html.pp-light{filter:none!important}
html.pp-light img{filter:none!important}
#pp-theme{position:fixed;left:18px;bottom:18px;z-index:1000001;width:46px;height:46px;border-radius:50%;cursor:pointer;
 border:1px solid #ffffff55;background:#1b1f45cc;color:#fff;font-size:20px}
.st-key-fxtabs .fx-pill{transition:transform .55s cubic-bezier(.3,1.35,.5,1),width .55s!important}
.st-key-fxtabs .react-aria-SelectionIndicator{display:none!important}
#pp-dots{position:fixed;inset:0;width:100vw;height:100vh;pointer-events:none;z-index:1000000}
.donut{position:relative;isolation:isolate;background:none!important}
.donut::before{content:"";position:absolute;inset:0;border-radius:50%;z-index:-1;background:var(--slices);
 -webkit-mask:conic-gradient(#000 var(--sweep),#0000 0);mask:conic-gradient(#000 var(--sweep),#0000 0);
 transition:scale .35s cubic-bezier(.3,1.6,.5,1)}
.donut:hover::before{scale:1.07}
.donut.go0::before{animation:ppSweep0 1.5s cubic-bezier(.45,.05,.2,1) both}
.donut.go1::before{animation:ppSweep1 1.5s cubic-bezier(.45,.05,.2,1) both}
@keyframes ppSweep0{from{--sweep:0deg;scale:.72;rotate:-35deg}75%{scale:1.06}}
@keyframes ppSweep1{from{--sweep:0deg;scale:.72;rotate:-35deg}75%{scale:1.06}}
#pp-menu{position:fixed;left:16px;top:14px;z-index:1000002;width:44px;height:44px;border-radius:14px;border:1px solid #ffffff55;
 background:#1b1f45dd;color:#fff;font-size:20px}
.st-key-side{position:fixed!important;left:16px;top:70px;bottom:76px;width:290px!important;z-index:1000001;overflow-y:auto;
 flex-wrap:nowrap!important;padding:18px;border-radius:24px;border:1px solid #ffffff33;
 background:linear-gradient(160deg,#2a2468f2,#0d1430f5);backdrop-filter:blur(20px);
 box-shadow:inset 0 1px 1px #ffffff66,0 24px 60px #000000aa;
 transform:translateX(-125%);visibility:hidden;transition:transform .55s cubic-bezier(.3,1.25,.5,1),visibility .55s}
html.pp-side .st-key-side{transform:none;visibility:visible;animation:ppHover 6s ease-in-out infinite}
@keyframes ppHover{50%{translate:0 -7px}}
.st-key-side .stButton button{justify-content:flex-start;text-align:left;border-radius:14px;width:100%}
.st-key-side a{display:block;padding:6px 0;color:#c3caf0!important;text-decoration:none!important}
.st-key-side a:hover{color:#67e8f9!important}
::view-transition-old(root),::view-transition-new(root){animation:none;mix-blend-mode:normal}
</style>""")

st.html("""<script>
(() => {
  if (window.__pp6) return; window.__pp6 = true;
 let jumped = '0';
 new MutationObserver(() => {
   const mark = document.getElementById('pp-result');
   if (!mark || mark.dataset.n === jumped) return;
   jumped = mark.dataset.n;
   setTimeout(() => mark.scrollIntoView({behavior: 'smooth', block: 'start'}), 250);
 }).observe(document.body, {subtree: true, childList: true, attributes: true, attributeFilter: ['data-n']});
 try { CSS.registerProperty({name: '--sweep', syntax: '\\u003Cangle>', inherits: false, initialValue: '360deg'}); } catch (e) {}
 const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
 const root = document.documentElement;
 const btn = document.createElement('button');
 btn.id = 'pp-theme'; btn.textContent = '\u25D0'; btn.title = 'Light or dark mode';
 btn.setAttribute('aria-label', btn.title);
 document.body.appendChild(btn);
 btn.onclick = () => {
   const flip = () => root.classList.toggle('pp-light');
   if (!document.startViewTransition) { flip(); return; }
   const r = btn.getBoundingClientRect(), x = r.left + r.width / 2, y = r.top + r.height / 2;
   const far = Math.hypot(Math.max(x, innerWidth - x), Math.max(y, innerHeight - y));
   document.startViewTransition(flip).ready.then(() => root.animate(
     {clipPath: ['circle(0px at ' + x + 'px ' + y + 'px)', 'circle(' + far + 'px at ' + x + 'px ' + y + 'px)']},
     {duration: 700, easing: 'ease-in-out', pseudoElement: '::view-transition-new(root)'}));
 };
 document.addEventListener('change', e => {
   const box = e.target.closest('.st-key-no_flags');
   if (!box) return;
   const knob = box.querySelector('label > div') || box.querySelector('label');
   if (knob) knob.animate(
     [{transform: 'scale(1,1)'}, {transform: 'scale(1.45,.6)'}, {transform: 'scale(.8,1.25)'}, {transform: 'scale(1.1,.92)'}, {transform: 'scale(1,1)'}],
     {duration: 520, easing: 'ease-out'});
 }, true);
 const menu = document.createElement('button');
 menu.id = 'pp-menu'; menu.textContent = '\u2630'; menu.title = 'Recent searches';
 menu.setAttribute('aria-label', menu.title);
 document.body.appendChild(menu);
 menu.onclick = () => { const open = root.classList.toggle('pp-side'); menu.textContent = open ? '\u2715' : '\u2630'; };
 addEventListener('keydown', e => { if (e.key === 'Escape' && root.classList.contains('pp-side')) menu.click(); });

 if (!matchMedia('(pointer: fine)').matches) return;
 const c = document.createElement('canvas'); c.id = 'pp-dots'; document.body.appendChild(c);
 const g = c.getContext('2d'), LIFE = 450;
 let dots = [], running = false;
 const size = () => { c.width = innerWidth; c.height = innerHeight; };
 size(); addEventListener('resize', size);
 const draw = () => {
   const now = performance.now();
   g.clearRect(0, 0, c.width, c.height);
   dots = dots.filter(d => now - d.t < LIFE);
   for (const d of dots) {
     const k = 1 - (now - d.t) / LIFE;
     g.fillStyle = 'rgba(103,232,249,' + (0.8 * k) + ')';
     g.beginPath(); g.arc(d.x, d.y, 1 + 4 * k, 0, 7); g.fill();
   }
   running = dots.length > 0;
   if (running) requestAnimationFrame(draw);
 };
 addEventListener('mousemove', e => {
   dots.push({x: e.clientX, y: e.clientY, t: performance.now()});
   if (!running) { running = true; requestAnimationFrame(draw); }
 });
})();
</script>""", unsafe_allow_javascript=True)
from ui_fix import apply_ui_fix
apply_ui_fix()

PAISA_FACE = """<circle cx="22" cy="108" r="13" fill="#e8a735"/><circle cx="198" cy="108" r="13" fill="#e8a735"/><circle cx="110" cy="100" r="90" fill="#f7c149" stroke="#b9761d" stroke-width="5"/><circle cx="110" cy="100" r="75" fill="#fbd36a" stroke="#d2902a" stroke-width="4"/><path d="M97 28h28M97 39h28M97 28h8q13 0 13 11t-18 12h-3l21 20" fill="none" stroke="#a8641a" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/><g transform="translate(-10 0)"><g class="eye"><ellipse cx="90" cy="108" rx="19" ry="22" fill="#fff" stroke="#a8641a" stroke-width="3"/><circle cx="90" cy="111" r="13" fill="#1597a8"/><circle cx="90" cy="111" r="7" fill="#08243f"/><circle cx="85" cy="104" r="5" fill="#fff"/></g><g class="eye"><ellipse cx="150" cy="108" rx="19" ry="22" fill="#fff" stroke="#a8641a" stroke-width="3"/><circle cx="150" cy="111" r="13" fill="#1597a8"/><circle cx="150" cy="111" r="7" fill="#08243f"/><circle cx="145" cy="104" r="5" fill="#fff"/></g><path d="M72 78q18-14 34-2M134 76q18-12 34 2" fill="none" stroke="#173057" stroke-width="6" stroke-linecap="round"/><ellipse cx="68" cy="138" rx="12" ry="8" fill="#f5906a" opacity=".65"/><ellipse cx="172" cy="138" rx="12" ry="8" fill="#f5906a" opacity=".65"/><path d="M92 137Q120 186 148 137Q120 148 92 137Z" fill="#7a2618"/><path d="M98 141Q120 150 142 141L139 146Q120 154 101 146Z" fill="#fff"/></g>"""


def paisa(mood="idle"):
    # Each arm is shoulder > elbow > hand, nested, so the joints can never separate
    def line(a, b, colour, width):
        return f'<path d="M{a[0]} {a[1]}L{b[0]} {b[1]}" stroke="{colour}" stroke-width="{width}" stroke-linecap="round"/>'

    def arm(side, elbow, wrist, up):
        shoulder = (120 + 36 * side, 208)
        x, y = wrist
        d = -1 if up else 1
        fingers = [(-9, 19), (-1, 23), (8, 20)]
        hand = f'<circle cx="{x}" cy="{y + d * 2}" r="10.5" fill="#d9f6fc"/>'
        hand += "".join(line((x + dx * .4, y + d * 10), (x + dx, y + d * fy), "#ffd45e", 9) for dx, fy in fingers)
        hand += line((x - side * 6, y + d * 8), (x - side * 15, y + d * 13), "#ffd45e", 9)
        hand += f'<circle cx="{x}" cy="{y + d * 11}" r="11" fill="#ffd45e"/>'
        name = "r" if side > 0 else "l"
        return (f'<g class="s{name}" style="transform-origin:{shoulder[0]}px {shoulder[1]}px">{line(shoulder, elbow, "url(#t)", 21)}'
                f'<g class="e{name}" style="transform-origin:{elbow[0]}px {elbow[1]}px">{line(elbow, wrist, "url(#t)", 18)}{hand}'
                f'</g></g>'
                f'<circle cx="{shoulder[0]}" cy="{shoulder[1]}" r="13" fill="url(#t)"/>')

    down_l, down_r = ((60, 238), (64, 266), False), ((180, 238), (176, 266), False)
    up_l, up_r = ((42, 220), (26, 180), True), ((198, 220), (214, 180), True)
    left, right = {"wave": (down_l, up_r), "idle": (down_l, down_r), "think": (down_l, ((188, 240), (146, 190), True)),
                   "happy": (up_l, up_r), "success": (up_l, up_r), "warn": (down_l, up_r)}[mood]
    move = {"wave": ".sr{animation:s 1.4s ease-in-out infinite}.er{animation:e 1.4s ease-in-out infinite}",
            "think": ".er{animation:t 1.8s ease-in-out infinite}",
            "happy": ".el{animation:e 1s ease-in-out infinite reverse}.er{animation:e 1s ease-in-out infinite}",
            "success": ".all{animation:j .9s ease-in-out infinite}.el{animation:e .9s infinite reverse}.er{animation:e .9s infinite}",
            "warn": ".er{animation:t .7s ease-in-out infinite}", "idle": ""}[mood]
    extra = {"think": '<g fill="#67e8f9"><circle class="d" cx="204" cy="66" r="5"/><circle class="d" cx="218" cy="48" r="7"/><circle class="d" cx="231" cy="24" r="9"/></g>',
             "warn": '<circle cx="216" cy="62" r="19" fill="#8b5cf6"/><path d="M216 51v13M216 73v1" stroke="#fff" stroke-width="5" stroke-linecap="round"/>',
             "success": '<g class="d" fill="#67e8f9"><path d="M22 40l5 11 11 5-11 5-5 11-5-11-11-5 11-5z"/><path d="M218 70l4 9 9 4-9 4-4 9-4-9-9-4 9-4z"/></g>'}.get(mood, "")
    style = (".eye{transform-origin:120px 108px;animation:b 4s infinite}@keyframes b{0%,92%,100%{transform:scaleY(1)}95%{transform:scaleY(.08)}}"
             ".body{animation:r 3.2s ease-in-out infinite}@keyframes r{50%{transform:translateY(-2.5px)}}"
             "@keyframes s{50%{transform:rotate(-7deg)}}@keyframes e{0%,100%{transform:rotate(-10deg)}50%{transform:rotate(20deg)}}"
             "@keyframes t{50%{transform:rotate(6deg)}}@keyframes j{50%{transform:translateY(-10px)}}"
             ".d{animation:o 1.2s ease-in-out infinite}@keyframes o{50%{opacity:.25}}" + move +
             "@media(prefers-reduced-motion:reduce){*{animation:none!important}}")
    face = PAISA_FACE.replace('fill="#f7c149"', 'fill="url(#gold)"').replace('fill="#fbd36a"', 'fill="url(#face)"').replace('fill="#1597a8"', 'fill="url(#iris)"').replace('fill="#fff"', 'fill="url(#white)"')
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="-8 -6 256 330"><defs>'
           '<radialGradient id="gold" cx="28%" cy="20%" r="85%"><stop stop-color="#fff3ae"/><stop offset=".28" stop-color="#ffdb67"/><stop offset=".62" stop-color="#e9a323"/><stop offset="1" stop-color="#99500c"/></radialGradient>'
           '<radialGradient id="face" cx="32%" cy="22%" r="85%"><stop stop-color="#fff7bd"/><stop offset=".38" stop-color="#ffe58b"/><stop offset=".75" stop-color="#f7c54b"/><stop offset="1" stop-color="#d98a1d"/></radialGradient>'
           '<radialGradient id="iris" cx="30%" cy="25%" r="80%"><stop stop-color="#8ff8ff"/><stop offset=".55" stop-color="#18a7bb"/><stop offset="1" stop-color="#07516d"/></radialGradient>'
           '<radialGradient id="white" cx="30%" cy="20%" r="85%"><stop stop-color="#fff"/><stop offset=".65" stop-color="#fff"/><stop offset="1" stop-color="#c5d8e4"/></radialGradient>'
           '<linearGradient id="edge" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#fff0a1"/><stop offset=".4" stop-color="#e6a82c"/><stop offset="1" stop-color="#97500d"/></linearGradient>'
           '<linearGradient id="t" gradientUnits="userSpaceOnUse" x1="70" y1="190" x2="180" y2="285">'
           '<stop offset="0" stop-color="#36c5d8"/><stop offset="1" stop-color="#137a9c"/></linearGradient></defs>'
           f'<style>{style}</style><g class="all"><g class="body">'
           '<rect x="108" y="180" width="24" height="28" rx="9" fill="#e3a12c"/>'
           f'<g transform="translate(10 0)"><circle cx="116" cy="105" r="90" fill="url(#edge)" stroke="#985512" stroke-width="4"/><circle cx="113" cy="103" r="88" fill="url(#edge)"/>{face}<path d="M43 73 A78 78 0 0 1 98 24" fill="none" stroke="#fff3b5" stroke-width="5" stroke-linecap="round" opacity=".75"/></g>'
           '<g transform="translate(0 16)">'
           '<path d="M94 262h52l-3 34h-18l-5-22-5 22H97z" fill="#1d2f5e"/>'
           '<ellipse cx="103" cy="298" rx="15" ry="8" fill="#fff"/><ellipse cx="137" cy="298" rx="15" ry="8" fill="#fff"/>'
           '<path d="M106 186Q84 190 81 210L90 264Q120 274 150 264L159 210Q156 190 134 186Q120 196 106 186Z" fill="url(#t)"/>'
           '<path d="M106 185L120 198L108 207L98 190ZM134 185L120 198L132 207L142 190Z" fill="#eafcff" stroke="#8bd3e6" stroke-width="1.5" stroke-linejoin="round"/>'
           '<path d="M120 200v64" stroke="#0f6583" stroke-width="2"/><g fill="#fff"><circle cx="120" cy="216" r="3"/><circle cx="120" cy="233" r="3"/><circle cx="120" cy="250" r="3"/></g>'
           f'{arm(-1, *left)}{arm(1, *right)}</g></g></g>{extra}</svg>')
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode()).decode()


PAISA = paisa("idle")


def mascot(mood, text):
    st.markdown(f'<div class="guide"><img src="{paisa(mood)}" width="96" alt="Paisa" style="flex:none"><div class="say"><b>Paisa says:</b> {text}</div></div>', unsafe_allow_html=True)


@st.dialog("Meet Paisa", width="small")
def welcome():
    st.markdown(f'<div style="text-align:center"><img src="{paisa("wave")}" width="230" alt="Paisa waving"><div class="say"><b>Paisa says:</b> Hi! Welcome to PaisaPilot: spend it right, before you spend it.</div></div>', unsafe_allow_html=True)
    if st.button("Let\'s start", width="stretch"):
        st.rerun()


if not s.get("welcomed"):
    s.welcomed = True
    welcome()


def guide(text):
    st.caption(text.replace("<u>", "").replace("</u>", "").replace("<b>", "**").replace("</b>", "**"))


COLORS = [f"var(--c{i})" for i in range(1, 6)]
left, right = st.columns([1.15, 1], gap="large")
left.markdown(f'<span class="badge">AI-Powered Planning</span><div class="title">Spend Your <span>Creator Budget</span> Before You Regret It.</div><p class="sub">Say what you are launching and get a plan you can question, change and test. Planning as of {today:%d %B %Y}. Creator prices are simulated.</p>', unsafe_allow_html=True)
current = pick("score", s.budget, s.excluded) if s.budget else None
if current is not None and len(current):
    top = current.nlargest(4, "price")
    parts = list(zip(top.creator, top.price))
    if len(current) > 4:
        parts.append(("Others", current.price.sum() - top.price.sum()))
    label, total, spend = "Your plan", s.budget, current.price.sum()
    reach, per_rupee = current.mid.sum(), current.mid.sum() / spend
else:
    parts = [("Creator A", 250000), ("Creator B", 200000), ("Creator C", 180000), ("Creator D", 150000), ("Others", 140000)]
    label, total, spend, reach, per_rupee = "Example data", 1000000, 920000, 1800000, 1.96
start, stops = 0, []
for (name, value), color in zip(parts, COLORS):
    end = start + value / total * 100
    stops.append(f"{color} {start:.1f}% {end:.1f}%")
    start = end
stops.append(f"#00000018 {start:.1f}% 100%")
legend = "".join(f'<span><span style="color:{c}">&#9679;</span> {n}</span>' for (n, v), c in zip(parts, COLORS))
if s.get("slices") != stops:  # a changed plan replays the animation
    s.slices, s.sweep = list(stops), 1 - s.get("sweep", 1)
right.markdown(f'<div class="glass"><b>{label}</b><div class="donut go{s.sweep}" style="--slices:conic-gradient({",".join(stops)})"><div><span>&#8377;{total:,.0f}<br><small>budget</small></span></div></div><div class="row" style="flex-wrap:wrap">{legend}</div><div class="row" style="margin-top:14px"><span>Estimated spend<b>&#8377;{spend:,.0f}</b></span><span>Remaining<b>&#8377;{total - spend:,.0f}</b></span></div><div class="row"><div class="chip">Typical views<b>{reach:,.0f}</b></div><div class="chip">Views per rupee<b>{per_rupee:.2f}</b></div><div class="chip">Budget used<b>{spend / total:.0%}</b></div></div></div>', unsafe_allow_html=True)


def use_sample(text):
    s.goal = text


def change_category():
    s.excluded, s.keywords, s.avoid, s.last = [], (), (), None
    s.approved = s.reveal = False
    s.reply = f"Now planning with {s.category.lower()} creators." if s.budget else ""


def submit():
    s.pending = s.goal.strip() or None
    s.jump = s.get("jump", 0) + bool(s.pending)
    text = s.pending or ""
    if text:  # newest first, no repeats, last 8
        s.history = [text] + [h for h in s.get("history", []) if h != text][:7]
    # read the category from the goal; questions about a creator leave it alone
    if re.search(r"why|remove|drop|bring back|creator[ _]?\d", text, re.I):
        return
    wanted = re.sub(r"(avoid|without|no|not)\s+\w+", "", text, flags=re.I)
    for name, spot in GOAL_WORDS:
        if re.search(spot, wanted, re.I):
            if name != s.category:
                s.category = name
                change_category()
            break


def process(text, bar):
    if only_budget(digits(text)):
        handle(text)
        return
    note = ""
    with st.spinner("Understanding your message..."):
        bar.progress(0.4, "Understanding your message")
        try:
            brief = ai_read(text)
        except Exception as error:
            brief = rule_read(text)
            note = f"  \nThe AI is unavailable ({error}), so I used simple word rules."
    bar.progress(0.85, "Updating your plan")
    act(brief, text)
    s.reply += note


def run_again(text):
    s.goal = text
    submit()


def clear_history():
    s.history = []


with st.container(key="side"):
    st.markdown("**Recent searches**")
    for i, old in enumerate(s.get("history", [])):
        label = old if len(old) <= 46 else old[:45] + "\u2026"
        st.button(label, key=f"hist_{i}", icon=":material/history:", help=old, on_click=run_again, args=(old,))
    if s.get("history"):
        st.button("Clear history", key="hist_clear", icon=":material/delete:", on_click=clear_history)
    else:
        st.caption("Your searches will appear here after you press Send. They are not saved after you leave.")
    st.markdown('<hr><a href="#home" target="_self">Home</a><a href="#planner" target="_self">Budget Planner</a><a href="#about" target="_self">About</a>', unsafe_allow_html=True)


def follow_up(kind, value=None):
    if kind == "budget":
        handle(f"{value} lakh")
    elif kind == "why":
        s.reply, s.last = why_not(value), value
    elif kind == "remove":
        s.excluded.append(value)
        s.approved = s.reveal = False
        s.reply = f"Removed {value} and planned again."
    else:
        name = s.excluded.pop()
        s.approved = s.reveal = False
        s.reply = f"Brought {name} back."
    s.jump = s.get("jump", 0) + 1


def summary():
    plan = pick("score", s.budget, s.excluded)
    if plan.empty:
        return
    flagged = int(plan.flag.sum())
    top = plan.loc[plan.mid.idxmax()]
    share = top.mid / max(plan.mid.sum(), 1)
    if flagged:
        risk = f"{flagged} creator(s) have an unusual like rate, so check them first."
    else:
        risk = f"{top.creator} carries {share:.0%} of the expected views."
    st.markdown(f'<div class="glass" style="margin:0 0 14px"><b>Your plan:</b> {len(plan)} creators &middot; &#8377;{plan.price.sum():,.0f} of &#8377;{s.budget:,.0f} (simulated prices) &middot; about {plan.mid.sum():,.0f} views<br><span class="warn">Biggest risk: {risk}</span></div>', unsafe_allow_html=True)
    lakh = 6 if s.budget != 600000 else 10
    dearest = plan.loc[plan.price.idxmax()].creator
    buttons = [(f"Try {lakh} lakh", ("budget", lakh)), (f"Remove costliest ({dearest})", ("remove", dearest))]
    others = eligible(s.excluded)
    others = others[~others.creator.isin(plan.creator)]
    if len(others):
        name = others.sort_values("subs", ascending=False).iloc[0].creator
        buttons.append((f"Why not {name}?", ("why", name)))
    if s.excluded:
        buttons.append((f"Bring back {s.excluded[-1]}", ("restore",)))
    for n, (col, (label, args)) in enumerate(zip(st.columns(len(buttons)), buttons)):
        col.button(label, key=f"follow_{n}", on_click=follow_up, args=args, width="stretch")


st.markdown('<div id="planner"></div>', unsafe_allow_html=True)
st.subheader("Start with an example")
guide("Hi! Tell me what you are launching and how much you can spend. Pick a card or type below, then press Send.")
samples = [(":material/face_retouching_natural:", "Skincare launch", "Sunscreen for college students, 10 lakh"),
           (":material/fitness_center:", "Fitness brand", "Protein powder for gym beginners, 6 lakh"),
           (":material/bolt:", "Energy drink", "Energy drink launch for young adults, 8 lakh"),
           (":material/restaurant:", "Restaurant ad", "Promote a new restaurant in Bhubaneswar, 5 lakh")]
with st.container(key="samples"):
    for col, (icon, title, text) in zip(st.columns(4), samples):
        col.button(f"**{title}**\n\n{text}", icon=icon, on_click=use_sample, args=(text,), width="stretch")
st.radio("Creator category", list(CATEGORIES), key="category", horizontal=True, on_change=change_category)
with st.container(key="ask"):
    st.text_area("Your goal, budget or question", key="goal", placeholder="Describe your campaign, budget or goal...")
    slot = st.empty()
    if s.pending:
        bar = slot.progress(0.15, "Starting")
        with st.empty():
            mascot("think", "Let me think about your plan...")
        skeleton = st.empty()
        skeleton.markdown('<div class="skel">' + '<i></i>' * 6 + '</div>', unsafe_allow_html=True)
        try:
            process(s.pending, bar)
            bar.progress(1.0, "Done")
        finally:
            s.pending = None
        st.rerun()
    slot.button("Send", key="send", icon=":material/send:", on_click=submit)


def quick(text):
    handle(text)
    s.jump = s.get("jump", 0) + 1


def changed():
    s.approved = s.reveal = False


with st.container(key="toolbar", horizontal=True, vertical_alignment="center"):
    with st.container(key="search"):
        st.text_input("Find a creator", key="find", placeholder="Creator number", icon=":material/search:", label_visibility="collapsed")
    with st.popover("Menu", icon=":material/menu:"):
        for lakh in (2, 6, 10):
            st.button(f"Plan for {lakh} lakh", on_click=quick, args=(f"{lakh} lakh",), width="stretch")
        st.button("Start over", on_click=reset, width="stretch")
    st.toggle("Hide flagged creators", key="no_flags", on_change=changed)
number = re.search(r"\d+", s.get("find", ""))
if number:
    name = f"Creator_{number.group()}"
    found = data[data.creator == name]
    if s.budget:
        st.info(why_not(name))
    elif len(found):
        r = found.iloc[0]
        st.info(f"{name}: {r.language}, {category.lower()} words in {r.fit:.0%} of past titles, likely range {r.low:,.0f} to {r.high:,.0f} views.")
    else:
        st.info("I don't have that creator.")

st.markdown(f'<div id="pp-result" data-n="{s.get("jump", 0)}" style="scroll-margin-top:150px"></div>', unsafe_allow_html=True)
if s.reply:
    st.info(s.reply)
if s.budget:
    summary()
if not s.budget:
    st.markdown('<div id="about" class="glass"><b>About</b><p class="sub">Predictions come from our CatBoost model (V6) trained on past YouTube videos; ranges come from its errors on later validation videos. Prices are simulated, and estimates can be wrong.</p></div>', unsafe_allow_html=True)
    st.stop()

plan = with_stages(pick("score", s.budget, s.excluded), s.budget)
if plan.empty:
    mascot("warn", "No creator fits. Try a bigger budget or say 'all languages'.")
    st.stop()

a, b, c = st.columns(3)
a.metric("Planned spend", f"₹{plan.price.sum():,.0f}")
b.metric("Creators", len(plan))
c.metric("Typical views, added per video", f"{plan.mid.sum():,.0f}")

if plan.price.sum() < 0.8 * s.budget:
    mascot("warn", f"I could only place &#8377;{plan.price.sum():,.0f} of your &#8377;{s.budget:,.0f} with the current rules.")
st.subheader("Where the money goes")
guide("Each block is one creator, and a wider block means more money. Spend the <u>violet</u> ones first as a test, and the cyan ones only if the test goes well.")
bars = "".join(
    f'<div title="{r.creator}" style="flex:{r.price};background:'
    f'{"#8b5cf6" if r.stage == "Trial" else "#22d3ee"}">{r.creator.split("_")[1]}</div>'
    for r in plan.itertuples())
st.markdown(f'<div class="ribbon">{bars}</div>', unsafe_allow_html=True)
st.caption("Violet is the trial round (up to 30%). Release the cyan money only if "
           "at least half the trial creators reach their cautious estimate.")
if rising:
    st.write("Rising topics in these creators' titles: " + " and ".join(rising) + ".")

with st.container(key="fxtabs"):
    tab_a, tab_b, tab_c = st.tabs(["Creators", "Stress test", "Time Machine"])
with tab_a:
    guide("Each card shows a creator, their simulated price and a likely view range. Ask me about anyone in your own words.")
    columns = st.columns(2)
    for i, r in enumerate(plan.itertuples()):
        notes = ""
        if r.flag and r.trend > 0:
            notes = "Agents disagree: on a rising topic, but the like rate is unusual. Score halved."
        elif r.flag:
            notes = "Unusual like rate. Worth checking, not an accusation."
        elif category == "Skincare" and r.fit < 0.25:
            notes = "Skincare is a small part of this channel."
        if not r.covered:
            notes += f" No earlier title about {product_topic().lower()}; added to use more of the budget."
        columns[i % 2].markdown(
            f'<div class="card {"trial" if r.stage == "Trial" else ""}">'
            f'<span class="price">₹{r.price:,.0f}</span><b>{r.creator}</b><br>'
            f'<small>{r.stage}. {r.language}. {category} words in {r.fit:.0%} of past titles.</small><br>'
            f'likely range: {r.low:,.0f} to {r.high:,.0f} views<br>'
            f'<span class="warn">{notes}</span></div>', unsafe_allow_html=True)
with tab_b:
    guide("A stress test asks: what if your biggest creator says no? I show what you lose and who steps in.")
    star = plan.loc[plan.mid.idxmax()]
    other = pick("score", s.budget, s.excluded + [star.creator])
    added = ", ".join(sorted(set(other.creator) - set(plan.creator))) or "nobody new"
    st.write(f"Without {star.creator}, typical views change from {plan.mid.sum():,.0f} "
             f"to {other.mid.sum():,.0f}. Added instead: {added}.")
with tab_c:
    guide("The Time Machine checks my advice against history. I planned as if it were a past date, using earlier videos to judge creators. Press <b>Approve plan</b>, then <b>reveal</b> to see the views those videos really got, next to simply picking the most-followed creators.")
    if st.button("Approve plan"):
        s.approved = True
    if s.approved:
        st.success("Plan approved! Now try the Time Machine.")
        if st.button("Time Machine: reveal what happened"):
            s.reveal = True
    if s.approved and s.reveal:
        famous = pick("subs", s.budget, s.excluded)
        x, y = st.columns(2)
        x.metric("Our plan: real views", f"{plan.views.sum():,.0f}")
        y.metric("Most followed, same rules", f"{famous.views.sum():,.0f}")
        trial = plan[plan.stage == "Trial"]
        if len(trial):
            hit = int((trial.views >= trial.low).sum())
            verdict = "release the rest" if hit >= len(trial) / 2 else "hold the rest and re-plan"
            st.write(f"Trial round: {hit} of {len(trial)} reached the cautious estimate, so {verdict}.")
        st.caption("View counts were collected later, not on the planning date. One video per creator.")


st.markdown('<div id="about" class="glass"><b>About</b><p class="sub">Predictions come from our CatBoost model (V6) trained on past YouTube videos; ranges come from its errors on later validation videos. Prices are simulated, and estimates can be wrong.</p></div>', unsafe_allow_html=True)

