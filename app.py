import re
import numpy as np
import pandas as pd
import streamlit as st
import base64
from ai import ask_gemini, digits, only_budget, rule_read

st.set_page_config(page_title="PaisaPilot", page_icon="🎯", layout="wide")

SKIN = "skin|sunscreen|spf|acne|face|serum|moistur|स्किन|त्वचा|चेहर|ତ୍ୱଚା|ମୁହଁ"
TOPICS = {"Sunscreen": "sunscreen|spf|सनस्क्रीन", "Acne": "acne|pimple|पिंपल|मुहांस",
          "Serums": "serum|niacinamide|vitamin c", "Moisturiser": "moistur|cream|क्रीम",
          "Glow": "glow|bright|निखार"}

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


@st.cache_data
def load():
    t = pd.read_csv("test_predictions.csv")
    v = pd.read_csv("videos.csv")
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


data, trends, rising, today = load()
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


@st.cache_data
def title_share(words):
    """Share of each creator's earlier titles that mention any of the words."""
    v = pd.read_csv("videos.csv")
    v["published"] = pd.to_datetime(v["published"], utc=True)
    pattern = "|".join(re.escape(w) for w in words)
    return pd.Series({i: v[(v.creator == r.creator) & (v.published < r.published)]
                      .title.str.contains(pattern, case=False).mean()
                      for i, r in data.iterrows()}).fillna(0)


def eligible(excluded):
    pool = data[(data.fit >= 0.10) & ~data.creator.isin(excluded)]
    if s.language:
        pool = pool[pool.language == s.language]
    if s.get("no_flags"):
        pool = pool[~pool.flag]
    if s.avoid:
        pool = pool[title_share(s.avoid).loc[pool.index] <= 0.10]
    if s.keywords:  # creators who have covered this product rank higher
        pool = pool.assign(score=pool.score * (1 + title_share(s.keywords).loc[pool.index]))
    return pool


def pick(order, budget, excluded):
    spent, chosen = 0, []
    for i, r in eligible(excluded).sort_values(order, ascending=False).iterrows():
        if r.price <= 0.2 * budget and spent + r.price <= budget:
            chosen.append(i)
            spent += r.price
    return data.loc[chosen]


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
        return (f"{name} is in the plan: price ₹{r.price:,.0f} (simulated), 80% range "
                f"{r.low:,.0f} to {r.high:,.0f} views, skincare in {r.fit:.0%} of past titles.")
    if name in s.excluded:
        return f"You removed {name}."
    if s.language and r.language != s.language:
        return f"{name} mostly titles videos in {r.language}, not {s.language}."
    if r.fit < 0.10:
        return f"{name}: only {r.fit:.0%} of past titles are about skincare."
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
            count = (data[data.fit >= 0.10].language == language).sum()
            s.language = language if count >= 3 else None
            note = (f" Using {count} {language} creators." if count >= 3 else
                    f" I only have {count} {language} skincare creators, too few, so I used all.")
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
                    f"Favouring titles about: {', '.join(s.keywords) or 'skincare'}. "
                    f"Avoiding: {', '.join(s.avoid) or 'nothing'}.")
    else:
        s.reply = "I can plan a budget, explain a creator choice, remove a creator or approve the plan."


