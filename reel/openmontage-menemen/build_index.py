#!/usr/bin/env python3
"""Generate composition/index.html — "Çakallı menemeni — Tescilli dört kural".

HyperFrames atelier composition, 1080x1920, 45 s. One continuous narration clip (no gaps);
scene cuts and captions come from the ElevenLabs word timestamps (assets/audio/words.json).
Text stays inside the Reels safe band (y 288–1248, x 120–888); the hero sahan lives in the lower band.
"""
import json
import math
import random
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
COMP = HERE / "composition"
SEC = json.loads((HERE / "checkpoint_script.json").read_text())["artifacts"]["script"]["sections"]
WORDS = json.loads((HERE / "assets/audio/words.json").read_text())
TOTAL = 45.0
S = [s["start_seconds"] for s in SEC]
D = [round(s["end_seconds"] - s["start_seconds"], 2) for s in SEC]
LEAD = 0.25
FIRST = [0, 12, 27, 38, 47, 59, 66, 75, len(WORDS)]
rng = random.Random(11)


def r(a, b):
    return round(rng.uniform(a, b), 1)


def W(i):
    """video time of word i"""
    return round(LEAD + WORDS[i][1], 2)


def word_at(sec, text):
    for i in range(FIRST[sec], FIRST[sec + 1]):
        if WORDS[i][0].startswith(text):
            return W(i)
    raise KeyError(text)


def mdur(p):
    return round(float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)],
                                      capture_output=True, text=True).stdout), 2)


# ------------------------------------------------------------------ captions
CHUNKS = [
    [("Samsun'un en meşhur kahvaltısı:", 4, "skip"), ("Çakallı menemeni.", 2, "skip"), ("Peki onu sıradan menemenden ayıran ne?", 6)],
    [("Adını Kavak ilçesindeki Çakallı'dan alıyor.", 5), ("Samsun-Ankara yolunun bu durağında", 4), ("bugün yirmi beşe yakın menemenci var.", 6, "skip")],
    [("Ve iki bin yirmide,", 4), ("Türk Patent'ten", 2), ("geleneksel ürün adı tescili aldı.", 5, "skip")],
    [("Bir: soğan yok.", 3, "skip"), ("Sadece yeşil biber,", 3), ("bol tereyağında kavrulur.", 3)],
    [("İki: domatesin kabuğu soyulur,", 4), ("küçük doğranır, karıştırılarak pişer", 4), ("ve püre gibi ezilir.", 4)],
    [("Üç: yumurtanın akı değil,", 4), ("yalnızca sarısı girer.", 3)],
    [("Dört: en son kaşar eklenir;", 5), ("menemen ipek gibi bağlanır.", 4)],
    [("Tereyağı, sarı, kaşar.", 3, "skip"), ("Ekmeğinizi hazırlayın.", 2), ("Afiyet olsun!", 2, "skip")],
]
captions = []
for i, chunks in enumerate(CHUNKS):
    assert sum(c[1] for c in chunks) == FIRST[i + 1] - FIRST[i], (i, sum(c[1] for c in chunks), FIRST[i + 1] - FIRST[i])
    k, spans = FIRST[i], []
    for ch in chunks:
        text, n = ch[0], ch[1]
        spans.append((W(k), round(LEAD + WORDS[k + n - 1][2], 2), None if len(ch) > 2 else text))
        k += n
    for j, (a, b, text) in enumerate(spans):
        end = spans[j + 1][0] if j + 1 < len(spans) else min(b + 0.6, S[i] + D[i] + 0.15)
        if text:
            captions.append((round(a, 2), round(end, 2), text))


def scene(i, inner):
    return (f'<section id="sc{i}" class="clip scene" data-start="{S[i]}" data-duration="{D[i]}" data-track-index="2">\n'
            f'{inner}\n</section>')


def head(i, badge, title_html, badge_cls=""):
    return (f'<div class="head"><div id="b{i}" class="badge {badge_cls}">{badge}</div>'
            f'<h2 id="t{i}" class="title">{title_html}</h2></div>')


# ------------------------------------------------------------------ the sahan (copper pan)
PEPPERS = [(-150, -30), (-60, 30), (40, -45), (140, 20), (-110, 50), (90, -10), (0, 10), (190, -40)]
CUBES = [(r(-220, 220), r(-60, 60)) for _ in range(14)]
STRANDS = [(-170, -20), (-80, 30), (10, -40), (100, 20), (180, -10), (-30, 50), (60, -60)]


