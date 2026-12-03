#!/usr/bin/env python3
"""Generate composition/index.html — "Türk kahvesi neden köpürür? — Kabarcığın yolculuğu".

HyperFrames atelier composition, 1080x1920. Scene timing is locked to the
reused ElevenLabs voiceover (assets/vo0..7.mp3) via the approved script
artifact; captions come from Whisper word timestamps.
Run:  python3 build_index.py   (from the project folder)
"""
import json
import math
import random
from pathlib import Path

HERE = Path(__file__).resolve().parent
COMP = HERE / "composition"
SCRIPT = json.loads((HERE / "checkpoint_script.json").read_text())["artifacts"]["script"]
SECTIONS = SCRIPT["sections"]
TOTAL = round(SECTIONS[-1]["end_seconds"], 2)
LEAD = 0.35  # voice starts this long after its scene starts
S = [s["start_seconds"] for s in SECTIONS]
D = [round(s["end_seconds"] - s["start_seconds"], 2) for s in SECTIONS]
CX, CY = 540, 960  # stage centre
rng = random.Random(42)

# ------------------------------------------------------------------ captions
# (text, number of Whisper words it spans) — text spelling corrected.
CHUNKS = [
    [("Türk kahvesi neden bu kadar güzel köpürür?", 7), ("Gelin birlikte bakalım.", 3)],
    [("Bir:", 1), ("Pudra gibi öğütme.", 3), ("Çok ince taneler kabarcıkları sarar", 5), ("ve onları korur.", 3)],
    [("İki:", 1), ("Gizli gaz.", 2), ("Taze kavrulmuş kahve", 3), ("karbondioksit saklar.", 2), ("Isınınca bu gaz", 3), ("kabarcığa dönüşür.", 2)],
    [("Üç:", 1), ("Soğuk su, kısık ateş.", 4), ("Yavaş ısınınca", 2), ("kabarcıklar patlamadan", 2), ("üst üste birikir.", 3)],
    [("Dört:", 1), ("Kahvenin yağları", 2), ("ve proteinleri", 2), ("kabarcıkların zarını", 2), ("güçlendirir.", 1)],
    [("Beş:", 1), ("Cezvenin dar boğazı.", 2), ("Köpük burada", 2), ("toplanır ve yükselir.", 3)],
    [("Ve dikkat:", 2), ("Sakın kaynatmayın!", 2), ("Kaynarsa köpük söner.", 3), ("Kabarınca hemen", 2), ("ocaktan alın.", 2)],
    [("Taze kahve,", 2), ("soğuk su,", 2), ("kısık ateş.", 2), ("İşte bol köpüğün sırrı.", 4), ("Afiyet olsun.", 2)],
]
captions = []  # (start, end, text)
for i, chunks in enumerate(CHUNKS[:7]):
    tr = json.loads((HERE / f"assets/audio/transcripts/{i}_transcript.json").read_text())
    words = tr.get("word_timestamps") or [w for s in tr["segments"] for w in s.get("words", [])]
    assert sum(n for _, n in chunks) == len(words), (i, len(words))
    base = S[i] + LEAD
    k, spans = 0, []
    for text, n in chunks:
        spans.append((base + words[k]["start"], base + words[k + n - 1]["end"], text))
        k += n
    for j, (a, b, text) in enumerate(spans):
        end = spans[j + 1][0] if j + 1 < len(spans) else min(b + 0.5, S[i] + D[i] - 0.05)
        captions.append((round(a, 2), round(end, 2), text))

# ------------------------------------------------------------------ helpers
def r(a, b):
    return round(rng.uniform(a, b), 1)


def scene(i, inner, cls=""):
    return (f'<section id="sc{i}" class="clip scene {cls}" data-start="{S[i]}" data-duration="{D[i]}" '
            f'data-track-index="2">\n{inner}\n</section>')


def head(i, badge, title_html, badge_cls=""):
    return (f'<div class="head"><div id="b{i}" class="badge {badge_cls}">{badge}</div>'
            f'<h2 id="t{i}" class="title">{title_html}</h2></div>')


# ---- scene 1: hook ------------------------------------------------------
s1 = '''<div class="hook">
  <div id="h1a" class="hook-l1">Türk kahvesi</div>
  <div id="h1b" class="hook-l2">neden</div>
  <div id="h1c" class="hook-l3">köpürür?</div>
</div>
<div id="h1rule" class="hook-rule"></div>'''

# ---- scene 2: grind particles that form a shield ------------------------
N_P = 72
parts, p_targets = [], []
for k in range(N_P):
    x0, y0 = r(80, 1000), r(760, 1500)
    ang = 2 * math.pi * k / N_P
    rad = 112 + (k % 3) * 16
    tx, ty = round(CX + rad * math.cos(ang), 1), round(CY + rad * math.sin(ang), 1)
    size = 7 + (k % 4) * 3
    parts.append(f'<i id="p{k}" class="grain" style="left:{x0}px;top:{y0}px;width:{size}px;height:{size}px"></i>')
    p_targets.append((round(tx - x0, 1), round(ty - y0, 1)))
