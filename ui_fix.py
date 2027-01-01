"""Readable text + floating glass side navigation for PaisaPilot.

In app.py, just above the line that starts with  PAISA_FACE =  add:
    from ui_fix import apply_ui_fix
    apply_ui_fix()
"""
import streamlit as st

CSS = """<style>
/* Page and panel background colours stay as they are. */
html { --nav-bg:rgba(255,240,220,.86); --nav-ink:#5c060d; --nav-hover:rgba(121,11,19,.12);
       --hint:#f1d9c4; }
html.pp-light { --nav-bg:rgba(62,87,54,.88); --nav-ink:#fffdf2; --nav-hover:rgba(255,255,255,.18);
       --hint:#43563f; }

/* ---------- Floating glass side navigation ---------- */
html body [data-testid="stElementContainer"]:has(.nav) {
  position:fixed!important; left:16px!important; top:50%!important; right:auto!important; bottom:auto!important;
  translate:0 -50%; transform:none!important; width:210px!important; z-index:99990!important;
  margin:0!important; animation:none!important; }
html body .stApp.stApp.stApp div.nav {
  display:flex!important; flex-direction:column!important; align-items:stretch!important;
  gap:6px!important; width:210px!important; box-sizing:border-box!important; padding:14px 10px!important;
  background:var(--nav-bg)!important; border:1px solid #ffffff77!important; border-radius:26px!important;
  backdrop-filter:blur(20px) saturate(170%)!important; -webkit-backdrop-filter:blur(20px) saturate(170%)!important;
  box-shadow:inset 0 1px 1px #ffffffaa,0 18px 40px #00000040!important; }
html body .stApp.stApp.stApp div.nav :is(a,a span,span.logo) {
  color:var(--nav-ink)!important; opacity:1!important; text-shadow:none!important; text-decoration:none!important; }
html body .stApp.stApp.stApp div.nav span.logo {
  display:flex!important; align-items:center; gap:8px; margin:0!important; padding:6px 8px 12px!important;
  font-size:21px!important; font-weight:700!important; border-bottom:1px solid var(--nav-hover); }
html body .stApp.stApp.stApp div.nav span.logo i { margin:0!important; flex:none; }
html body .stApp.stApp.stApp div.nav a {
  display:flex!important; align-items:center; gap:10px; padding:11px 10px!important;
  border-radius:14px!important; font-size:17px!important; font-weight:600!important;
  background:transparent!important; border:0!important; box-shadow:none!important; }
html body .stApp.stApp.stApp div.nav a:is(:hover,:focus-visible) { background:var(--nav-hover)!important; }
html body .stApp.stApp.stApp div.nav a.cta { border:1px solid var(--nav-ink)!important; }
html body .stApp.stApp.stApp div.nav .nav-icon { font-size:19px!important; }

/* ---------- Comfortable text sizes ---------- */
html body .stApp.stApp.stApp :is(.sub,.say,.card,.glass,.st-key-ask,.st-key-samples button),
html body .stApp.stApp.stApp :is(.sub,.say,.card,.glass,.st-key-ask,.st-key-samples button) :is(p,li,label,small) {
  font-size:18px!important; line-height:1.6!important; }
html body .stApp.stApp.stApp [data-testid="stRadio"] p,
html body .stApp.stApp.stApp [data-testid="stCheckbox"] p,
html body .stApp.stApp.stApp [data-testid="stCaptionContainer"] p { font-size:17px!important; }
html body .stApp.stApp.stApp :is(.stTextArea textarea,.stTextInput input) { font-size:18px!important; }

/* ---------- Contrast fixes ---------- */
/* Placeholder text */
html body .stApp.stApp :is(textarea,input)::placeholder {
  color:var(--hint)!important; -webkit-text-fill-color:var(--hint)!important; opacity:1!important; }
/* Dark "Menu" button and search box: cream text in both themes */
html body .stApp.stApp [data-testid="stPopover"] button {
  background:#1f1b17!important; border-color:#ffffff44!important; }
html body .stApp.stApp [data-testid="stPopover"] button :is(p,span,svg) {
  color:#fff6e8!important; fill:currentColor!important; opacity:1!important; }
html body .stApp.stApp .st-key-search [data-testid="stIconMaterial"] { color:var(--text)!important; }
/* Toggle and radio labels */
html body .stApp.stApp :is([data-testid="stRadio"],[data-testid="stCheckbox"]) p {
  color:var(--text)!important; font-weight:500!important; }

/* ---------- Layout ---------- */
@media (min-width:901px) {
  html body .stApp.stApp .block-container {
    max-width:none!important; padding-left:250px!important; padding-right:32px!important; } }
@media (max-width:900px) {
  html body [data-testid="stElementContainer"]:has(.nav) {
    top:auto!important; bottom:10px!important; left:50%!important; translate:-50% 0; width:max-content!important; }
  html body .stApp.stApp.stApp div.nav { width:auto!important; flex-direction:row!important; padding:6px!important; }
  html body .stApp.stApp.stApp div.nav :is(span.logo,a span:not(.nav-icon)) { display:none!important; }
  html body .stApp.stApp .block-container { padding-bottom:100px!important; }
}
/* ---------- Recent searches: glass drawer beside the nav ---------- */
html body .st-key-side:not(#x) {
  background:color-mix(in srgb,var(--bg2) 45%,transparent)!important;
  border:1px solid #ffffff88!important;
  backdrop-filter:blur(20px) saturate(170%)!important; -webkit-backdrop-filter:blur(20px) saturate(170%)!important;
  box-shadow:inset 0 1px 1px #ffffffaa,0 18px 40px #00000040!important; }
html body .stApp.stApp .st-key-side a { color:var(--text)!important; font-size:17px!important; }
@media (min-width:901px) {
  html body .stApp .st-key-side { left:242px!important; }
  html:not(.pp-side) body .stApp .st-key-side { transform:translateX(calc(-100% - 260px))!important; }
}
/* Text placed directly inside cards and panels (e.g. "likely range") */
html body .stApp.stApp :is(.card,.glass) { color:var(--ink)!important; }
/* ---------- Larger text sizes ---------- */
/* Website content: 20px */
html body .stApp.stApp.stApp :is(.sub,.say,.card,.glass,.st-key-ask,.st-key-samples button,[data-testid="stAlert"]),
html body .stApp.stApp.stApp :is(.sub,.say,.card,.glass,.st-key-ask,.st-key-samples button,[data-testid="stAlert"]) :is(p,li,label,small),
html body .stApp.stApp.stApp :is(.stTextArea textarea,.stTextInput input) { font-size:20px!important; line-height:1.55!important; }
/* Category options and captions: 19px */
html body .stApp.stApp.stApp :is([data-testid="stRadio"],[data-testid="stCheckbox"],[data-testid="stCaptionContainer"]) p { font-size:19px!important; }
/* Small notes: 17px */
html body .stApp.stApp.stApp :is(.warn,.badge,.row,.row span,.donut small) { font-size:17px!important; }
html body .stApp.stApp.stApp div.nav a { font-size:18px!important; }

/* ---------- Boxes of equal size ---------- */
html body .stApp.stApp .st-key-samples button {
  width:100%!important; height:190px!important; min-height:190px!important;
  justify-content:flex-start!important; box-sizing:border-box!important; }
html body .stApp.stApp .st-key-samples button p { display:block!important; margin:0 0 4px!important; }
html body .stApp.stApp .card { min-height:200px!important; box-sizing:border-box!important; }
html body .stApp.stApp [data-testid="stMetric"] { min-height:130px!important; box-sizing:border-box!important; }
html body .stApp.stApp .chip { flex:1 1 0!important; }
html body .stApp.stApp [class*="st-key-follow_"] button { height:64px!important; }
/* Recent searches panel: 22px */
html body .stApp.stApp.stApp .st-key-side :is(p,a,button) { font-size:22px!important; line-height:1.4!important; }
html body .stApp .st-key-side { width:320px!important; }
/* ---------- One glass sidebar: PaisaPilot + links + recent searches ---------- */
html body .stApp.stApp.stApp.stApp div.nav { display:none!important; }
html body [data-testid="stElementContainer"]:has(.nav) {
  position:static!important; translate:none; width:auto!important; }
html body .st-key-side::before {
  content:"PaisaPilot"; display:block; flex:none; padding:0 0 4px;
  font:700 28px/1.3 'Space Grotesk',Arial,sans-serif; color:var(--text); }
html body .st-key-side [data-testid="stElementContainer"]:has(a[href="#home"]) {
  order:-1; border-bottom:1px solid var(--line); padding-bottom:10px; }
html body .st-key-side hr { display:none!important; }
html body .st-key-side a { padding:9px 10px!important; border-radius:12px; }
html body .st-key-side a:hover { background:var(--panel)!important; }
@media (min-width:901px) {
  html body .stApp.stApp.stApp .st-key-side {
    left:16px!important; top:16px!important; bottom:76px!important; width:300px!important;
    transform:none!important; visibility:visible!important; }
  html body #pp-menu { display:none!important; }
  html body .stApp.stApp .block-container { padding-left:340px!important; }
}
@media (max-width:900px) { html body .stApp.stApp .block-container { padding-bottom:24px!important; } }

/* ---------- Cursor colours to match the theme ---------- */
html { --cur:#FFF0DC; --cur2:#f2c27b; --dots:sepia(1) saturate(.7) brightness(1.15); }
html.pp-light { --cur:#243522; --cur2:#6d8a55; --dots:brightness(.4) sepia(1) hue-rotate(55deg) saturate(1.6); }
html body #paisa-motion-cursor { border-color:var(--cur)!important; box-shadow:0 0 10px var(--cur2)!important; }
html body #paisa-motion-cursor span { background:var(--cur2)!important; box-shadow:0 0 8px var(--cur2)!important; }
html body #pp-orb { background:var(--cur)!important; border-color:var(--cur2)!important; box-shadow:0 0 10px var(--cur2)!important; }
html body .pp-orb-trail { background:radial-gradient(circle,var(--cur2),transparent 70%)!important; }
html body #pp-dots { filter:var(--dots)!important; }
/* ---------- Visible glass: sidebar and example boxes ---------- */
html { --glow1:rgba(255,190,150,.28); --glow2:rgba(255,80,90,.28); --sheen:rgba(255,255,255,.16); --sheen2:rgba(255,255,255,.05); }
html.pp-light { --glow1:rgba(95,135,70,.50); --glow2:rgba(230,185,90,.60); --sheen:rgba(255,255,255,.60); --sheen2:rgba(255,255,255,.20); }

html body .st-key-side::before { order:-2; }

html body .st-key-side:not(#x):not(#y) {
  background:
    linear-gradient(150deg,var(--sheen),var(--sheen2) 40%,var(--sheen2) 70%,var(--sheen)),
    radial-gradient(circle at 15% 12%,var(--glow1),transparent 30%),
    radial-gradient(circle at 95% 52%,var(--glow2),transparent 38%),
    radial-gradient(circle at 10% 90%,var(--glow1),transparent 34%)!important;
  border:1.5px solid rgba(255,255,255,.55)!important;
  backdrop-filter:blur(24px) saturate(180%)!important; -webkit-backdrop-filter:blur(24px) saturate(180%)!important;
  box-shadow:inset 0 1px 2px rgba(255,255,255,.7),inset 0 0 30px rgba(255,255,255,.10),0 20px 45px rgba(0,0,0,.35)!important; }

/* soft colour glows behind the four boxes so the glass has something to blur */
html body .st-key-samples { position:relative; isolation:isolate; }
html body .st-key-samples::before {
  content:""; position:absolute; inset:-30px 0; z-index:-1; pointer-events:none; filter:blur(18px);
  background:
    radial-gradient(circle at 10% 30%,var(--glow1),transparent 16%),
    radial-gradient(circle at 36% 78%,var(--glow2),transparent 18%),
    radial-gradient(circle at 63% 25%,var(--glow1),transparent 16%),
    radial-gradient(circle at 90% 72%,var(--glow2),transparent 18%); }
html body .stApp.stApp.stApp .st-key-samples button {
  background:linear-gradient(145deg,var(--sheen),var(--sheen2) 45%,var(--sheen2) 70%,var(--sheen))!important;
  border:1.5px solid rgba(255,255,255,.50)!important;
  backdrop-filter:blur(14px) saturate(180%)!important; -webkit-backdrop-filter:blur(14px) saturate(180%)!important;
  box-shadow:inset 0 1px 2px rgba(255,255,255,.75),inset 0 -10px 24px rgba(255,255,255,.08),0 18px 35px rgba(0,0,0,.28)!important; }
html body .stApp.stApp.stApp .st-key-samples button * { color:var(--text)!important; }
/* ---------- 3D donut chart ---------- */
html body .stApp .donut {
  width:230px!important; height:230px!important; margin:-18px auto!important;
  transform:perspective(800px) rotateX(50deg); }
/* top face and the darker side below it, both cut into a ring */
html body .stApp .donut::before, html body .stApp .donut::after {
  content:""; position:absolute; inset:0; border-radius:50%; background:var(--slices);
  -webkit-mask:conic-gradient(#000 var(--sweep),#0000 0),radial-gradient(closest-side,#0000 66%,#000 67%);
  -webkit-mask-composite:source-in;
  mask:conic-gradient(#000 var(--sweep),#0000 0),radial-gradient(closest-side,#0000 66%,#000 67%);
  mask-composite:intersect; }
html body .stApp .donut::after {
  z-index:-2; translate:0 18px; filter:brightness(.55) drop-shadow(0 10px 8px rgba(0,0,0,.35));
  transition:scale .35s cubic-bezier(.3,1.6,.5,1); }
html body .stApp .donut:hover::after { scale:1.07; }
html body .stApp .donut.go0::after { animation:ppSweep0 1.5s cubic-bezier(.45,.05,.2,1) both; }
html body .stApp .donut.go1::after { animation:ppSweep1 1.5s cubic-bezier(.45,.05,.2,1) both; }
/* amount stays upright and inside the hole */
html body .stApp.stApp .glass .donut div { background:transparent!important; width:150px!important; height:150px!important; }
html body .stApp.stApp .donut div > span {
  display:inline-block; transform:scaleY(1.45); font-size:18px!important; line-height:1.25!important; }
html body .stApp.stApp.stApp.stApp .donut small { font-size:14px!important; }
@media (prefers-reduced-motion:reduce) { html body .stApp .donut::after { animation:none!important; } }
/* ---------- 60-30-10 colour split ----------
   60% page (maroon / sage)  30% boxes (cream / green)  10% accent (gold) */
html { --accent:#f0b429; --on:#3d0408; --field:#fffaf0; --fieldink:#5c060d; }
html.pp-light { --accent:#7a5200; --on:#fff8e6; --field:#f6f8e8; --fieldink:#243522; }

/* 30%: solid example boxes, question box and message boxes */
html body .stApp .st-key-samples::before { display:none; }
html body .stApp.stApp.stApp .st-key-samples button,
html body .stApp.stApp.stApp .st-key-ask,
html body .stApp.stApp.stApp [data-testid="stAlert"] {
  background:var(--card)!important; border-color:var(--card)!important;
  backdrop-filter:none!important; -webkit-backdrop-filter:none!important;
  box-shadow:0 14px 30px rgba(0,0,0,.22)!important; }
html body .stApp.stApp.stApp :is(.st-key-samples button,.st-key-ask,[data-testid="stAlert"]) :is(p,label,li,span,b,small) {
  color:var(--ink)!important; }
html body .stApp.stApp.stApp .st-key-ask textarea {
  background:var(--field)!important; color:var(--fieldink)!important; }
html body .stApp.stApp.stApp .st-key-ask textarea::placeholder {
  color:var(--fieldink)!important; -webkit-text-fill-color:var(--fieldink)!important; opacity:.65!important; }

/* 10%: gold accent for actions and highlights */
html body .stApp.stApp.stApp.stApp .st-key-send button { background:var(--accent)!important; border:0!important; }
html body .stApp.stApp.stApp.stApp .st-key-send button :is(p,span) { color:var(--on)!important; }
html body .stApp.stApp .title span { color:var(--accent)!important; opacity:1!important; }
html body .stApp.stApp .badge { color:var(--accent)!important; border-color:var(--accent)!important; }
html body .st-key-side::before { color:var(--accent)!important; }
/* ---------- Waiting state: progress bar, mascot, skeleton ---------- */
/* Send button stretches into a progress bar */
@keyframes ppMorph { from { width:120px; opacity:.4; } to { width:100%; opacity:1; } }
@keyframes ppRun { from { left:-30%; } to { left:100%; } }
html body .stApp.stApp [data-testid="stProgress"] {
  position:relative; overflow:hidden; box-sizing:border-box; padding:12px 20px 18px;
  border:2px solid var(--ink); border-radius:28px;
  animation:ppMorph .6s cubic-bezier(.3,1.25,.5,1) both; }
html body .stApp.stApp [data-testid="stProgress"]::after {
  content:""; position:absolute; bottom:0; height:6px; width:30%; border-radius:6px;
  background:linear-gradient(90deg,transparent,var(--ink),transparent);
  animation:ppRun 1.1s linear infinite; }
html body .stApp.stApp.stApp [data-testid="stProgress"] p { color:var(--ink)!important; font-weight:700!important; }
html body .stApp [data-testid="stProgressBarTrack"],
html body .stApp [data-testid="stProgress"] [data-baseweb="progress-bar"] > div > div {
  background:color-mix(in srgb,var(--ink) 20%,transparent)!important; height:10px!important; border-radius:10px!important; }
html body .stApp [data-testid="stProgressBarTrack"] > div,
html body .stApp [data-testid="stProgress"] [data-baseweb="progress-bar"] > div > div > div {
  background:var(--ink)!important; }

/* Paisa's speech bubble inside the question box */
html body .stApp.stApp.stApp .st-key-ask .say { color:var(--ink)!important; border-color:var(--ink)!important; }

/* Skeleton cards */
html body .stApp .skel i {
  display:block; height:110px; border-radius:20px;
  border:1px solid color-mix(in srgb,var(--ink) 30%,transparent);
  background:linear-gradient(100deg,
    color-mix(in srgb,var(--ink) 12%,transparent) 30%,
    color-mix(in srgb,var(--ink) 38%,transparent) 50%,
    color-mix(in srgb,var(--ink) 12%,transparent) 70%)!important;
  background-size:300% 100%!important; }
@media (prefers-reduced-motion:reduce) {
  html body .stApp.stApp [data-testid="stProgress"], html body .stApp.stApp [data-testid="stProgress"]::after { animation:none!important; } }
/* ---------- "Where the money goes" bar: gold = trial, cream/green = later ---------- */
html { --trial:#f0b429; --trialink:#3d0408; --later:#fff0dc; --laterink:#5c060d; }
html.pp-light { --trial:#d9a02b; --trialink:#2b1d00; --later:#46603f; --laterink:#fffdf2; }
html body .stApp .ribbon div:is([style*="#8b5cf6"],[style*="139, 92, 246"]) {
  background:var(--trial)!important; color:var(--trialink)!important; }
html body .stApp .ribbon div:is([style*="#22d3ee"],[style*="34, 211, 238"]) {
  background:var(--later)!important; color:var(--laterink)!important; }
/* ---------- Card headings (bold text) and theme button position ---------- */
html body .stApp.stApp.stApp.stApp .st-key-samples button :is(p,strong,span) { color:var(--ink)!important; }
html body #pp-theme { bottom:44px!important; }
@media (min-width:901px) { html body .stApp.stApp.stApp.stApp .st-key-side { bottom:102px!important; } }
</style>"""


def apply_ui_fix():
    st.html(CSS)