def pan_svg(p, finished=False):
    """p = id prefix. finished=True draws a static finished menemen (hook scene)."""
    hid = (lambda n: "") if finished else (lambda n: f' id="{p}{n}"')
    sauce_fill = "#d9531f" if finished else "#d23a22"
    peppers = "".join(f'<circle{hid(f"pep{k}")} cx="{x}" cy="{y}" r="17" fill="none" stroke="#5fa24a" stroke-width="8"/>'
                      for k, (x, y) in enumerate(PEPPERS))
    cubes = "".join(f'<rect{hid(f"cube{k}")} x="{x - 11}" y="{y - 9}" width="22" height="18" rx="4" fill="#ee5a3a"/>' for k, (x, y) in enumerate(CUBES))
    strands = "".join(f'<path{hid(f"str{k}")} d="M{x - 40},{y} C{x - 15},{y - 22} {x + 15},{y + 22} {x + 40},{y}" stroke="#fff1c4" stroke-width="10" '
                      f'fill="none" stroke-linecap="round"/>' for k, (x, y) in enumerate(STRANDS))
    yolks = "".join(f'<g{hid(f"yolk{k}")}><circle cx="{x}" cy="0" r="30" fill="#ffae17"/><circle cx="{x - 9}" cy="-9" r="8" fill="#ffe08a"/></g>'
                    for k, x in enumerate((-70, 70)))
    if finished:
        inner = (f'<ellipse cx="0" cy="0" rx="290" ry="104" fill="{sauce_fill}"/>{peppers}'
                 f'<g opacity=".85">{strands}</g><ellipse cx="-80" cy="-40" rx="120" ry="22" fill="#fff" opacity=".18"/>')
    else:
        inner = (f'<ellipse id="{p}butter" cx="0" cy="0" rx="70" ry="28" fill="#f6d36b"/>'
                 f'<ellipse id="{p}sauce" cx="0" cy="0" rx="290" ry="104" fill="{sauce_fill}"/>'
                 f'<g id="{p}peps">{peppers}</g><g id="{p}cubes">{cubes}</g>'
                 f'<path id="{p}swirl" d="M0,0 C40,-30 90,0 70,40 C40,80 -60,70 -90,20 C-120,-40 -40,-90 40,-80" stroke="#f58a5c" '
                 f'stroke-width="9" fill="none" stroke-linecap="round" opacity="0"/>'
                 f'{yolks}<g id="{p}cheese">{strands}</g>'
                 f'<ellipse id="{p}sheen" cx="-80" cy="-40" rx="120" ry="22" fill="#fff" opacity="0"/>')
    return f'''<svg viewBox="-360 -160 720 320" width="720" height="320">
  <defs><linearGradient id="{p}cu" x1="0" x2="1"><stop offset="0" stop-color="#8a4a22"/><stop offset=".45" stop-color="#e09155"/>
  <stop offset=".6" stop-color="#f3b07a"/><stop offset="1" stop-color="#7a3d1a"/></linearGradient>
  <clipPath id="{p}clip"><ellipse cx="0" cy="0" rx="290" ry="104"/></clipPath></defs>
  <rect x="-360" y="-14" width="70" height="28" rx="12" fill="#a65a2a"/><rect x="290" y="-14" width="70" height="28" rx="12" fill="#a65a2a"/>
  <ellipse cx="0" cy="18" rx="322" ry="128" fill="#5a2c12"/>
  <ellipse cx="0" cy="0" rx="322" ry="124" fill="url(#{p}cu)"/>
  <ellipse cx="0" cy="0" rx="290" ry="104" fill="#2a1710"/>
  <g clip-path="url(#{p}clip)">{inner}</g>
</svg>'''


# ---- S0 hook ----
s0 = '''<div class="hook">
  <div id="h0a" class="hook-l0">Samsun'un en meşhur kahvaltısı</div>
  <div id="h0b" class="hook-l1">Çakallı</div>
  <div id="h0c" class="hook-l2">menemeni</div>
</div>''' + f'<div id="pan0" class="pan-wrap">{pan_svg("f0", finished=True)}</div>' + "".join(
    f'<svg id="st0{k}" class="steam" style="left:{360 + k * 120}px;top:1130px" viewBox="0 0 60 220" width="60" height="220">'
    f'<path d="M30,220 C0,180 60,140 30,110 C0,80 60,40 30,0" stroke="rgba(251,239,217,.4)" stroke-width="7" fill="none" stroke-linecap="round"/></svg>'
    for k in range(4))

# ---- S1 origin map ----
MAP = '''<svg class="map" viewBox="0 0 480 460" width="480" height="460">
  <path d="M10,40 C80,10 140,60 220,30 C300,0 360,50 470,20" stroke="#4f7fb3" stroke-width="10" fill="none" stroke-linecap="round" opacity=".7"/>
  <path id="road" d="M400,70 C380,150 300,170 260,230 C220,290 160,330 70,410" stroke="#f6c445" stroke-width="10" fill="none" stroke-linecap="round" stroke-dasharray="560" stroke-dashoffset="560"/>
  <circle cx="400" cy="70" r="16" fill="#fbefd9"/><circle cx="70" cy="410" r="16" fill="#fbefd9"/>
  <g id="pin"><circle cx="260" cy="230" r="26" fill="#e0442e"/><circle cx="260" cy="230" r="10" fill="#fbefd9"/></g>
</svg>'''
s1 = head(1, "KÖKEN", 'Kavak · <em>Çakallı</em>') + f'''
<div class="map-wrap">{MAP}
  <div class="mlab" style="left:215px;top:84px">Samsun</div>
  <div id="mlc" class="mlab big" style="left:300px;top:250px">Çakallı</div>
  <div class="mlab" style="left:90px;top:400px">Ankara</div>
</div>
<div id="cnt1" class="count1"><div class="n">≈25</div><div class="u">menemenci</div><div class="src">Kaynak: Milliyet</div></div>
<div class="road"><div id="dash1" class="dashes"></div></div>'''