s2 = head(1, "1 / 5", 'Pudra gibi <em>öğütme</em>') + '\n<div class="layer">' + "".join(parts) + '</div>\n' + \
    '<div id="l2" class="label" style="left:560px;top:660px">ince tanecik<br><b>= kalkan</b></div>'

# ---- scene 3: CO2 molecule + budding bubbles ----------------------------
s3 = head(2, "2 / 5", 'Gizli gaz: <em>CO₂</em>') + '''
<div id="mol" class="mol">
  <div id="atO1" class="atom o">O</div><div id="bd1" class="bond"></div>
  <div id="atC" class="atom c">C</div><div id="bd2" class="bond"></div>
  <div id="atO2" class="atom o">O</div>
</div>
<div class="layer">''' + "".join(
    f'<i id="bud{k}" class="bud" style="left:{CX - 26}px;top:{CY - 26}px"></i>' for k in range(7)) + '''</div>
<div id="l3" class="label" style="left:150px;top:730px">taze kavrum <b>→ gaz</b> <b>→ kabarcık</b></div>'''
bud_paths = [(r(-380, 380), r(-560, -260), round(0.35 + 0.1 * (k % 4), 2)) for k in range(7)]

# ---- scene 4: slow heat — thermometer, low flame, stacking bubbles ------
stack = []
STACK_ROWS = [(4, 1452), (3, 1372), (4, 1292), (3, 1212)]
n = 0
for cols, y in STACK_ROWS:
    for c in range(cols):
        x = 680 + c * 80 - (cols - 3) * 40
        stack.append(f'<i id="st{n}" class="stackb" style="left:{x - 40}px;top:{y - 40}px"></i>')
        n += 1
N_STACK = n
flames = "".join(f'<i id="fl{k}" class="flame" style="left:{560 + k * 120}px"></i>' for k in range(4))
s4 = head(3, "3 / 5", 'Soğuk su, <em>kısık ateş</em>') + f'''
<div class="thermo"><div class="thermo-tube"><div id="tfill" class="thermo-fill"></div></div><div class="thermo-bulb"></div>
  <div class="tick" style="top:20px">sıcak</div><div class="tick" style="top:200px">yavaş</div><div class="tick" style="top:380px">soğuk</div></div>
<div class="layer">{"".join(stack)}</div>
<div class="burner"></div><div class="layer">{flames}</div>
<div id="l4" class="label" style="left:520px;top:680px">acele yok,<br><b>patlama yok</b></div>'''

# ---- scene 5: membrane close-up ----------------------------------------
oil = []
for k in range(9):
    ang = math.radians(200 + k * 17)
    x = round(CX + 700 * math.cos(ang) + 380, 1)
    y = round(1500 + 700 * math.sin(ang), 1)
    oil.append(f'<i id="oil{k}" class="oil" style="left:{x - 26}px;top:{y - 18}px"></i>')
chain = []
for k in range(11):
    ang = math.radians(212 + k * 12)
    x = round(CX + 590 * math.cos(ang) + 380, 1)
    y = round(1500 + 590 * math.sin(ang), 1)
    chain.append(f'<i id="pr{k}" class="prot" style="left:{x - 14}px;top:{y - 14}px"></i>')
s5 = head(4, "4 / 5", 'Zarı <em>güçlendirenler</em>') + f'''
<div id="mem" class="membrane"></div><div id="mem2" class="membrane inner"></div>
<div class="layer">{"".join(oil)}{"".join(chain)}</div>
<div id="l5a" class="label tag" style="left:150px;top:660px"><span class="dot gold"></span>yağlar</div>
<div id="l5b" class="label tag" style="left:150px;top:740px"><span class="dot cream"></span>proteinler</div>
<div id="l5c" class="label" style="left:150px;top:830px">zar kalınlaşır,<br><b>kabarcık dayanır</b></div>'''

# ---- scene 6: cezve neck + rising foam ----------------------------------
foam_dots = "".join(
    f'<circle cx="{r(-150, 150)}" cy="{r(-70, -8)}" r="{r(6, 16)}" fill="none" stroke="#7a4a26" stroke-width="3" opacity="0.6"/>'
    for _ in range(26))
s6 = head(5, "5 / 5", 'Cezvenin <em>dar boğazı</em>') + f'''
<svg id="cezve" class="cezve" viewBox="-400 -420 800 820" width="800" height="820">
  <defs>
    <linearGradient id="cu" x1="0" x2="1"><stop offset="0" stop-color="#8a3f17"/><stop offset=".45" stop-color="#d9854a"/><stop offset=".6" stop-color="#f0a865"/><stop offset="1" stop-color="#7a3512"/></linearGradient>
  </defs>
  <path d="M-150,-150 C-160,-60 -270,40 -270,210 C-270,330 -190,380 0,380 C190,380 270,330 270,210 C270,40 160,-60 150,-150 Z" fill="url(#cu)"/>
  <path d="M-150,-150 L150,-150 L190,-190 L-190,-190 Z" fill="#c26a35"/>
  <rect x="250" y="40" width="190" height="34" rx="16" fill="#5a2a10" transform="rotate(-14 250 57)"/>
  <ellipse cx="0" cy="-190" rx="190" ry="26" fill="#2a160c"/>
  <g id="foam" class="foam"><path d="M-198,-182 C-200,-300 -95,-362 0,-362 C95,-362 200,-300 198,-182 C120,-165 -120,-165 -198,-182 Z" fill="#d9a46b"/><path d="M-120,-300 C-80,-340 -20,-350 30,-348" stroke="#f3d1a0" stroke-width="10" fill="none" stroke-linecap="round" opacity=".7"/>{foam_dots}</g>
</svg>
<i id="ar1" class="arrow l"></i><i id="ar2" class="arrow r"></i>
<div id="l6" class="label" style="left:130px;top:640px">dar ağız köpüğü <b>toplar</b>,<br>köpük <b>yükselir</b></div>'''