st.markdown('<div class="nav"><span class="logo"><i></i>PaisaPilot</span><a href="#home" target="_self">Home</a><a href="#planner" target="_self">Budget Planner</a><a href="#insights" target="_self">Insights</a><a href="#about" target="_self">About</a><a class="cta" href="#planner" target="_self">Start Planning</a></div><div id="home"></div>', unsafe_allow_html=True)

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
   if (p.style.transform !== t) p.style.transform = t;
 });
 new MutationObserver(pill).observe(document.body, {subtree: true, childList: true, attributes: true, attributeFilter: ['aria-selected']});
 pill();
 let origin = null;
 document.addEventListener('click', e => {
   const toggle = e.target.closest('[data-testid="stCheckbox"] label, [data-testid="stToggle"] label');
   if (toggle && !calm && toggle.firstElementChild) toggle.firstElementChild.animate(
     [{transform: 'scale(1,1)'}, {transform: 'scale(1.3,.7)'}, {transform: 'scale(.9,1.12)'}, {transform: 'scale(1,1)'}], {duration: 380});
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


PAISA_FACE = """<circle cx="22" cy="108" r="13" fill="#e8a735"/><circle cx="198" cy="108" r="13" fill="#e8a735"/><circle cx="110" cy="100" r="90" fill="#f7c149" stroke="#b9761d" stroke-width="5"/><circle cx="110" cy="100" r="75" fill="#fbd36a" stroke="#d2902a" stroke-width="4"/><path d="M97 28h28M97 39h28M97 28h8q13 0 13 11t-18 12h-3l21 20" fill="none" stroke="#a8641a" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/><g transform="translate(-10 0)"><g class="eye"><ellipse cx="90" cy="108" rx="19" ry="22" fill="#fff" stroke="#a8641a" stroke-width="3"/><circle cx="90" cy="111" r="13" fill="#1597a8"/><circle cx="90" cy="111" r="7" fill="#08243f"/><circle cx="85" cy="104" r="5" fill="#fff"/></g><g class="eye"><ellipse cx="150" cy="108" rx="19" ry="22" fill="#fff" stroke="#a8641a" stroke-width="3"/><circle cx="150" cy="111" r="13" fill="#1597a8"/><circle cx="150" cy="111" r="7" fill="#08243f"/><circle cx="145" cy="104" r="5" fill="#fff"/></g><path d="M72 78q18-14 34-2M134 76q18-12 34 2" fill="none" stroke="#173057" stroke-width="6" stroke-linecap="round"/><ellipse cx="68" cy="138" rx="12" ry="8" fill="#f5906a" opacity=".65"/><ellipse cx="172" cy="138" rx="12" ry="8" fill="#f5906a" opacity=".65"/><path d="M92 137Q120 186 148 137Q120 148 92 137Z" fill="#7a2618"/><path d="M98 141Q120 150 142 141L139 146Q120 154 101 146Z" fill="#fff"/></g>"""


def paisa(mood="idle"):
    # Each arm is shoulder > elbow > hand, nested, so the joints can never separate
    def line(a, b, colour, width):
        return f'<path d="M{a[0]} {a[1]}L{b[0]} {b[1]}" stroke="{colour}" stroke-width="{width}" stroke-linecap="round"/>'

    def arm(side, elbow, wrist, up):
        shoulder = (120 + 36 * side, 208)
        x, y = wrist
        d = -1 if up else 1
        fingers = [(-13, 14), (-5, 22), (5, 22), (13, 15)]
        hand = "".join(line((x + dx * .5, y + d * 6), (x + dx, y + d * fy), "#f7c149", 8.5) for dx, fy in fingers)
        hand += line((x - side * 6, y + d * 2), (x - side * 19, y + d * 8), "#f7c149", 9)
        hand += f'<ellipse cx="{x}" cy="{y + d * 4}" rx="13" ry="12" fill="#f7c149"/>'
        name = "r" if side > 0 else "l"
        return (f'<g class="s{name}" style="transform-origin:{shoulder[0]}px {shoulder[1]}px">{line(shoulder, elbow, "url(#t)", 21)}'
                f'<g class="e{name}" style="transform-origin:{elbow[0]}px {elbow[1]}px">{line(elbow, wrist, "#f2b941", 13)}{hand}'
                f'<circle cx="{elbow[0]}" cy="{elbow[1]}" r="10.5" fill="#1b8fae"/></g></g>'
                f'<circle cx="{shoulder[0]}" cy="{shoulder[1]}" r="13" fill="url(#t)"/>')

    down_l, down_r = ((60, 238), (64, 266), False), ((180, 238), (176, 266), False)
    up_l, up_r = ((42, 220), (26, 180), True), ((198, 220), (214, 180), True)
    left, right = {"wave": (down_l, up_r), "idle": (down_l, down_r), "think": (down_l, ((188, 242), (150, 200), True)),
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
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="-8 -6 256 312"><defs><linearGradient id="t" gradientUnits="userSpaceOnUse" x1="70" y1="190" x2="180" y2="285">'
           '<stop offset="0" stop-color="#36c5d8"/><stop offset="1" stop-color="#137a9c"/></linearGradient></defs>'
           f'<style>{style}</style><g class="all"><g class="body">'
           '<path d="M100 270v22M140 270v22" stroke="#173057" stroke-width="18" stroke-linecap="round"/>'
           '<path d="M84 206Q88 186 120 184Q152 186 156 206L150 272Q120 284 90 272Z" fill="url(#t)"/>'
           f'<g transform="translate(10 0)">{PAISA_FACE}</g>'
           '<path d="M100 188l20 16 20-16" fill="none" stroke="#8fe6f0" stroke-width="6" stroke-linecap="round"/>'
           f'{arm(-1, *left)}{arm(1, *right)}</g></g>{extra}</svg>')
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
    st.markdown(f'<div class="guide"><img src="{PAISA}" width="84" alt="Paisa" style="flex:none"><div class="say"><b>Paisa says:</b> {text}</div></div>', unsafe_allow_html=True)


COLORS = ["#8b5cf6", "#6366f1", "#22d3ee", "#c084fc", "#38bdf8"]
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
stops.append(f"#ffffff18 {start:.1f}% 100%")
legend = "".join(f'<span><span style="color:{c}">&#9679;</span> {n}</span>' for (n, v), c in zip(parts, COLORS))
right.markdown(f'<div class="glass"><b>{label}</b><div class="donut" style="background:conic-gradient({",".join(stops)})"><div><span>&#8377;{total:,.0f}<br><small>budget</small></span></div></div><div class="row" style="flex-wrap:wrap">{legend}</div><div class="row" style="margin-top:14px"><span>Estimated spend<b>&#8377;{spend:,.0f}</b></span><span>Remaining<b>&#8377;{total - spend:,.0f}</b></span></div><div class="row"><div class="chip">Typical views<b>{reach:,.0f}</b></div><div class="chip">Views per rupee<b>{per_rupee:.2f}</b></div><div class="chip">Budget used<b>{spend / total:.0%}</b></div></div></div>', unsafe_allow_html=True)


def use_sample(text):
    s.goal = text


def submit():
    s.pending = s.goal.strip() or None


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


st.markdown('<div id="planner"></div>', unsafe_allow_html=True)
st.subheader("Start with an example")
guide("Hi! Tell me what you are launching and how much you can spend. Pick a card or type below, then press Send.")
samples = [(":material/wb_sunny:", "College launch", "Sunscreen for college students, 10 lakh"),
           (":material/translate:", "Hindi audience", "Face wash for Hindi audiences, 6 lakh"),
           (":material/location_on:", "Regional reach", "Sunscreen for Odisha towns, 5 lakh")]
with st.container(key="samples"):
    for col, (icon, title, text) in zip(st.columns(3), samples):
        col.button(f"**{title}**\n\n{text}", icon=icon, on_click=use_sample, args=(text,), width="stretch")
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
        st.info(f"{name}: {r.language}, skincare in {r.fit:.0%} of past titles, 80% range {r.low:,.0f} to {r.high:,.0f} views.")
    else:
        st.info("I don't have that creator.")

st.markdown('<div id="insights"></div>', unsafe_allow_html=True)
st.subheader("Insights")
guide("These show which skincare topics creators are talking about more (+) or less (-) lately.")
for col, (topic, change) in zip(st.columns(len(trends)), trends.items()):
    col.metric(topic, f"{change * 100:+.1f} pts")
st.caption("Change in each topic's share of video titles: last 60 days against the 60 days before.")
if s.reply:
    st.info(s.reply)
    if s.budget:
        mascot("happy", "Your plan is ready. Question it or change it any time.")
if not s.budget:
    st.markdown('<div id="about" class="glass"><b>About</b><p class="sub">Predictions come from a LightGBM model trained on past YouTube videos. Prices are simulated, and estimates can be wrong.</p></div>', unsafe_allow_html=True)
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
        elif r.fit < 0.25:
            notes = "Skincare is a small part of this channel."
        columns[i % 2].markdown(
            f'<div class="card {"trial" if r.stage == "Trial" else ""}">'
            f'<span class="price">₹{r.price:,.0f}</span><b>{r.creator}</b><br>'
            f'<small>{r.stage}. {r.language}. Skincare in {r.fit:.0%} of past titles.</small><br>'
            f'80% range: {r.low:,.0f} to {r.high:,.0f} views<br>'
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
        mascot("success", "Plan approved! Now try the Time Machine.")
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


st.markdown('<div id="about" class="glass"><b>About</b><p class="sub">Predictions come from a LightGBM model trained on past YouTube videos. Prices are simulated, and estimates can be wrong.</p></div>', unsafe_allow_html=True)