# ---- S2 registry seal ----
SEAL = '''<svg viewBox="-150 -150 300 300" width="300" height="300">
  <defs><path id="sealc" d="M0,-112 A112,112 0 1,1 -0.1,-112"/></defs>
  <circle r="146" fill="#e0442e"/><circle r="130" fill="none" stroke="#fbefd9" stroke-width="4" stroke-dasharray="6 8"/>
  <g id="sealtext" data-layout-ignore="true"><text data-layout-ignore="true" font-family="Inter" font-weight="700" font-size="25" letter-spacing="5" fill="#fbefd9">
  <textPath href="#sealc">TESCİLLİ · TESCİLLİ · TESCİLLİ · TESCİLLİ ·</textPath></text></g>
  <circle r="78" fill="#fbefd9"/>
  <text y="16" text-anchor="middle" font-family="Fraunces" font-weight="900" font-size="54" fill="#8c1f10">2020</text>
</svg>'''
s2 = head(2, "TESCİL", 'Geleneksel <em>ürün adı</em>') + f'''
<div id="seal" class="seal">{SEAL}</div>
<div id="card2" class="card2"><div class="l1">TÜRKPATENT · C2019/105</div><div class="l2">25.02.2020 · Samsun Ticaret Borsası</div></div>'''

# ---- S3 no onion ----
ONION = '''<svg viewBox="-110 -130 220 250" width="220" height="250">
  <path d="M0,-120 C10,-90 20,-80 30,-70 C90,-40 105,30 70,80 C45,112 -45,112 -70,80 C-105,30 -90,-40 -30,-70 C-20,-80 -10,-90 0,-120 Z" fill="#9b5a8c"/>
  <path d="M-30,-60 C-60,0 -50,60 -20,100 M30,-60 C60,0 50,60 20,100 M0,-80 L0,105" stroke="#c78fb7" stroke-width="5" fill="none"/>
</svg>'''
PEPPER = '''<svg viewBox="-40 -110 80 220" width="80" height="220"><path d="M0,-100 C30,-60 38,40 6,100 C-4,110 -30,60 -28,0 C-26,-60 -14,-90 0,-100 Z" fill="#5fa24a"/>
  <path d="M0,-100 C-4,-120 10,-130 18,-126" stroke="#3d6e2e" stroke-width="8" fill="none" stroke-linecap="round"/></svg>'''
BUTTER = '''<svg viewBox="-90 -60 180 120" width="180" height="120"><path d="M-80,-10 L-20,-50 L80,-30 L80,30 L20,55 L-80,30 Z" fill="#f6d36b"/>
  <path d="M-80,-10 L20,10 L80,-30 M20,10 L20,55" stroke="#e2b23e" stroke-width="5" fill="none"/></svg>'''
s3 = head(3, "1 / 4", 'Soğan <em>yok!</em>') + f'''
<div id="onion3" class="onion">{ONION}<div id="x3a" class="xline a"></div><div id="x3b" class="xline b"></div></div>
<div id="arrow3" class="arrow3">→</div>
<div id="pep3" class="pep3">{PEPPER}</div><div id="but3" class="but3">{BUTTER}</div>'''

# ---- S4 tomato: peel, dice, mash ----
TOMATO = '''<svg viewBox="-90 -90 180 180" width="180" height="180"><circle r="80" fill="#e0442e"/>
  <path d="M-20,-78 L0,-60 L20,-78 M0,-60 L0,-88" stroke="#5fa24a" stroke-width="9" fill="none" stroke-linecap="round"/>
  <ellipse cx="-30" cy="-30" rx="18" ry="10" fill="#ff8a70" opacity=".7"/></svg>'''
cubes4 = "".join(f'<i id="c4{k}" class="cube4" style="left:{(k % 4) * 46}px;top:{(k // 4) * 46}px"></i>' for k in range(12))
s4 = head(4, "2 / 4", 'Domates: <em>soy, doğra, ez</em>') + f'''
<div class="steps4">
  <div class="st4" style="left:0"><div id="tom4" class="tom4">{TOMATO}<div id="peel4" class="peel4"></div></div><div id="lab4a" class="lab4">soy</div></div>
  <div class="st4" style="left:270px"><div class="grid4">{cubes4}</div><div id="lab4b" class="lab4">≤ 1 cm</div></div>
  <div class="st4" style="left:540px"><div class="bowl4"><div id="pure4" class="pure4"></div></div><div id="lab4c" class="lab4">ez</div></div>
</div>'''

# ---- S5 yolk only ----
s5 = head(5, "3 / 4", 'Sadece <em>sarısı</em>') + '''
<div class="egg5"><div id="white5" class="white5"></div><span id="xw5" class="nope">ak ✗</span>
  <div id="y5a" class="yolk5" style="left:300px"></div><div id="y5b" class="yolk5" style="left:450px"></div>
  <div id="ok5" class="ok5">2 sarı ✓</div></div>'''

# ---- S6 kaşar ----
shreds = "".join(f'<i id="sh{k}" class="shred" style="left:{r(440, 640)}px;top:{r(880, 960)}px;transform:rotate({int(r(-60, 60))}deg)"></i>' for k in range(22))
s6 = head(6, "4 / 4", 'En son <em>kaşar</em>') + f'''
<div id="grater" class="grater"><div class="holes"></div><div class="block"></div></div>
<div class="layer">{shreds}</div>'''