# ---- scene 7: boil warning ---------------------------------------------
pops = []
for k in range(16):
    x, y, sz = r(140, 940), r(900, 1420), int(r(40, 110))
    pops.append(f'<i id="pop{k}" class="popb" style="left:{x}px;top:{y}px;width:{sz}px;height:{sz}px"></i>')
s7 = '<div id="redwash" class="redwash"></div>' + head(6, "DİKKAT", 'Sakın <em>kaynatma!</em>', "warn") + \
    f'<div class="layer">{"".join(pops)}</div>' + '''
<div id="stamp" class="stamp">KAYNARSA<br>KÖPÜK SÖNER</div>
<div id="save" class="save"><span class="up">↑</span> Kabarınca hemen <b>ocaktan al</b></div>'''

# ---- scene 8: outro cup from above + three secrets ---------------------
cup_dots = "".join(
    f'<circle cx="{round(160 * math.sqrt(rng.random()) * math.cos(a), 1)}" '
    f'cy="{round(160 * math.sqrt(rng.random()) * math.sin(a), 1)}" r="{r(4, 11)}" fill="none" '
    f'stroke="#8f5a30" stroke-width="2.5" opacity=".55"/>'
    for a in [rng.uniform(0, 6.283) for _ in range(40)])
tips = [("1", "Taze kahve"), ("2", "Soğuk su"), ("3", "Kısık ateş")]
s8 = '''<div class="head"><h2 id="t7" class="title big">Bol köpüğün <em>sırrı</em></h2></div>
<svg id="cup" class="cup" viewBox="-300 -300 600 600" width="560" height="560">
  <circle id="saucer" r="290" fill="#efe2cc"/><circle r="250" fill="#e2d1b4"/>
  <circle id="rim" r="205" fill="#fbf4e8"/><circle r="182" fill="#2a160c"/>
  <g id="crema"><circle r="176" fill="#b9783f"/><circle r="150" fill="#c98b4f"/>''' + cup_dots + '''</g>
</svg>
<div class="tips">''' + "".join(
    f'<div id="tip{k}" class="tip"><span class="num">{n_}</span>{t}</div>' for k, (n_, t) in enumerate(tips)) + '''</div>
<div id="afiyet" class="afiyet">Afiyet olsun.</div>
<div id="cta" class="cta">Kaydet · Paylaş · Kahveni köpürt</div>'''

# ------------------------------------------------------------------ CSS
FONTS = ""
for fam, files in (("Fraunces", [("600", "normal"), ("700", "normal"), ("900", "normal"), ("600", "italic")]),
                   ("Inter", [("400", "normal"), ("500", "normal"), ("700", "normal")])):
    for w, st in files:
        for sub, rng_ in (("latin", "U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD"),
                          ("latin-ext", "U+0100-02BA,U+02BD-02C5,U+02C7-02CC,U+02CE-02D7,U+02DD-02FF,U+0304,U+0308,U+0329,U+1D00-1DBF,U+1E00-1E9F,U+1EF2-1EFF,U+2020,U+20A0-20AB,U+20AD-20C0,U+2113,U+2C60-2C7F,U+A720-A7FF")):
            FONTS += (f"@font-face{{font-family:'{fam}';font-style:{st};font-weight:{w};font-display:block;"
                      f"src:url(fonts/{fam.lower()}-{sub}-{w}-{st}.woff2) format('woff2');unicode-range:{rng_};}}\n")

