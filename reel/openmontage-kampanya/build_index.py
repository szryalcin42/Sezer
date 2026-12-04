#!/usr/bin/env python3
"""Generate composition/index.html — campaign reel "Peşinatsız, taksitle".

HyperFrames atelier composition, 1080x1920, 27 s. One continuous narration clip; scene cuts follow
the ElevenLabs word timestamps (assets/audio/words.json). All campaign figures are shown as on-screen
text, so there is no separate caption track. Text stays inside the Reels safe band (y 288–1248, x 120–888);
the growing coin stack (the "birikim" hero) lives in the lower band.
"""
import json
import random
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
COMP = HERE / "composition"
SEC = json.loads((HERE / "checkpoint_script.json").read_text())["artifacts"]["script"]["sections"]
WORDS = json.loads((HERE / "assets/audio/words.json").read_text())
SPLIT = json.loads((HERE / "assets/audio/split.json").read_text())
for _i in range(SPLIT["first_b"], len(WORDS)):
    WORDS[_i] = [WORDS[_i][0], WORDS[_i][1] + SPLIT["shift"], WORDS[_i][2] + SPLIT["shift"]]
TOTAL = SEC[-1]["end_seconds"]
S = [s["start_seconds"] for s in SEC]
D = [round(s["end_seconds"] - s["start_seconds"], 2) for s in SEC]
LEAD = 0.3
FIRST = [0, 11, 21, 33, 44, 56, 63, len(WORDS)]
rng = random.Random(5)

# The offers, exactly as given in the brief (TL).
OFFERS = [
    ("ARABA", "1 Milyon TL", "araba için", "car", 10000, 41667),
    ("EV", "2 Milyon TL", "ev için", "house1", 8333, 83333),
    ("EV", "3 Milyon TL", "ev için", "house2", 12500, 125000),
    ("EV", "5 Milyon TL", "ev için", "house3", 20833, 208333),
]


def r(a, b):
    return round(rng.uniform(a, b), 1)


def W(i):
    return round(LEAD + WORDS[i][1], 2)


def word_at(sec, text):
    for i in range(FIRST[sec], FIRST[sec + 1]):
        if WORDS[i][0].startswith(text):
            return W(i)
    raise KeyError(text)


def tl_fmt(n):
    return f"{n:,}".replace(",", ".")


def mdur(p):
    return round(float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)],
                                      capture_output=True, text=True).stdout), 2)


def scene(i, inner):
    return (f'<section id="sc{i}" class="clip scene" data-start="{S[i]}" data-duration="{D[i]}" data-track-index="2">\n'
            f'{inner}\n</section>')


# ------------------------------------------------------------------ illustrations
CAR = '''<svg viewBox="0 0 420 200" width="420" height="200">
  <path d="M30,130 L60,80 C80,50 120,40 170,40 L250,40 C290,40 320,60 345,90 L385,100 C400,104 405,115 405,130 L405,150 L20,150 L20,140 Z" fill="#ffd23f"/>
  <path d="M95,85 L125,55 L200,55 L200,85 Z M215,55 L255,55 C280,55 300,68 315,85 L215,85 Z" fill="#0b1f4d" opacity=".85"/>
  <circle cx="110" cy="152" r="34" fill="#0a0f24"/><circle cx="110" cy="152" r="14" fill="#c9d3ea"/>
  <circle cx="320" cy="152" r="34" fill="#0a0f24"/><circle cx="320" cy="152" r="14" fill="#c9d3ea"/>
  <rect x="380" y="108" width="20" height="12" rx="4" fill="#fff6c9"/>
</svg>'''