# ---- S7 outro: registered measures + sources ----
MEAS = [("230 g", "domates", ""), ("50 g", "tereyağı", "hl"), ("2", "yumurta sarısı", "hl"), ("35 g", "kaşar", "hl"), ("10 g", "yeşil biber", "")]
rows = "".join(f'<div id="m{k}" class="mrow {c}"><span class="q">{q}</span><span class="w">{w}</span></div>' for k, (q, w, c) in enumerate(MEAS))
SRC_LINE = ("Kaynaklar: TÜRKPATENT Coğrafi İşaretler Portalı (C2019/105) · Küre Ansiklopedisi · "
            "Kavak Kaymakamlığı · Milliyet · Cumhuriyet · yemek.com")
s7 = '''<div class="head"><div id="b7" class="badge">TESCİLLİ ÖLÇÜ · 1 PORSİYON</div></div>
<div class="meas">''' + rows + f'''</div>
<div id="afiyet" class="afiyet">Afiyet olsun!</div>
<div id="src7" class="src7">{SRC_LINE}</div>
<div id="bread" class="bread"></div>'''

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
:root{--ink:#140c0a;--cream:#fbefd9;--amber:#f6c445;--tomato:#e0442e;--green:#5fa24a;--copper:#c8743a;
  --serif:'Fraunces',Georgia,serif;--sans:'Inter',system-ui,sans-serif}
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1080px;height:1920px;overflow:hidden;background:var(--ink)}
#root{position:relative;width:1080px;height:1920px;overflow:hidden;font-family:var(--sans);color:var(--cream)}
.full{position:absolute;inset:0;width:1080px;height:1920px}
#bg .base{position:absolute;inset:0;background:radial-gradient(ellipse 950px 1200px at 50% 60%,#3a2219 0%,#22140f 50%,#0d0706 100%)}
#bg .glow{position:absolute;left:140px;top:1000px;width:800px;height:800px;border-radius:50%;
  background:radial-gradient(circle,rgba(224,68,46,.24) 0%,rgba(224,68,46,0) 65%)}