CSS = FONTS + '''
:root{--esp:#140b07;--esp2:#2a160c;--cream:#f6e9d4;--gold:#e8b06a;--copper:#c4703a;--red:#d8432f;
  --serif:'Fraunces',Georgia,serif;--sans:'Inter',system-ui,sans-serif}
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1080px;height:1920px;overflow:hidden;background:var(--esp)}
#root{position:relative;width:1080px;height:1920px;overflow:hidden;font-family:var(--sans);color:var(--cream)}
.full{position:absolute;inset:0;width:1080px;height:1920px}
#bg .base{position:absolute;inset:0;background:radial-gradient(ellipse 900px 1100px at 50% 62%,#4a2614 0%,#2a160c 45%,#120906 100%)}
#bg .glow{position:absolute;left:90px;top:700px;width:900px;height:900px;border-radius:50%;
  background:radial-gradient(circle,rgba(232,176,106,.28) 0%,rgba(232,176,106,0) 65%)}
#bg .vig{position:absolute;inset:0;background:radial-gradient(ellipse at 50% 50%,rgba(0,0,0,0) 55%,rgba(0,0,0,.55) 100%)}
.amb{position:absolute;border-radius:50%;border:2px solid rgba(246,233,212,.22);background:rgba(246,233,212,.04)}
.scene{position:absolute;inset:0;width:1080px;height:1920px}
.layer{position:absolute;inset:0}
.head{position:absolute;left:130px;right:130px;top:300px}
.badge{display:inline-block;font:700 34px/1 var(--sans);letter-spacing:.12em;color:var(--esp);
  background:var(--gold);padding:14px 26px;border-radius:40px}
.badge.warn{background:var(--red);color:#fff}
.title{margin-top:28px;font:900 92px/1.02 var(--serif);letter-spacing:-.02em;color:var(--cream);max-width:900px}
.title em{font-style:italic;font-weight:600;color:var(--gold)}
.title.big{font-size:104px;text-align:center;margin-top:0}
.label{position:absolute;font:500 40px/1.3 var(--sans);color:rgba(246,233,212,.85)}
.label b{color:var(--gold);font-weight:700}
.label.tag{display:flex;align-items:center;gap:18px}
.dot{display:inline-block;width:30px;height:30px;border-radius:50%}
.dot.gold{background:var(--gold)}.dot.cream{background:var(--cream)}
/* hook */
.hook{position:absolute;left:120px;right:192px;top:330px;text-align:center}
.hook-l1{font:700 96px/1.05 var(--serif);color:var(--cream)}
.hook-l2{font:600 italic 170px/1 var(--serif);color:var(--gold);margin-top:6px}
.hook-l3{font:900 132px/1 var(--serif);color:var(--cream);margin-top:6px}
.hook-rule{position:absolute;left:354px;top:830px;width:300px;height:6px;border-radius:3px;background:var(--copper);transform-origin:50% 50%}
/* hero bubble */
#hero{position:absolute;left:470px;top:890px;width:140px;height:140px}
#hero .orb{position:absolute;inset:0;border-radius:50%;
  background:radial-gradient(circle at 34% 30%,rgba(255,248,232,.95) 0 9%,rgba(246,220,170,.55) 16%,rgba(232,176,106,.22) 42%,rgba(232,176,106,.08) 70%,rgba(255,236,200,.5) 100%);
  border:4px solid rgba(255,236,200,.85);box-shadow:0 0 60px rgba(232,176,106,.45)}
#heroco2{position:absolute;left:0;top:0;width:140px;height:140px;display:flex;align-items:center;justify-content:center;
  font:900 40px/1 var(--serif);color:#fff4e0;text-shadow:0 2px 6px rgba(20,11,7,.9)}
/* grind */
.grain{position:absolute;display:block;border-radius:40%;background:#7b4320;box-shadow:inset -2px -2px 0 rgba(0,0,0,.35)}
.grain:nth-child(3n){background:#a35d2c}.grain:nth-child(5n){background:#4f2812}
/* co2 */
.mol{position:absolute;left:144px;top:540px;width:720px;height:160px;display:flex;align-items:center;justify-content:center;gap:0}
.atom{width:130px;height:130px;border-radius:50%;display:flex;align-items:center;justify-content:center;font:900 64px/1 var(--serif)}
.atom.o{background:linear-gradient(145deg,#f0a865,#b85a24);color:#2a160c}
.atom.c{background:linear-gradient(145deg,#5d3a24,#1c0f08);color:var(--cream);border:4px solid #8a5a3a}
.bond{width:90px;height:34px;border-top:9px solid var(--cream);border-bottom:9px solid var(--cream)}
.bud{position:absolute;width:52px;height:52px;border-radius:50%;border:3px solid rgba(255,236,200,.85);
  background:linear-gradient(145deg,rgba(255,248,232,.55) 0%,rgba(232,176,106,.12) 45%,rgba(232,176,106,.05) 100%)}
/* heat */
.thermo{position:absolute;left:150px;top:660px;width:120px;height:760px}
.thermo-tube{position:absolute;left:36px;top:0;width:48px;height:660px;border-radius:24px;border:5px solid rgba(246,233,212,.7);overflow:hidden;background:rgba(0,0,0,.25)}
.thermo-fill{position:absolute;left:0;bottom:0;width:100%;height:100%;background:linear-gradient(#e8b06a,#c4703a);transform-origin:50% 100%}
.thermo-bulb{position:absolute;left:10px;top:630px;width:100px;height:100px;border-radius:50%;background:#c4703a;border:5px solid rgba(246,233,212,.7)}
.tick{position:absolute;left:140px;font:500 34px/1 var(--sans);color:rgba(246,233,212,.6);white-space:nowrap}
.stackb{position:absolute;width:80px;height:80px;border-radius:50%;border:3px solid rgba(255,236,200,.8);
  background:linear-gradient(145deg,rgba(255,248,232,.5) 0%,rgba(232,176,106,.14) 45%,rgba(232,176,106,.06) 100%)}
.burner{position:absolute;left:520px;top:1610px;width:480px;height:16px;border-radius:8px;background:#3a2a22}
.flame{position:absolute;top:1520px;width:70px;height:90px;border-radius:50% 50% 50% 50%/60% 60% 40% 40%;
  background:linear-gradient(0deg,#bfe6ff 0%,#3f8cff 45%,rgba(40,90,255,.15) 100%);transform-origin:50% 100%}
/* membrane */
.membrane{position:absolute;left:220px;top:800px;width:1400px;height:1400px;border-radius:50%;
  border:26px solid rgba(255,236,200,.75);box-shadow:0 0 80px rgba(232,176,106,.35),inset 0 0 60px rgba(232,176,106,.25)}
.membrane.inner{border-width:12px;border-color:rgba(232,176,106,.85);left:268px;top:848px;width:1304px;height:1304px;box-shadow:none}
.oil{position:absolute;width:52px;height:36px;border-radius:50%;background:linear-gradient(145deg,#ffe2a0,#e8a63e);box-shadow:0 0 18px rgba(232,176,106,.6)}
.prot{position:absolute;width:28px;height:28px;border-radius:50%;background:var(--cream);border:4px solid #8a5a3a}
/* cezve */
.cezve{position:absolute;left:140px;top:820px}
.foam{transform-origin:0px -175px}
.arrow{position:absolute;top:1024px;width:0;height:0;border-top:26px solid transparent;border-bottom:26px solid transparent}
.arrow.l{left:150px;border-left:60px solid var(--gold)}
.arrow.r{left:870px;border-right:60px solid var(--gold)}
/* boil */
.redwash{position:absolute;inset:0;background:radial-gradient(ellipse at 50% 70%,rgba(216,67,47,.55),rgba(120,20,10,.25) 60%,rgba(0,0,0,0) 100%)}
.popb{position:absolute;border-radius:50%;border:4px solid rgba(255,220,200,.85);background:rgba(255,200,180,.08)}
.stamp{position:absolute;left:150px;top:700px;width:720px;padding:34px 20px;text-align:center;
  font:900 76px/1.05 var(--serif);color:#fff;border:10px solid var(--red);border-radius:24px;background:rgba(120,20,10,.55);transform:rotate(-7deg)}
.save{position:absolute;left:130px;right:200px;top:990px;text-align:center;font:500 42px/1.3 var(--sans);color:var(--cream);
  background:rgba(20,11,7,.7);border:3px solid var(--gold);border-radius:60px;padding:22px 20px}
.save b{color:var(--gold)}.save .up{color:var(--gold);font-weight:700;margin-right:10px}
/* outro */
.cup{position:absolute;left:260px;top:1230px}
.tips{position:absolute;left:150px;right:220px;top:600px;display:flex;flex-direction:column;gap:22px}
.tip{display:flex;align-items:center;gap:26px;font:700 52px/1 var(--sans);color:var(--cream);
  background:rgba(246,233,212,.08);border:2px solid rgba(232,176,106,.5);border-radius:22px;padding:22px 30px}
.tip .num{width:66px;height:66px;border-radius:50%;background:var(--gold);color:var(--esp);display:flex;align-items:center;justify-content:center;font:900 40px/1 var(--serif)}
.afiyet{position:absolute;left:120px;right:192px;top:1000px;text-align:center;font:600 italic 96px/1 var(--serif);color:var(--gold)}
.cta{position:absolute;left:120px;right:192px;top:1140px;text-align:center;font:500 36px/1 var(--sans);color:rgba(246,233,212,.7);letter-spacing:.04em}
/* captions */
#caps{position:absolute;left:0;top:0;width:1080px;height:1920px;pointer-events:none}
.cap{position:absolute;left:130px;right:200px;bottom:690px;text-align:center;opacity:0}
.cap span{display:inline-block;font:700 46px/1.25 var(--sans);color:#fff;background:rgba(14,7,4,.72);
  padding:12px 26px;border-radius:18px;text-shadow:0 2px 0 rgba(0,0,0,.4)}
'''