def house(w, floors, door=True):
    h = 90 + floors * 70
    body = f'<rect x="{(420 - w) / 2}" y="{230 - h}" width="{w}" height="{h}" rx="10" fill="#f4f6fb"/>'
    roof = f'<path d="M{(420 - w) / 2 - 24},{232 - h} L210,{150 - h} L{(420 + w) / 2 + 24},{232 - h} Z" fill="#ff6b4a"/>'
    wins = ""
    for f in range(floors):
        y = 230 - h + 30 + f * 70
        for k in range(max(2, w // 90)):
            x = (420 - w) / 2 + 24 + k * ((w - 48 - 44) / max(1, max(2, w // 90) - 1))
            wins += f'<rect x="{x:.0f}" y="{y}" width="44" height="40" rx="6" fill="#4d7cff"/>'
    dr = '<rect x="188" y="168" width="44" height="62" rx="6" fill="#0b1f4d"/>' if door else ""
    return f'<svg viewBox="0 {150 - h - 10} 420 {h + 90}" width="420" height="{h + 90}">{roof}{body}{wins}{dr}</svg>'


ART = {"car": CAR, "house1": house(200, 1), "house2": house(260, 2), "house3": house(330, 3)}

# ------------------------------------------------------------------ scenes
s0 = '''<div class="hook">
  <div id="q0" class="quote">“Peşinatım yok<br>ama <b>taksit</b><br>ödeyebilirim”</div>
  <div id="q0b" class="diyorsan">diyorsan…</div>
  <div id="hit0" class="hit"><span>Bu fırsatlar</span><span>tam sana göre!</span></div>
</div>'''

offer_scenes = []
for k, (tag, price, sub, art, lo, hi) in enumerate(OFFERS):
    i = k + 1
    offer_scenes.append(scene(i, f'''<div class="otop"><div id="tag{i}" class="tag">{tag}</div><div id="n{i}" class="step">{i} / 4</div></div>
<div id="pr{i}" class="price">{price}</div><div id="sub{i}" class="psub">{sub}</div>
<div id="art{i}" class="art {art}">{ART[art]}</div>
<div class="rows">
  <div id="lo{i}" class="row lo"><span class="rl">En düşük taksit</span><span class="rv"><b id="lov{i}">{tl_fmt(lo)}</b> TL</span></div>
  <div id="hi{i}" class="row hi"><span class="rl">En yüksek taksit</span><span class="rv"><b id="hiv{i}">{tl_fmt(hi)}</b> TL</span></div>
</div>'''))

confetti = "".join(f'<i id="cf{k}" class="cf" style="left:{r(140, 880)}px;top:{r(560, 700)}px;background:{rng.choice(["#ffd23f", "#ff6b4a", "#4d7cff", "#2ed47a", "#ffffff"])}"></i>'
                   for k in range(26))
s5 = f'''<div class="layer">{confetti}</div>
<div class="ktitle"><div id="k5a" class="kbadge">İLK KURA TARİHİ</div></div>
<div id="cal" class="cal"><div class="calhead">OCAK</div><div class="calday">17</div></div>
<div id="k5b" class="kline">Kaçırma!</div>'''

STEPS = "".join(f'<div id="stp{k}" class="stp" style="left:{150 + k * 150}px;top:{1060 - k * 70}px;height:{120 + k * 70}px"></div>' for k in range(5))
s6 = f'''<div class="cta">
  <div id="c6a" class="c1">Birikim yapmaya<br><b>başla,</b></div>
  <div id="c6b" class="c2">sen de bir adım at!</div>
</div>
<div class="steps">{STEPS}<div id="walker" class="walker"></div></div>'''

# coin stack (hero, whole video)
N_COINS = 12
coins = "".join(f'<div id="coin{k}" class="coin" style="bottom:{k * 26}px"><i></i></div>' for k in range(N_COINS))
HERO = f'<div id="hero" class="clip" data-start="0" data-duration="{TOTAL}" data-track-index="3"><div class="stack">{coins}</div><div class="shadow"></div></div>'

# ------------------------------------------------------------------ CSS
FONTS = ""
for fam, files in (("Fraunces", [("700", "normal"), ("900", "normal"), ("600", "italic")]),
                   ("Inter", [("400", "normal"), ("500", "normal"), ("700", "normal")])):
    for w, st in files:
        for sub, rng_ in (("latin", "U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD"),
                          ("latin-ext", "U+0100-02BA,U+02BD-02C5,U+02C7-02CC,U+02CE-02D7,U+02DD-02FF,U+0304,U+0308,U+0329,U+1D00-1DBF,U+1E00-1E9F,U+1EF2-1EFF,U+2020,U+20A0-20AB,U+20AD-20C0,U+2113,U+2C60-2C7F,U+A720-A7FF")):
            FONTS += (f"@font-face{{font-family:'{fam}';font-style:{st};font-weight:{w};font-display:block;"
                      f"src:url(fonts/{fam.lower()}-{sub}-{w}-{st}.woff2) format('woff2');unicode-range:{rng_};}}\n")

CSS = FONTS + '''
:root{--ink:#071334;--navy:#0b1f4d;--blue:#4d7cff;--gold:#ffd23f;--coral:#ff6b4a;--green:#2ed47a;--white:#f4f6fb;
  --serif:'Fraunces',Georgia,serif;--sans:'Inter',system-ui,sans-serif}
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1080px;height:1920px;overflow:hidden;background:var(--ink)}
#root{position:relative;width:1080px;height:1920px;overflow:hidden;font-family:var(--sans);color:var(--white)}
.full{position:absolute;inset:0;width:1080px;height:1920px}
#bg .base{position:absolute;inset:0;background:linear-gradient(170deg,#163a8a 0%,#0b1f4d 45%,#050d26 100%)}
#bg .ray{position:absolute;left:-300px;top:200px;width:1700px;height:260px;background:linear-gradient(90deg,rgba(77,124,255,0),rgba(77,124,255,.18),rgba(77,124,255,0));transform:rotate(-18deg)}
#bg .ring{position:absolute;left:240px;top:1180px;width:600px;height:600px;border-radius:50%;border:2px solid rgba(255,210,63,.18)}
.scene{position:absolute;inset:0;width:1080px;height:1920px}
.layer{position:absolute;inset:0}
/* hook */
.hook{position:absolute;left:120px;right:192px;top:310px;height:900px}
.quote{font:700 86px/1.08 var(--serif);color:var(--white)}
.quote b{color:var(--gold);font-weight:900}
.diyorsan{margin-top:14px;font:500 italic 54px/1 var(--sans);color:rgba(244,246,251,.8)}
.hit{position:absolute;left:0;top:560px;display:flex;flex-direction:column;gap:12px;align-items:flex-start}
.hit span{display:inline-block;font:700 62px/1 var(--sans);color:var(--ink);background:var(--gold);padding:18px 28px;border-radius:16px}
.hit span:last-child{background:var(--coral);color:#fff}
/* offers */
.otop{position:absolute;left:130px;right:192px;top:300px;display:flex;justify-content:space-between;align-items:center}
.tag{font:700 36px/1 var(--sans);letter-spacing:.14em;color:var(--ink);background:var(--gold);padding:14px 28px;border-radius:40px}
.step{font:700 34px/1 var(--sans);color:rgba(244,246,251,.65)}
.price{position:absolute;left:130px;right:192px;top:390px;font:900 112px/1 var(--serif);letter-spacing:-.02em;color:var(--white)}
.psub{position:absolute;left:134px;top:516px;font:500 48px/1 var(--sans);color:var(--gold)}
.art{position:absolute;left:330px;top:600px;width:420px;height:360px;display:flex;align-items:flex-end;justify-content:center}
.art svg{display:block}
.art.car{top:700px;height:200px}
.rows{position:absolute;left:130px;right:192px;top:985px;display:flex;flex-direction:column;gap:16px}
.row{display:flex;justify-content:space-between;align-items:center;padding:20px 28px;border-radius:20px}
.row.lo{background:rgba(46,212,122,.16);border:3px solid var(--green)}
.row.hi{background:rgba(244,246,251,.08);border:3px solid rgba(244,246,251,.35)}
.rl{font:600 34px/1 var(--sans);color:rgba(244,246,251,.92)}
.rv{font:700 34px/1 var(--sans);color:var(--white)}
.rv b{font:900 60px/1 var(--serif);color:var(--white)}
.row.lo .rv b{color:var(--green)}
/* kura */
.ktitle{position:absolute;left:130px;right:192px;top:320px;text-align:center}
.kbadge{display:inline-block;font:700 46px/1 var(--sans);letter-spacing:.12em;color:var(--ink);background:var(--gold);padding:20px 34px;border-radius:50px}
.cal{position:absolute;left:315px;top:470px;width:450px;height:470px;border-radius:36px;background:var(--white);overflow:hidden;box-shadow:0 30px 60px rgba(0,0,0,.35);transform-origin:50% 0}
.calhead{height:120px;background:#d63a1e;color:#fff;font:700 64px/120px var(--sans);text-align:center;letter-spacing:.14em}
.calday{font:900 300px/350px var(--serif);text-align:center;color:var(--navy)}
.kline{position:absolute;left:130px;right:192px;top:1000px;text-align:center;font:600 italic 84px/1 var(--serif);color:var(--gold)}
.cf{position:absolute;width:18px;height:30px;border-radius:4px}
/* cta */
.cta{position:absolute;left:120px;right:192px;top:320px;text-align:left}
.c1{font:700 100px/1.05 var(--serif);color:var(--white)}
.c1 b{color:var(--gold);font-weight:900}
.c2{margin-top:30px;display:inline-block;font:700 60px/1 var(--sans);color:#fff;background:#d63a1e;padding:22px 32px;border-radius:18px}
.steps{position:absolute;inset:0}
.stp{position:absolute;width:130px;border-radius:16px 16px 0 0;background:linear-gradient(#4d7cff,#2b55d6)}
.walker{position:absolute;left:180px;top:990px;width:70px;height:70px;border-radius:50%;background:var(--gold);box-shadow:0 0 0 10px rgba(255,210,63,.25)}
/* coin stack hero */
#hero{position:absolute;left:0;top:0;width:1080px;height:1920px;pointer-events:none}
.stack{position:absolute;left:440px;top:1330px;width:200px;height:340px}
.coin{position:absolute;left:0;width:200px;height:60px;border-radius:50%;background:linear-gradient(#ffe27a,#e0a915);border:4px solid #b98510;
  display:flex;align-items:center;justify-content:center;opacity:0}
.coin i{display:block;width:120px;height:30px;border-radius:50%;border:4px solid rgba(154,108,8,.55)}
.shadow{position:absolute;left:400px;top:1650px;width:280px;height:40px;border-radius:50%;background:rgba(0,0,0,.35)}
'''

audio = [f'<audio id="vo_a" src="assets/narr_a.mp3" data-start="{LEAD}" data-duration="{mdur(COMP / "assets/narr_a.mp3")}" data-track-index="10" data-volume="1"></audio>',
         f'<audio id="vo_b" src="assets/narr_b.mp3" data-start="{round(LEAD + SPLIT["split"] + SPLIT["shift"], 3)}" data-duration="{mdur(COMP / "assets/narr_b.mp3")}" data-track-index="10" data-volume="1"></audio>',
         f'<audio id="bgm" src="assets/music.mp3" data-start="0" data-duration="{TOTAL}" data-track-index="11" data-volume="0.22"></audio>']

BODY = f'''<div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="1080" data-height="1920" data-fps="30">
<div id="bg" class="clip full" data-start="0" data-duration="{TOTAL}" data-track-index="0"><div class="base"></div><div id="ray" class="ray"></div><div id="ring" class="ring"></div></div>
{scene(0, s0)}
{chr(10).join(offer_scenes)}
{scene(5, s5)}
{scene(6, s6)}
{HERO}
{chr(10).join(audio)}
</div>'''

# ------------------------------------------------------------------ timeline
J = []
a = J.append
a('const tl = gsap.timeline({ paused: true });')
a(f'tl.fromTo("#ray",{{x:-200}},{{x:200,duration:{TOTAL},ease:"none"}},0);')
a(f'tl.fromTo("#ring",{{scale:0.9,opacity:0.6}},{{scale:1.1,opacity:1,duration:{round(TOTAL / 2, 2)},ease:"sine.inOut",yoyo:true,repeat:1}},0);')
for i in range(7):
    if i:
        a(f'tl.fromTo("#sc{i}",{{opacity:0,x:80}},{{opacity:1,x:0,duration:0.3,ease:"power3.out"}},{S[i]});')
    if i < 6:
        a(f'tl.to("#sc{i}",{{opacity:0,x:-80,duration:0.22,ease:"power2.in"}},{round(S[i] + D[i] - 0.22, 2)});')

# hook (visible at frame 0)
a('tl.fromTo("#q0",{y:16},{y:0,duration:0.6,ease:"expo.out"},0);')
a(f'tl.fromTo("#q0b",{{opacity:0.25}},{{opacity:1,duration:0.3}},{round(word_at(0, "diyorsan") - 0.05, 2)});')
a(f'tl.fromTo("#hit0 span:first-child",{{scale:0.4,opacity:0,rotation:-6}},{{scale:1,opacity:1,rotation:-2,duration:0.35,ease:"back.out(2.6)"}},{round(word_at(0, "bu") - 0.05, 2)});')
a(f'tl.fromTo("#hit0 span:last-child",{{scale:0.4,opacity:0,rotation:6}},{{scale:1,opacity:1,rotation:2,duration:0.35,ease:"back.out(2.6)"}},{round(word_at(0, "bu") + 0.15, 2)});')

# offers
for k, (tag, price, sub, art, lo, hi) in enumerate(OFFERS):
    i = k + 1
    s = S[i]
    a(f'tl.fromTo("#tag{i}",{{x:-50,opacity:0}},{{x:0,opacity:1,duration:0.35,ease:"power3.out"}},{round(s + 0.05, 2)});')
    a(f'tl.fromTo("#pr{i}",{{scale:0.7,opacity:0,transformOrigin:"0% 50%"}},{{scale:1,opacity:1,duration:0.4,ease:"back.out(2)"}},{round(word_at(i, "milyon") - 0.2, 2)});')
    a(f'tl.fromTo("#sub{i}",{{opacity:0,y:14}},{{opacity:1,y:0,duration:0.3}},{round(word_at(i, "liralık"), 2)});')
    if art == "car":
        a(f'tl.fromTo("#art{i}",{{x:-700}},{{x:0,duration:0.7,ease:"power3.out"}},{round(word_at(i, "araba") - 0.25, 2)});')
        a(f'tl.to("#art{i}",{{y:-6,duration:0.15,ease:"sine.inOut",yoyo:true,repeat:5}},{round(word_at(i, "araba") + 0.45, 2)});')
    else:
        a(f'tl.fromTo("#art{i}",{{y:120,scaleY:0.3,opacity:0,transformOrigin:"50% 100%"}},{{y:0,scaleY:1,opacity:1,duration:0.55,ease:"back.out(1.8)"}},{round(word_at(i, "ev") - 0.25, 2)});')
    t_lo = round(word_at(i, "için") + 0.05, 2)
    a(f'tl.fromTo("#lo{i}",{{x:-60,opacity:0}},{{x:0,opacity:1,duration:0.3,ease:"power3.out"}},{t_lo});')
    a(f'tl.fromTo("#hi{i}",{{x:-60,opacity:0}},{{x:0,opacity:1,duration:0.3,ease:"power3.out"}},{round(t_lo + 0.2, 2)});')
    # count-up (onUpdate writes the formatted value; the final frame shows the exact figure)
    for key, val, t0 in (("lov", lo, t_lo), ("hiv", hi, round(t_lo + 0.2, 2))):
        a(f'(function(){{const o={{v:0}};tl.to(o,{{v:{val},duration:0.9,ease:"power2.out",'
          f'onUpdate:()=>{{document.getElementById("{key}{i}").textContent=Math.round(o.v).toLocaleString("tr-TR");}}}},{t0});}})();')
    a(f'tl.fromTo("#lo{i}",{{scale:1}},{{scale:1.05,duration:0.18,ease:"power2.out",yoyo:true,repeat:1}},{round(t_lo + 1.0, 2)});')

# kura
s = S[5]
a(f'tl.fromTo("#k5a",{{y:-40,opacity:0}},{{y:0,opacity:1,duration:0.35,ease:"power3.out"}},{round(s + 0.1, 2)});')
a(f'tl.fromTo("#cal",{{rotationX:-90,opacity:0}},{{rotationX:0,opacity:1,duration:0.5,ease:"back.out(1.6)"}},{round(s + 0.25, 2)});')
a(f'tl.fromTo("#cal",{{scale:1}},{{scale:1.08,duration:0.2,ease:"power2.out",yoyo:true,repeat:1}},{round(word_at(5, "on") - 0.05, 2)});')
a(f'tl.fromTo("#k5b",{{scale:0.6,opacity:0}},{{scale:1,opacity:1,duration:0.35,ease:"back.out(2.4)"}},{round(word_at(5, "Ocak") + 0.2, 2)});')
for k in range(26):
    a(f'tl.fromTo("#cf{k}",{{y:-200,rotation:0,opacity:0}},{{y:{int(r(520, 760))},rotation:{int(r(-360, 360))},opacity:0.9,duration:{r(1.3, 1.9)},ease:"power1.in"}},{round(word_at(5, "Ocak") - 0.1 + (k % 8) * 0.04, 2)});')

# cta
s = S[6]
a(f'tl.fromTo("#c6a",{{y:40,opacity:0}},{{y:0,opacity:1,duration:0.45,ease:"expo.out"}},{round(s + 0.1, 2)});')
a(f'tl.fromTo("#c6b",{{scale:0.5,opacity:0,transformOrigin:"0% 50%"}},{{scale:1,opacity:1,duration:0.4,ease:"back.out(2.4)"}},{round(word_at(6, "sen") - 0.05, 2)});')
for k in range(5):
    a(f'tl.fromTo("#stp{k}",{{scaleY:0,transformOrigin:"50% 100%"}},{{scaleY:1,duration:0.35,ease:"back.out(1.8)"}},{round(s + 0.2 + k * 0.1, 2)});')
t_walk = round(word_at(6, "adım") - 0.2, 2)
for k in range(1, 5):
    a(f'tl.to("#walker",{{x:{k * 150},y:{-k * 70},duration:0.32,ease:"power2.out"}},{round(t_walk + (k - 1) * 0.34, 2)});')
a(f'tl.to("#walker",{{scale:1.35,duration:0.25,ease:"power2.out",yoyo:true,repeat:3}},{round(t_walk + 1.5, 2)});')
a(f'tl.to("#c6b",{{scale:1.06,duration:0.3,ease:"sine.inOut",yoyo:true,repeat:3}},{round(TOTAL - 2.0, 2)});')

# hero coin stack: grows with every offer (birikim)
BEATS = [(0.3, 2), (S[1] + 0.6, 4), (S[2] + 0.6, 6), (S[3] + 0.6, 8), (S[4] + 0.6, 10), (S[5] + 0.6, 11), (S[6] + 0.6, 12)]
shown = 0
for t0, upto in BEATS:
    for k in range(shown, upto):
        a(f'tl.fromTo("#coin{k}",{{y:-240,opacity:0}},{{y:0,opacity:1,duration:0.4,ease:"bounce.out"}},{round(t0 + (k - shown) * 0.12, 2)});')
    shown = upto

a(f'tl.to("#bgm",{{volume:0.32,duration:0.4,ease:"none"}},{round(LEAD + WORDS[-1][2] + 0.05, 2)});')
a(f'tl.to("#bgm",{{volume:0,duration:0.45,ease:"none"}},{round(TOTAL - 0.5, 2)});')
a('window.__timelines = window.__timelines || {};')
a('window.__timelines["main"] = tl;')
a('tl.seek(0);')

HTML = f'''<!doctype html>
<html lang="tr" data-resolution="portrait">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1920" />
<title>Peşinatsız, taksitle — kampanya</title>
<script src="vendor/gsap.min.js"></script>
<style>
{CSS}
</style>
</head>
<body>
{BODY}
<script>
{chr(10).join(J)}
</script>
</body>
</html>
'''
(COMP / "index.html").write_text(HTML, encoding="utf-8")
print("wrote", COMP / "index.html", "duration", TOTAL)