.scene{position:absolute;inset:0;width:1080px;height:1920px}
.layer{position:absolute;inset:0}
.head{position:absolute;left:130px;right:192px;top:300px}
.badge{display:inline-block;font:700 34px/1 var(--sans);letter-spacing:.12em;color:var(--ink);background:var(--amber);padding:14px 26px;border-radius:40px}
.title{margin-top:28px;font:900 92px/1.02 var(--serif);letter-spacing:-.02em;color:var(--cream)}
.title em{font-style:italic;font-weight:600;color:var(--amber)}
.steam{position:absolute}
/* hook */
.hook{position:absolute;left:120px;right:192px;top:330px;text-align:center}
.hook-l0{font:700 44px/1.2 var(--sans);color:var(--amber);letter-spacing:.02em}
.hook-l1{font:600 italic 170px/1 var(--serif);color:var(--tomato);margin-top:26px}
.hook-l2{font:900 130px/1 var(--serif);color:var(--cream);margin-top:6px}
.pan-wrap{position:absolute;left:180px;top:1310px;width:720px;height:320px}
/* origin */
.map-wrap{position:absolute;left:120px;top:600px;width:480px;height:460px}
.map{position:absolute;inset:0}
.mlab{position:absolute;font:700 34px/1 var(--sans);color:var(--cream)}
.mlab.big{font:600 italic 56px/1 var(--serif);color:var(--amber)}
.count1{position:absolute;left:640px;top:720px;width:250px;text-align:center}
.count1 .n{font:900 128px/1 var(--serif);color:var(--cream)}
.count1 .u{font:700 36px/1.2 var(--sans);color:var(--amber)}
.count1 .src{margin-top:14px;font:500 28px/1.2 var(--sans);color:rgba(251,239,217,.7)}
.road{position:absolute;left:0;top:1420px;width:1080px;height:170px;background:#2b2320;border-top:6px solid #4a3d38;border-bottom:6px solid #4a3d38;overflow:hidden}
.dashes{position:absolute;left:0;top:76px;width:2400px;height:16px;background:repeating-linear-gradient(90deg,#f6c445 0 90px,transparent 90px 180px)}
/* registry */
.seal{position:absolute;left:390px;top:590px;width:300px;height:300px}
.card2{position:absolute;left:130px;right:192px;top:930px;text-align:center;padding:24px 20px;border:3px solid rgba(246,196,69,.6);border-radius:22px;background:rgba(251,239,217,.06)}
.card2 .l1{font:700 40px/1.2 var(--sans);color:var(--cream);letter-spacing:.04em}
.card2 .l2{margin-top:10px;font:500 30px/1.2 var(--sans);color:rgba(251,239,217,.8)}
/* no onion */
.onion{position:absolute;left:150px;top:660px;width:220px;height:250px}
.xline{position:absolute;left:-20px;top:115px;width:260px;height:20px;border-radius:10px;background:var(--tomato);transform-origin:50% 50%}
.xline.a{transform:rotate(45deg)}.xline.b{transform:rotate(-45deg)}
.arrow3{position:absolute;left:420px;top:720px;font:900 110px/1 var(--serif);color:var(--amber)}
.pep3{position:absolute;left:600px;top:640px;width:80px;height:220px}
.but3{position:absolute;left:690px;top:800px;width:180px;height:120px}
/* tomato */
.steps4{position:absolute;left:130px;top:650px;width:760px;height:420px}
.st4{position:absolute;top:0;width:220px;height:420px}
.tom4{position:absolute;left:20px;top:20px;width:180px;height:180px}
.peel4{position:absolute;left:30px;top:20px;width:120px;height:26px;border-radius:13px;background:#b72d1b;transform-origin:0 50%}
.grid4{position:absolute;left:20px;top:40px;width:180px;height:140px}
.cube4{position:absolute;width:38px;height:38px;border-radius:7px;background:var(--tomato)}
.bowl4{position:absolute;left:10px;top:60px;width:200px;height:120px;border-radius:0 0 100px 100px;background:#e9dcc6;overflow:hidden}
.pure4{position:absolute;left:0;right:0;bottom:0;height:100%;background:linear-gradient(#e85434,#b92a17);transform-origin:50% 100%}
.lab4{position:absolute;left:0;right:0;top:240px;text-align:center;font:700 44px/1 var(--sans);color:var(--amber)}
/* yolk */
.egg5{position:absolute;left:130px;top:620px;width:760px;height:460px}
.white5{position:absolute;left:30px;top:60px;width:300px;height:220px;border-radius:48% 52% 45% 55%/55% 45% 55% 45%;background:#fbf6ec}
.nope{position:absolute;left:110px;top:300px;font:700 44px/1 var(--sans);color:var(--tomato);white-space:nowrap}
.yolk5{position:absolute;top:110px;width:120px;height:120px;border-radius:50%;background:radial-gradient(circle at 35% 35%,#ffe08a 0%,#ffae17 45%,#e8890a 100%)}
.ok5{position:absolute;left:300px;top:290px;width:300px;text-align:center;font:700 44px/1 var(--sans);color:var(--amber)}
/* kaşar */
.grater{position:absolute;left:420px;top:600px;width:240px;height:300px}
.grater .holes{position:absolute;inset:0;border-radius:20px;background:#b9bec7;
  background-image:radial-gradient(circle,#5b606b 7px,transparent 8px);background-size:40px 40px}
.grater .block{position:absolute;left:30px;top:-40px;width:180px;height:90px;border-radius:12px;background:#ffe39a}
.shred{position:absolute;width:44px;height:10px;border-radius:5px;background:#ffe9a8}
/* outro */
.meas{position:absolute;left:150px;right:210px;top:400px;display:flex;flex-direction:column;gap:14px}
.mrow{display:flex;align-items:center;gap:26px;padding:16px 26px;border-radius:18px;background:rgba(251,239,217,.07);border:2px solid rgba(251,239,217,.14)}
.mrow .q{width:150px;font:900 52px/1 var(--serif);color:var(--cream)}
.mrow .w{font:600 42px/1 var(--sans);color:rgba(251,239,217,.9)}
.mrow.hl .q{color:var(--amber)}
.afiyet{position:absolute;left:120px;right:192px;top:900px;text-align:center;font:600 italic 92px/1 var(--serif);color:var(--tomato)}
.src7{position:absolute;left:130px;right:192px;top:1020px;text-align:center;font:500 28px/1.35 var(--sans);color:rgba(251,239,217,.75)}
.bread{position:absolute;left:640px;top:1230px;width:230px;height:120px;border-radius:60px 60px 24px 24px;
  background:linear-gradient(#d99a52,#b8732f);border:10px solid #8a5222;transform-origin:20% 100%}
/* captions */
#caps{position:absolute;left:0;top:0;width:1080px;height:1920px}
.cap{position:absolute;left:130px;right:200px;bottom:690px;text-align:center;opacity:0}
.cap span{display:inline-block;font:700 46px/1.25 var(--sans);color:#fff;background:rgba(10,6,4,.76);padding:12px 26px;border-radius:18px}
'''

# ------------------------------------------------------------------ audio, hero pan, captions
NARR = COMP / "assets/narration.mp3"
audio = [f'<audio id="vo" src="assets/narration.mp3" data-start="{LEAD}" data-duration="{mdur(NARR)}" data-track-index="10" data-volume="1"></audio>',
         f'<audio id="bgm" src="assets/music.mp3" data-start="0" data-duration="{TOTAL}" data-track-index="11" data-volume="0.18"></audio>']
caps_html = "".join(f'<div id="cap{k}" class="cap"><span>{t}</span></div>' for k, (_, _, t) in enumerate(captions))
PAN = (f'<div id="hero" class="clip pan-wrap" data-start="{S[3]}" data-duration="{round(TOTAL - S[3], 2)}" data-track-index="3">'
       f'{pan_svg("p")}</div>')

BODY = f'''<div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="1080" data-height="1920" data-fps="30">
<div id="bg" class="clip full" data-start="0" data-duration="{TOTAL}" data-track-index="0"><div class="base"></div><div id="glow" class="glow"></div></div>
{scene(0, s0)}
{scene(1, s1)}
{scene(2, s2)}
{scene(3, s3)}
{scene(4, s4)}
{scene(5, s5)}
{scene(6, s6)}
{scene(7, s7)}
{PAN}
<div id="caps" class="clip" data-start="0" data-duration="{TOTAL}" data-track-index="4">{caps_html}</div>
{chr(10).join(audio)}
</div>'''

# ------------------------------------------------------------------ timeline
J = []
a = J.append
a('const tl = gsap.timeline({ paused: true });')
a(f'tl.fromTo("#glow",{{scale:0.9,opacity:0.7}},{{scale:1.12,opacity:1,duration:{round(TOTAL / 2, 2)},ease:"sine.inOut",yoyo:true,repeat:1}},0);')
for i in range(8):
    if i:
        a(f'tl.fromTo("#sc{i}",{{opacity:0}},{{opacity:1,duration:0.3,ease:"power2.out"}},{S[i]});')
    if i < 7:
        a(f'tl.to("#sc{i}",{{opacity:0,duration:0.25,ease:"power2.in"}},{round(S[i] + D[i] - 0.25, 2)});')
for i in range(1, 7):
    a(f'tl.fromTo("#b{i}",{{x:-60,opacity:0}},{{x:0,opacity:1,duration:0.45,ease:"power3.out"}},{round(S[i] + 0.1, 2)});')
    a(f'tl.fromTo("#t{i}",{{y:60,opacity:0}},{{y:0,opacity:1,duration:0.6,ease:"expo.out"}},{round(S[i] + 0.2, 2)});')

# S0 hook (visible at frame 0)
a('tl.fromTo("#h0b",{scale:0.94},{scale:1.06,duration:0.5,ease:"back.out(2.4)"},' + str(round(word_at(0, "Çakallı") - 0.1, 2)) + ');')
a('tl.to("#h0b",{scale:1,duration:0.4,ease:"power2.out"},' + str(round(word_at(0, "Çakallı") + 0.4, 2)) + ');')
a('tl.fromTo("#h0c",{y:18},{y:0,duration:0.6,ease:"expo.out"},' + str(round(word_at(0, "menemeni") - 0.1, 2)) + ');')
a('tl.fromTo("#pan0",{y:140,opacity:0.3},{y:0,opacity:1,duration:1.2,ease:"power3.out"},0.2);')
a(f'tl.to("#pan0",{{y:-14,duration:{round(D[0] - 1.6, 2)},ease:"sine.inOut"}},1.4);')
for k in range(4):
    a(f'tl.fromTo("#st0{k}",{{y:60,opacity:0,scaleY:0.6}},{{y:-90,opacity:1,scaleY:1,duration:1.3,ease:"sine.out",yoyo:true,repeat:3}},{round(0.5 + k * 0.3, 2)});')

# S1 origin
s = S[1]
a(f'tl.to("#road",{{attr:{{"stroke-dashoffset":0}},duration:1.6,ease:"power2.inOut"}},{round(s + 0.5, 2)});')
a(f'tl.fromTo("#pin",{{scale:0,transformOrigin:"50% 50%"}},{{scale:1,duration:0.5,ease:"back.out(2.4)"}},{round(word_at(1, "Çakallı") - 0.1, 2)});')
a(f'tl.fromTo("#mlc",{{opacity:0,x:-20}},{{opacity:1,x:0,duration:0.4}},{round(word_at(1, "Çakallı"), 2)});')
a(f'tl.fromTo("#cnt1",{{opacity:0,scale:0.7}},{{opacity:1,scale:1,duration:0.5,ease:"back.out(2)"}},{round(word_at(1, "yirmi") - 0.15, 2)});')
a(f'tl.fromTo("#dash1",{{x:0}},{{x:-1080,duration:{D[1]},ease:"none"}},{s});')

# S2 registry
s = S[2]
a(f'tl.fromTo("#seal",{{scale:2,opacity:0,rotation:-20}},{{scale:1,opacity:1,rotation:0,duration:0.45,ease:"power4.in"}},{round(word_at(2, "iki") - 0.05, 2)});')
a(f'tl.fromTo("#sealtext",{{rotation:0,transformOrigin:"50% 50%"}},{{rotation:120,duration:{round(D[2] - 0.6, 2)},ease:"none"}},{round(s + 0.3, 2)});')
a(f'tl.fromTo("#card2",{{opacity:0,y:30}},{{opacity:1,y:0,duration:0.5,ease:"power3.out"}},{round(word_at(2, "Türk") - 0.1, 2)});')

# S3 no onion; hero pan: butter melts, peppers fall
s = S[3]
a(f'tl.fromTo("#onion3",{{y:40,opacity:0}},{{y:0,opacity:1,duration:0.4,ease:"power3.out"}},{round(s + 0.2, 2)});')
a(f'tl.fromTo("#x3a",{{scaleX:0}},{{scaleX:1,duration:0.2,ease:"power2.out"}},{round(word_at(3, "yok") - 0.05, 2)});')
a(f'tl.fromTo("#x3b",{{scaleX:0}},{{scaleX:1,duration:0.2,ease:"power2.out"}},{round(word_at(3, "yok") + 0.15, 2)});')
a(f'tl.to("#onion3",{{opacity:0.45,duration:0.4}},{round(word_at(3, "Sadece"), 2)});')
a(f'tl.fromTo("#arrow3",{{opacity:0,x:-30}},{{opacity:1,x:0,duration:0.35}},{round(word_at(3, "Sadece"), 2)});')
a(f'tl.fromTo("#pep3",{{opacity:0,y:-40,rotation:-15}},{{opacity:1,y:0,rotation:8,duration:0.5,ease:"back.out(2)"}},{round(word_at(3, "yeşil") - 0.1, 2)});')
a(f'tl.fromTo("#but3",{{opacity:0,y:-40}},{{opacity:1,y:0,duration:0.5,ease:"back.out(2)"}},{round(word_at(3, "bol") - 0.1, 2)});')
a('tl.set("#psauce",{scale:0,transformOrigin:"50% 50%"},0);')
a('tl.set("#pswirl",{opacity:0},0);')
a('tl.set("#pcubes",{opacity:0},0);')
a('tl.set("#pcheese",{opacity:0},0);')
a('tl.set(["#pyolk0","#pyolk1"],{opacity:0},0);')
a(f'tl.fromTo("#hero",{{y:120,opacity:0}},{{y:0,opacity:1,duration:0.6,ease:"power3.out"}},{s});')
a(f'tl.fromTo("#pbutter",{{scale:1,transformOrigin:"50% 50%"}},{{scale:3.9,opacity:0.75,duration:2.4,ease:"power1.out"}},{round(word_at(3, "bol"), 2)});')
for k in range(len(PEPPERS)):
    a(f'tl.fromTo("#ppep{k}",{{y:-260,opacity:0}},{{y:0,opacity:1,duration:0.5,ease:"bounce.out"}},{round(word_at(3, "yeşil") + k * 0.09, 2)});')
a(f'tl.to("#ppeps",{{x:8,duration:0.25,ease:"sine.inOut",yoyo:true,repeat:5}},{round(word_at(3, "kavrulur"), 2)});')

# S4 tomato: peel, cubes, mash; pan fills with sauce and swirls
s = S[4]
a(f'tl.fromTo("#tom4",{{scale:0.6,opacity:0}},{{scale:1,opacity:1,duration:0.4,ease:"back.out(2)"}},{round(s + 0.25, 2)});')
a(f'tl.fromTo("#peel4",{{scaleX:1,rotation:0}},{{scaleX:1.6,rotation:-40,x:80,y:-60,opacity:0,duration:0.8,ease:"power2.in"}},{round(word_at(4, "soyulur") - 0.2, 2)});')
a(f'tl.fromTo("#lab4a",{{opacity:0,y:16}},{{opacity:1,y:0,duration:0.3}},{round(word_at(4, "soyulur"), 2)});')
for k in range(12):
    a(f'tl.fromTo("#c4{k}",{{scale:0}},{{scale:1,duration:0.25,ease:"back.out(3)"}},{round(word_at(4, "küçük") + k * 0.04, 2)});')
a(f'tl.fromTo("#lab4b",{{opacity:0,y:16}},{{opacity:1,y:0,duration:0.3}},{round(word_at(4, "doğranır"), 2)});')
a(f'tl.fromTo("#pure4",{{scaleY:0}},{{scaleY:0.8,duration:0.9,ease:"power2.out"}},{round(word_at(4, "püre") - 0.2, 2)});')
a(f'tl.fromTo("#lab4c",{{opacity:0,y:16}},{{opacity:1,y:0,duration:0.3}},{round(word_at(4, "ezilir") - 0.1, 2)});')
a(f'tl.to("#psauce",{{scale:1,duration:1.2,ease:"power2.out"}},{round(word_at(4, "küçük"), 2)});')
a(f'tl.to("#pbutter",{{opacity:0,duration:0.6}},{round(word_at(4, "küçük") + 0.4, 2)});')
a(f'tl.to("#ppeps",{{opacity:0.75,duration:0.6}},{round(word_at(4, "küçük") + 0.4, 2)});')
a(f'tl.to("#pcubes",{{opacity:1,duration:0.3}},{round(word_at(4, "doğranır"), 2)});')
a(f'tl.to("#pcubes",{{opacity:0,duration:1.0}},{round(word_at(4, "püre"), 2)});')
a(f'tl.to("#pswirl",{{opacity:0.7,duration:0.3}},{round(word_at(4, "karıştırılarak"), 2)});')
a(f'tl.fromTo("#pswirl",{{rotation:0,transformOrigin:"50% 50%"}},{{rotation:540,duration:2.6,ease:"none"}},{round(word_at(4, "karıştırılarak"), 2)});')
a(f'tl.to("#pswirl",{{opacity:0,duration:0.4}},{round(word_at(4, "karıştırılarak") + 2.4, 2)});')

# S5 yolk only; pan receives two yolks, then they blend in
s = S[5]
a(f'tl.fromTo("#white5",{{opacity:0,scale:0.8}},{{opacity:1,scale:1,duration:0.35,ease:"back.out(2)"}},{round(s + 0.2, 2)});')
a(f'tl.fromTo("#y5a",{{opacity:0,x:-200}},{{opacity:1,x:-200,duration:0.3}},{round(s + 0.2, 2)});')
a(f'tl.to("#white5",{{x:-60,opacity:0.35,duration:0.5,ease:"power2.in"}},{round(word_at(5, "akı"), 2)});')
a(f'tl.fromTo("#xw5",{{opacity:0,scale:1.6}},{{opacity:1,scale:1,duration:0.25,ease:"power3.out"}},{round(word_at(5, "değil") - 0.1, 2)});')
a(f'tl.to("#y5a",{{x:0,duration:0.5,ease:"power2.out"}},{round(word_at(5, "yalnızca") - 0.1, 2)});')
a(f'tl.fromTo("#y5b",{{opacity:0,y:-120}},{{opacity:1,y:0,duration:0.45,ease:"bounce.out"}},{round(word_at(5, "sarısı") - 0.1, 2)});')
a(f'tl.fromTo("#ok5",{{opacity:0,y:20}},{{opacity:1,y:0,duration:0.3}},{round(word_at(5, "sarısı") + 0.1, 2)});')
a(f'tl.fromTo("#pyolk0",{{y:-220,opacity:0}},{{y:0,opacity:1,duration:0.5,ease:"bounce.out"}},{round(word_at(5, "sarısı") - 0.1, 2)});')
a(f'tl.fromTo("#pyolk1",{{y:-220,opacity:0}},{{y:0,opacity:1,duration:0.5,ease:"bounce.out"}},{round(word_at(5, "sarısı") + 0.1, 2)});')
a(f'tl.to(["#pyolk0","#pyolk1"],{{scale:2.4,opacity:0,transformOrigin:"50% 50%",duration:0.9,ease:"power1.in"}},{round(S[6] + 0.1, 2)});')
a(f'tl.to("#psauce",{{fill:"#e0601f",duration:0.9}},{round(S[6] + 0.1, 2)});')

# S6 kaşar: grater, shreds, cheese strands + sheen in the pan
s = S[6]
a(f'tl.fromTo("#grater",{{y:-40,opacity:0}},{{y:0,opacity:1,duration:0.4,ease:"power3.out"}},{round(s + 0.15, 2)});')
a(f'tl.to("#grater",{{x:14,duration:0.12,ease:"sine.inOut",yoyo:true,repeat:9}},{round(word_at(6, "kaşar") - 0.1, 2)});')
for k in range(22):
    a(f'tl.fromTo("#sh{k}",{{y:0,opacity:0}},{{y:{int(r(380, 470))},opacity:1,duration:0.9,ease:"power2.in"}},{round(word_at(6, "kaşar") + (k % 11) * 0.08, 2)});')
a(f'tl.to("#pcheese",{{opacity:1,duration:0.6}},{round(word_at(6, "eklenir"), 2)});')
for k in range(len(STRANDS)):
    a(f'tl.fromTo("#pstr{k}",{{scaleX:0.2,transformOrigin:"50% 50%"}},{{scaleX:1,duration:0.6,ease:"power2.out"}},{round(word_at(6, "eklenir") + k * 0.07, 2)});')
a(f'tl.fromTo("#psheen",{{opacity:0,x:-120}},{{opacity:0.35,x:160,duration:1.4,ease:"sine.inOut"}},{round(word_at(6, "ipek") - 0.1, 2)});')
a(f'tl.to("#pcheese",{{opacity:0.8,duration:1.0}},{round(word_at(6, "bağlanır"), 2)});')

# S7 outro: measures pop with the spoken words, bread dips into the pan
s = S[7]
a(f'tl.fromTo("#b7",{{x:-60,opacity:0}},{{x:0,opacity:1,duration:0.45,ease:"power3.out"}},{round(s + 0.05, 2)});')
for k in range(5):
    a(f'tl.fromTo("#m{k}",{{x:-60,opacity:0}},{{x:0,opacity:1,duration:0.35,ease:"power3.out"}},{round(s + 0.1 + k * 0.08, 2)});')
for k, w in ((1, "Tereyağı"), (2, "sarı"), (3, "kaşar")):
    a(f'tl.fromTo("#m{k}",{{scale:1}},{{scale:1.07,borderColor:"#f6c445",duration:0.2,ease:"power2.out",yoyo:true,repeat:1}},{round(word_at(7, w) - 0.05, 2)});')
a(f'tl.fromTo("#src7",{{opacity:0}},{{opacity:1,duration:0.5}},{round(s + 0.8, 2)});')
a(f'tl.fromTo("#bread",{{x:160,y:-40,rotation:20,opacity:0}},{{x:0,y:0,rotation:0,opacity:1,duration:0.6,ease:"power3.out"}},{round(word_at(7, "Ekmeğinizi") - 0.1, 2)});')
a(f'tl.to("#bread",{{rotation:-28,y:70,x:-60,duration:0.5,ease:"power2.in",yoyo:true,repeat:1}},{round(word_at(7, "hazırlayın") + 0.2, 2)});')
a(f'tl.fromTo("#afiyet",{{scale:0.7,opacity:0}},{{scale:1,opacity:1,duration:0.5,ease:"back.out(2)"}},{round(word_at(7, "Afiyet") - 0.05, 2)});')

for k, (t0, t1, _) in enumerate(captions):
    a(f'tl.fromTo("#cap{k}",{{opacity:0,y:14}},{{opacity:1,y:0,duration:0.14,ease:"power2.out"}},{t0});')
    a(f'tl.to("#cap{k}",{{opacity:0,duration:0.1}},{round(max(t0 + 0.2, t1 - 0.1), 2)});')
a(f'tl.to("#bgm",{{volume:0.3,duration:0.4,ease:"none"}},{round(LEAD + WORDS[-1][2] + 0.05, 2)});')
a(f'tl.to("#bgm",{{volume:0,duration:0.45,ease:"none"}},{round(TOTAL - 0.5, 2)});')
a('window.__timelines = window.__timelines || {};')
a('window.__timelines["main"] = tl;')
a('tl.seek(0);')

HTML = f'''<!doctype html>
<html lang="tr" data-resolution="portrait">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1920" />
<title>Çakallı menemeni — Tescilli dört kural</title>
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