# ------------------------------------------------------------------ ambient bubbles (deterministic)
amb = []
amb_js = []
for k in range(14):
    sz = int(r(14, 46))
    x = r(30, 1040)
    y0 = r(1500, 2050)
    dur = r(7, 13)
    amb.append(f'<i id="amb{k}" class="amb" style="left:{x}px;top:{y0}px;width:{sz}px;height:{sz}px"></i>')
    amb_js.append((k, dur, round(-(y0 + 120), 1), round(r(0, 6), 1), round(r(-40, 40), 1)))

# ------------------------------------------------------------------ audio
import subprocess
def mdur(p):
    return round(float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)],
                                      capture_output=True, text=True).stdout), 2)
audio = [f'<audio id="vo{i}" src="assets/vo{i}.mp3" data-start="{round(S[i] + LEAD, 2)}" data-duration="{mdur(COMP / f"assets/vo{i}.mp3")}" data-track-index="10" data-volume="1"></audio>'
         for i in range(8)]
audio.append(f'<audio id="bgm" src="assets/music.mp3" data-start="0" data-duration="{TOTAL}" data-track-index="11" data-volume="0.2"></audio>')

caps_html = "".join(f'<div id="cap{k}" class="cap"><span>{t}</span></div>' for k, (_, _, t) in enumerate(captions))

BODY = f'''<div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="1080" data-height="1920" data-fps="30">
<div id="bg" class="clip full" data-start="0" data-duration="{TOTAL}" data-track-index="0">
  <div class="base"></div><div id="glow" class="glow"></div>{"".join(amb)}<div class="vig"></div>
</div>
{scene(0, s1)}
{scene(1, s2)}
{scene(2, s3)}
{scene(3, s4)}
{scene(4, s5)}
{scene(5, s6)}
{scene(6, s7)}
{scene(7, s8)}
<div id="hero" class="clip" data-start="0" data-duration="{round(S[7], 2)}" data-track-index="3"><div class="orb"></div><div id="heroco2">CO₂</div></div>
<div id="caps" class="clip" data-start="0" data-duration="{TOTAL}" data-track-index="4">{caps_html}</div>
{chr(10).join(audio)}
</div>'''

# ------------------------------------------------------------------ timeline JS
J = []
a = J.append
a('const tl = gsap.timeline({ paused: true });')
a('const T = (n) => n;')
# ambient drift — finite repeats
for k, dur, dy, delay, dx in amb_js:
    rep = max(0, math.floor((TOTAL - delay) / dur) - 1)
    a(f'tl.fromTo("#amb{k}",{{y:0,x:0}},{{y:{dy},x:{dx},duration:{dur},ease:"none",repeat:{rep}}},{delay});')
a(f'tl.fromTo("#glow",{{scale:0.9,opacity:0.7}},{{scale:1.12,opacity:1,duration:{round(TOTAL / 2, 2)},ease:"sine.inOut",yoyo:true,repeat:1}},0);')

# scene in/out fades
for i in range(8):
    if i: a(f'tl.fromTo("#sc{i}",{{opacity:0}},{{opacity:1,duration:0.35,ease:"power2.out"}},{S[i]});')
    if i < 7:
        a(f'tl.to("#sc{i}",{{opacity:0,duration:0.3,ease:"power2.in"}},{round(S[i] + D[i] - 0.3, 2)});')

# heads (badge + title) for scenes 2-7
for i in range(1, 7):
    s = S[i]
    a(f'tl.fromTo("#b{i}",{{x:-60,opacity:0}},{{x:0,opacity:1,duration:0.5,ease:"power3.out"}},{round(s + 0.15, 2)});')
    a(f'tl.fromTo("#t{i}",{{y:60,opacity:0}},{{y:0,opacity:1,duration:0.7,ease:"expo.out"}},{round(s + 0.3, 2)});')

# S1 hook
a('tl.fromTo("#h1a",{y:16},{y:0,duration:0.8,ease:"power3.out"},0);')
a('tl.fromTo("#h1b",{scale:0.92,rotation:-4},{scale:1.08,rotation:0,duration:0.5,ease:"back.out(2.4)"},0.9);')
a('tl.to("#h1b",{scale:1,duration:0.4,ease:"power2.out"},1.4);')
a('tl.fromTo("#h1c",{y:20},{y:0,duration:0.6,ease:"expo.out"},2.0);')
a('tl.fromTo("#h1rule",{scaleX:0},{scaleX:1,duration:0.8,ease:"power2.inOut"},2.0);')
a('tl.to("#h1b",{scale:1.06,duration:0.9,ease:"sine.inOut",yoyo:true,repeat:1},2.6);')

# hero bubble journey (global time)
a('tl.fromTo("#hero",{y:640,scale:0,opacity:1},{scale:1,duration:0.7,ease:"back.out(2.5)"},0.6);')
a('tl.to("#hero",{y:340,duration:3.6,ease:"sine.inOut"},1.2);')
a(f'tl.to("#hero",{{y:0,scale:1.15,duration:1.0,ease:"power2.inOut"}},{S[1]});')
a(f'tl.to("#hero",{{scale:2.3,duration:0.8,ease:"power3.out"}},{S[2] + 0.2});')
a('tl.fromTo("#heroco2",{opacity:0,scale:0.5},{opacity:1,scale:1,duration:0.5,ease:"back.out(2)"},' + str(round(S[2] + 2.4, 2)) + ');')
a(f'tl.to("#heroco2",{{opacity:0,duration:0.3}},{round(S[3] - 0.2, 2)});')
a(f'tl.to("#hero",{{scale:0.6,x:-40,y:0,duration:0.9,ease:"power2.inOut"}},{S[3]});')
a(f'tl.to("#hero",{{x:220,y:142,scale:1.0,duration:1.2,ease:"bounce.out"}},{round(S[3] + 4.4, 2)});')
a(f'tl.to("#hero",{{scale:9,opacity:0,x:200,y:300,duration:0.8,ease:"power3.in"}},{round(S[4] + 0.05, 2)});')
a(f'tl.set("#hero",{{x:0,y:30,scale:0.35}},{round(S[5], 2)});')
a(f'tl.to("#hero",{{opacity:1,y:-40,duration:1.2,ease:"power2.out"}},{round(S[5] + 2.9, 2)});')
a(f'tl.set("#hero",{{x:0,y:200,scale:0,opacity:1}},{round(S[6], 2)});')
a(f'tl.to("#hero",{{scale:1.3,duration:0.5,ease:"back.out(2)"}},{round(S[6] + 0.3, 2)});')
a(f'tl.to("#hero",{{x:6,duration:0.05,ease:"none",yoyo:true,repeat:15}},{round(S[6] + 1.6, 2)});')
a(f'tl.to("#hero",{{scale:2.4,opacity:0,duration:0.22,ease:"power2.out"}},{round(S[6] + 2.75, 2)});')

# S2 grind: particles converge to a shield ring
s = S[1]
for k, (dx, dy) in enumerate(p_targets):
    t0 = round(s + 0.4 + (k % 18) * 0.02, 2)
    a(f'tl.fromTo("#p{k}",{{opacity:0,scale:0}},{{opacity:1,scale:1,duration:0.4,ease:"power2.out"}},{t0});')
    a(f'tl.to("#p{k}",{{x:{dx},y:{dy},rotation:{(k * 37) % 180},duration:1.6,ease:"power3.inOut"}},{round(s + 2.6 + (k % 12) * 0.04, 2)});')
a(f'tl.fromTo("#l2",{{opacity:0,x:30}},{{opacity:1,x:0,duration:0.6,ease:"power2.out"}},{round(s + 4.3, 2)});')

# S3 CO2
s = S[2]
a(f'tl.fromTo("#mol",{{opacity:0,y:40}},{{opacity:1,y:0,duration:0.6,ease:"power3.out"}},{round(s + 2.2, 2)});')
for k, el in enumerate(["#atO1", "#atC", "#atO2"]):
    a(f'tl.fromTo("{el}",{{scale:0}},{{scale:1,duration:0.5,ease:"back.out(2.4)"}},{round(s + 2.3 + k * 0.15, 2)});')
a(f'tl.fromTo(["#bd1","#bd2"],{{scaleX:0}},{{scaleX:1,duration:0.4,ease:"power2.out"}},{round(s + 2.8, 2)});')
for k, (dx, dy, sc) in enumerate(bud_paths):
    t0 = round(s + 5.2 + k * 0.18, 2)
    a(f'tl.fromTo("#bud{k}",{{x:0,y:0,scale:0,opacity:1}},{{x:{dx},y:{dy},scale:{sc * 2.2},duration:1.6,ease:"power2.out"}},{t0});')
    a(f'tl.to("#bud{k}",{{opacity:0,duration:0.5}},{round(t0 + 1.4, 2)});')
a(f'tl.fromTo("#l3",{{opacity:0,y:20}},{{opacity:1,y:0,duration:0.5}},{round(s + 3.4, 2)});')

# S4 heat
s = S[3]
a(f'tl.fromTo("#tfill",{{scaleY:0.12}},{{scaleY:0.55,duration:{round(D[3] - 1, 2)},ease:"sine.inOut"}},{round(s + 0.4, 2)});')
for k in range(4):
    a(f'tl.fromTo("#fl{k}",{{scaleY:0.6,scaleX:0.9}},{{scaleY:1,scaleX:1,duration:0.45,ease:"sine.inOut",yoyo:true,repeat:{int((D[3] - 1) / 0.45) - 1}}},{round(s + 0.3 + k * 0.1, 2)});')
for k in range(N_STACK):
    a(f'tl.fromTo("#st{k}",{{scale:0,opacity:0,y:60}},{{scale:1,opacity:1,y:0,duration:0.5,ease:"back.out(1.8)"}},{round(s + 2.6 + k * 0.16, 2)});')
a(f'tl.fromTo("#l4",{{opacity:0,x:30}},{{opacity:1,x:0,duration:0.5}},{round(s + 2.2, 2)});')

# S5 membrane
s = S[4]
a(f'tl.fromTo("#mem",{{scale:0.55,opacity:0}},{{scale:1,opacity:1,duration:1.0,ease:"expo.out"}},{round(s + 0.4, 2)});')
a(f'tl.fromTo("#mem2",{{opacity:0}},{{opacity:1,duration:0.8}},{round(s + 3.2, 2)});')
for k in range(9):
    a(f'tl.fromTo("#oil{k}",{{opacity:0,x:-80,y:-60,scale:0.4}},{{opacity:1,x:0,y:0,scale:1,duration:0.7,ease:"power3.out"}},{round(s + 1.6 + k * 0.08, 2)});')
for k in range(11):
    a(f'tl.fromTo("#pr{k}",{{opacity:0,scale:0}},{{opacity:1,scale:1,duration:0.35,ease:"back.out(2)"}},{round(s + 2.4 + k * 0.07, 2)});')
a(f'tl.fromTo("#l5a",{{opacity:0,x:-30}},{{opacity:1,x:0,duration:0.5}},{round(s + 1.7, 2)});')
a(f'tl.fromTo("#l5b",{{opacity:0,x:-30}},{{opacity:1,x:0,duration:0.5}},{round(s + 2.4, 2)});')
a(f'tl.fromTo("#l5c",{{opacity:0,y:20}},{{opacity:1,y:0,duration:0.5}},{round(s + 3.6, 2)});')

# S6 cezve
s = S[5]
a(f'tl.fromTo("#cezve",{{y:120,opacity:0}},{{y:0,opacity:1,duration:0.8,ease:"power3.out"}},{round(s + 0.2, 2)});')
a(f'tl.fromTo("#foam",{{scaleY:0.05,scaleX:0.9}},{{scaleY:1,scaleX:1,duration:2.6,ease:"power1.inOut"}},{round(s + 2.3, 2)});')
a(f'tl.fromTo("#ar1",{{x:-60,opacity:0}},{{x:40,opacity:1,duration:0.6,ease:"power2.out",yoyo:true,repeat:3}},{round(s + 1.4, 2)});')
a(f'tl.fromTo("#ar2",{{x:60,opacity:0}},{{x:-40,opacity:1,duration:0.6,ease:"power2.out",yoyo:true,repeat:3}},{round(s + 1.4, 2)});')
a(f'tl.fromTo("#l6",{{opacity:0,y:20}},{{opacity:1,y:0,duration:0.5}},{round(s + 3.0, 2)});')

# S7 boil
s = S[6]
a(f'tl.fromTo("#redwash",{{opacity:0}},{{opacity:1,duration:0.4}},{round(s + 0.1, 2)});')
a(f'tl.fromTo("#t6",{{x:0}},{{x:10,duration:0.05,ease:"none",yoyo:true,repeat:11}},{round(s + 1.1, 2)});')
for k in range(16):
    t0 = round(s + 0.3 + k * 0.05, 2)
    a(f'tl.fromTo("#pop{k}",{{scale:0,opacity:0}},{{scale:1,opacity:1,duration:0.4,ease:"back.out(2)"}},{t0});')
    a(f'tl.to("#pop{k}",{{scale:1.7,opacity:0,duration:0.22,ease:"power2.out"}},{round(s + 2.5 + (k % 8) * 0.06, 2)});')
a(f'tl.fromTo("#stamp",{{scale:2.2,opacity:0,rotation:-14}},{{scale:1,opacity:1,rotation:-7,duration:0.35,ease:"power4.in"}},{round(s + 2.6, 2)});')
a(f'tl.to("#redwash",{{opacity:0.35,duration:0.6}},{round(s + 4.1, 2)});')
a(f'tl.fromTo("#save",{{y:60,opacity:0}},{{y:0,opacity:1,duration:0.6,ease:"expo.out"}},{round(s + 4.1, 2)});')

# S8 outro
s = S[7]
a(f'tl.fromTo("#t7",{{y:-40,opacity:0}},{{y:0,opacity:1,duration:0.8,ease:"expo.out"}},{round(s + 0.2, 2)});')
a(f'tl.fromTo("#cup",{{scale:0.6,opacity:0,rotation:-25}},{{scale:1,opacity:1,rotation:0,duration:1.2,ease:"power3.out"}},{round(s + 0.3, 2)});')
a(f'tl.fromTo("#crema",{{scale:0.2}},{{scale:1,duration:1.6,ease:"power2.out"}},{round(s + 0.8, 2)});')
a(f'tl.to("#cup",{{rotation:12,duration:{round(D[7] - 1.6, 2)},ease:"none"}},{round(s + 1.5, 2)});')
tip_t = [0.35, 1.45, 2.43]
for k, tt in enumerate(tip_t):
    a(f'tl.fromTo("#tip{k}",{{x:-80,opacity:0}},{{x:0,opacity:1,duration:0.5,ease:"back.out(1.6)"}},{round(s + tt, 2)});')
a(f'tl.fromTo("#afiyet",{{scale:0.7,opacity:0}},{{scale:1,opacity:1,duration:0.7,ease:"back.out(2)"}},{round(s + 5.3, 2)});')
a(f'tl.fromTo("#cta",{{opacity:0}},{{opacity:1,duration:0.6}},{round(s + 4.4, 2)});')

# captions
for k, (t0, t1, _) in enumerate(captions):
    a(f'tl.fromTo("#cap{k}",{{opacity:0,y:14}},{{opacity:1,y:0,duration:0.14,ease:"power2.out"}},{t0});')
    a(f'tl.to("#cap{k}",{{opacity:0,duration:0.1}},{round(max(t0 + 0.2, t1 - 0.1), 2)});')

# music fade-out
a(f'tl.fromTo("#bgm",{{volume:0.2}},{{volume:0,duration:1.8,ease:"none"}},{round(TOTAL - 1.9, 2)});')
a('window.__timelines = window.__timelines || {};')
a('window.__timelines["main"] = tl;')
a('tl.seek(0);')

HTML = f'''<!doctype html>
<html lang="tr" data-resolution="portrait">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1920" />
<title>Türk kahvesi neden köpürür? — Kabarcığın yolculuğu</title>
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
print("wrote", COMP / "index.html", "duration", TOTAL, "captions", len(captions))
