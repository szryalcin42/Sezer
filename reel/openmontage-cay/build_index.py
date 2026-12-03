#!/usr/bin/env python3
"""Generate composition/index.html — "Çay nasıl demlenir? — Bir çay yaprağının yolculuğu".

HyperFrames atelier composition, 1080x1920. Timing comes from checkpoint_script.json,
captions from the ElevenLabs word timestamps (assets/audio/sections.json).
Text stays inside the Reels safe band (y 288–1248, x 120–888).
"""
import json
import math
import random
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
COMP = HERE / "composition"
SEC = json.loads((HERE / "checkpoint_script.json").read_text())["artifacts"]["script"]["sections"]
WORDS = json.loads((HERE / "assets/audio/sections.json").read_text())
TOTAL = round(SEC[-1]["end_seconds"], 2)
S = [s["start_seconds"] for s in SEC]
D = [round(s["end_seconds"] - s["start_seconds"], 2) for s in SEC]
LEAD = 0.35
CX, CY = 540, 960
rng = random.Random(7)


def r(a, b):
    return round(rng.uniform(a, b), 1)


def mdur(p):
    return round(float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)],
                                      capture_output=True, text=True).stdout), 2)


# ------------------------------------------------------------------ captions (scenes 0-6)
CHUNKS = [
    [("Tavşan kanı çay nasıl demlenir?", 5), ("Sırrı, iki katlı çaydanlıkta.", 4)],
    [("Bir: Taze ve kireçsiz su.", 5), ("Alttaki çaydanlıkta kaynat.", 3)],
    [("İki: Kuru çayı üstteki demliğe koy.", 6), ("Buharla hafifçe ısınsın.", 3)],
    [("Üç: Kaynayan suyu demliğe dök", 5), ("ve ocağı kıs.", 3), ("Çay kaynamaz,", 2), ("alttaki buharla demlenir.", 3)],
    [("Dört: Sabır.", 2), ("Araştırmalara göre", 2), ("ideal demleme süresi", 3), ("on beş dakika.", 3)],
    [("Ve dikkat:", 2), ("Fazla bekleyen çayın rengi koyulaşır,", 5), ("parlaklığı düşer, tadı acılaşır.", 4), ("Otuz dakikayı geçirme.", 3, "skip")],
    [("Beş: Bardağa önce demi koy,", 5), ("üstünü sıcak suyla tamamla.", 4), ("Tavşan kanı rengini yakala.", 4)],
]
captions = []
for i, chunks in enumerate(CHUNKS):
    words = WORDS[i]["words"]
    assert sum(c[1] for c in chunks) == len(words), (i, len(words))
    base = S[i] + LEAD
    k, spans = 0, []
    for ch in chunks:
        text, n = ch[0], ch[1]
        spans.append((base + words[k][1], base + words[k + n - 1][2], None if len(ch) > 2 or i == 6 else text))
        k += n
    for j, (a, b, text) in enumerate(spans):
        end = spans[j + 1][0] if j + 1 < len(spans) else min(b + 0.5, S[i] + D[i] - 0.05)
        if text:
            captions.append((round(a, 2), round(end, 2), text))


def scene(i, inner):
    return (f'<section id="sc{i}" class="clip scene" data-start="{S[i]}" data-duration="{D[i]}" data-track-index="2">\n'
            f'{inner}\n</section>')


def head(i, badge, title_html, badge_cls=""):
    return (f'<div class="head"><div id="b{i}" class="badge {badge_cls}">{badge}</div>'
            f'<h2 id="t{i}" class="title">{title_html}</h2></div>')


LEAF_SVG = ('<svg viewBox="-60 -30 120 60" width="{w}" height="{h}"><path d="M-56,0 C-30,-30 30,-30 56,0 C30,30 -30,30 -56,0 Z" '
            'fill="{fill}"/><path d="M-50,0 L50,0" stroke="{vein}" stroke-width="3"/></svg>')

# ---- S0 hook: double-decker çaydanlık silhouette (decor in lower band) ----
CAYDANLIK = '''<svg class="caydanlik" viewBox="-300 -330 600 660" width="600" height="660">
  <defs><linearGradient id="st" x1="0" x2="1"><stop offset="0" stop-color="#7c8596"/><stop offset=".45" stop-color="#e5e9f0"/><stop offset=".6" stop-color="#ffffff"/><stop offset="1" stop-color="#6b7383"/></linearGradient></defs>
  <path d="M-110,-180 C-130,-120 -150,-60 -140,-20 L140,-20 C150,-60 130,-120 110,-180 Z" fill="url(#st)"/>
  <ellipse cx="0" cy="-185" rx="95" ry="18" fill="#c9ced8"/><circle cx="0" cy="-212" r="14" fill="#c9ced8"/>
  <path d="M-210,0 C-240,80 -250,180 -220,260 C-200,300 200,300 220,260 C250,180 240,80 210,0 Z" fill="url(#st)"/>
  <path d="M215,60 C290,40 300,0 280,-40" stroke="#aab1bf" stroke-width="22" fill="none" stroke-linecap="round"/>
  <path d="M-220,80 C-290,90 -300,150 -270,180" stroke="#aab1bf" stroke-width="18" fill="none" stroke-linecap="round"/>
</svg>'''
s0 = '''<div class="hook">
  <div id="h0a" class="hook-l1">Tavşan kanı</div>
  <div id="h0b" class="hook-l2">çay nasıl</div>
  <div id="h0c" class="hook-l3">demlenir?</div>
</div>''' + f'<div id="cay0" class="cay-wrap">{CAYDANLIK}</div>'

# ---- S1 water: lower kettle cross-section, boil bubbles, lime flakes ----
boil = "".join(f'<i id="bo{k}" class="boil" style="left:{r(330, 730)}px;top:{r(1350, 1520)}px;width:{(s := int(r(14, 34)))}px;height:{s}px"></i>' for k in range(18))
flakes = "".join(f'<i id="fk{k}" class="flake" style="left:{r(340, 720)}px;top:{r(1150, 1450)}px"></i>' for k in range(10))
s1 = head(1, "1 / 5", 'Taze, <em>kireçsiz</em> su') + f'''
<div class="pot"><div id="water1" class="water"></div></div>
<div class="layer">{flakes}{boil}</div>
<div id="nolime" class="label" style="left:130px;top:700px">kireç <b>yok</b> · taze su <b>var</b></div>
<div id="l1" class="label" style="left:130px;top:780px">alttaki çaydanlıkta <b>kaynat</b></div>'''

# ---- S2 dry leaves fall into the upper pot, steam wisps ----
leaves = "".join(
    f'<i id="lf{k}" class="mini" style="left:{r(400, 680)}px;top:{r(1240, 1330)}px;transform:rotate({int(r(0, 180))}deg)"></i>' for k in range(26))
steam = "".join(
    f'<svg id="sm{k}" class="steam" style="left:{250 + k * 140}px" viewBox="0 0 60 300" width="60" height="300">'
    f'<path d="M30,300 C0,250 60,200 30,150 C0,100 60,50 30,0" stroke="rgba(244,234,216,.45)" stroke-width="7" fill="none" stroke-linecap="round"/></svg>'
    for k in range(5))
s2 = head(2, "2 / 5", 'Kuru çayı <em>ısıt</em>') + f'''
<div class="demlik"></div>
<div class="layer">{steam}{leaves}</div>
<div id="l2" class="label" style="left:130px;top:700px">buhar = <b>hafif ısı</b>,<br>yapraklar uyanır</div>'''

# ---- S3 pour + flame down + colour spreads ----
s3 = head(3, "3 / 5", 'Dök, <em>ocağı kıs</em>') + '''
<div class="demlik big"><div id="tea3" class="tea"></div></div>
<div id="stream" class="stream"></div>
<div class="flames">''' + "".join(f'<i id="fl{k}" class="flame"></i>' for k in range(4)) + '''</div>
<div id="l3a" class="label" style="left:130px;top:690px">alev <b>büyük → küçük</b></div>
<div id="l3b" class="label" style="left:130px;top:760px">çay kaynamaz,<br><b>buharla demlenir</b></div>'''

# ---- S4 15 minutes dial (research beat) ----
ticks = "".join(
    f'<i id="tk{k}" class="tick" style="transform:rotate({k * 6}deg) translateY(-196px)"></i>' for k in range(60))
s4 = head(4, "4 / 5", 'Sabır: <em>15 dakika</em>') + f'''
<div class="dial"><div class="dial-face"></div>{ticks}<div id="hand" class="hand"></div><div class="dial-hub"></div>
  <div id="cnt" class="count"><span id="cntn">15</span><small>dakika</small></div></div>
<div id="src4" class="srcnote">Araştırma: Atatürk Çay ve Bahçe Kültürleri<br>Araştırma Enstitüsü (Polat ve ark.)</div>'''

# ---- S5 over-brewing: colour strip + indicators + 30-min limit ----
SW = ["#f0b04a", "#d9732c", "#b8341f", "#7a1f12", "#3a120a"]
swatches = "".join(f'<i id="sw{k}" class="sw" style="background:{c}"></i>' for k, c in enumerate(SW))
s5 = '<div id="dark5" class="darkwash"></div>' + head(5, "DİKKAT", 'Fazla <em>bekletme!</em>', "warn") + f'''
<div class="strip">{swatches}<div class="okline"><span>15 dk</span></div><div class="limit"><span>30 dk</span></div><div id="mark" class="mark"></div></div>
<div class="ind" style="top:800px"><span class="lab">renk</span><div class="bar"><i id="br0" class="fill up"></i></div><span class="arw">koyulaşır</span></div>
<div class="ind" style="top:880px"><span class="lab">parlaklık</span><div class="bar"><i id="br1" class="fill down"></i></div><span class="arw">düşer</span></div>
<div class="ind" style="top:960px"><span class="lab">acılık</span><div class="bar"><i id="br2" class="fill up red"></i></div><span class="arw">artar</span></div>
<div id="stamp5" class="stamp">30 DK SINIR</div>'''

# ---- S6 glass: dem first, then hot water -> tavşan kanı ----
GLASS = '''<svg class="glass" viewBox="-160 -260 320 520" width="320" height="520">
  <defs><clipPath id="gclip"><path d="M-110,-240 C-120,-120 -60,-40 -60,20 C-60,80 -120,140 -105,240 L105,240 C120,140 60,80 60,20 C60,-40 120,-120 110,-240 Z"/></clipPath></defs>
  <g clip-path="url(#gclip)">
    <rect id="demfill" x="-160" y="40" width="320" height="200" fill="#5a1309"/>
    <rect id="redfill" x="-160" y="-200" width="320" height="440" fill="#b5321c"/>
  </g>
  <path d="M-110,-240 C-120,-120 -60,-40 -60,20 C-60,80 -120,140 -105,240 L105,240 C120,140 60,80 60,20 C60,-40 120,-120 110,-240 Z" fill="none" stroke="rgba(255,255,255,.85)" stroke-width="6"/>
  <path d="M-80,-210 C-86,-140 -50,-80 -46,-30" stroke="rgba(255,255,255,.35)" stroke-width="8" fill="none" stroke-linecap="round"/>
  <ellipse cx="0" cy="250" rx="150" ry="20" fill="#d7dbe3"/>
</svg>'''
s6 = head(6, "5 / 5", 'Bardakta <em>tavşan kanı</em>') + f'''
<div id="glass6" class="glass-wrap">{GLASS}</div>
<div class="scale6"><div class="chip" style="background:#e9a54a;color:#2a1405">açık</div><div id="chipok" class="chip ok" style="background:#b5321c">tavşan kanı ✓</div><div class="chip" style="background:#4a140a">koyu</div></div>
<div id="l6a" class="label" style="left:130px;top:700px">1. önce <b>dem</b></div>
<div id="l6b" class="label" style="left:130px;top:770px">2. üstüne <b>sıcak su</b></div>'''

# ---- S7 outro ----
tips = [("1", "Taze su"), ("2", "Kısık ateş"), ("3", "15 dakika")]
s7 = '''<div class="head"><h2 id="t7" class="title big">Güzel çayın <em>sırrı</em></h2></div>
<div class="tips">''' + "".join(f'<div id="tip{k}" class="tip"><span class="num">{n}</span>{t}</div>' for k, (n, t) in enumerate(tips)) + '''</div>
<div id="afiyet" class="afiyet">Afiyet olsun!</div>''' + f'<div id="glass7" class="glass-wrap end">{GLASS.replace("gclip", "gclip7").replace("demfill", "demfill7").replace("redfill", "redfill7")}</div>'

# ---- S8 sources ----
SRC_LINES = [
    "Polat, Kalcıoğlu & Müezzinoğlu — Atatürk Çay ve Bahçe Kültürleri Araştırma Enstitüsü (World Tea News)",
    "Fernando & Soysa, Nutrition Journal, 2015 — siyah çayda demleme kinetiği",
    "Eur Food Res Technol, 1999 — demleme süresi ve fenolikler",
    "Ankara Üniv. Eczacılık Fak. Dergisi, 2023 — Türk usulü demleme",
    "Paşabahçe · Habertürk · Tasting Table · Yummy Istanbul",
]
s8 = '''<div class="head"><div id="b8" class="badge">ARAŞTIRMA</div><h2 id="t8" class="title">Kaynaklar</h2></div>
<ol class="srcs">''' + "".join(f'<li id="sr{k}">{t}</li>' for k, t in enumerate(SRC_LINES)) + '''</ol>
<div id="cta" class="cta">Kaydet · Paylaş · Demini tuttur</div>'''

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
:root{--ink:#0d1222;--ink2:#1b2136;--cream:#f4ead8;--amber:#f0b04a;--tea:#c23a22;--red:#e0442e;
  --serif:'Fraunces',Georgia,serif;--sans:'Inter',system-ui,sans-serif}
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1080px;height:1920px;overflow:hidden;background:var(--ink)}
#root{position:relative;width:1080px;height:1920px;overflow:hidden;font-family:var(--sans);color:var(--cream)}
.full{position:absolute;inset:0;width:1080px;height:1920px}
#bg .base{position:absolute;inset:0;background:radial-gradient(ellipse 900px 1150px at 50% 62%,#2a2234 0%,#161b2e 50%,#090c17 100%)}
#bg .glow{position:absolute;left:140px;top:760px;width:800px;height:800px;border-radius:50%;
  background:radial-gradient(circle,rgba(194,58,34,.26) 0%,rgba(194,58,34,0) 65%)}
.wisp{position:absolute;width:40px;height:160px;border-left:4px solid rgba(244,234,216,.10);border-radius:50%}
.scene{position:absolute;inset:0;width:1080px;height:1920px}
.layer{position:absolute;inset:0}
.head{position:absolute;left:130px;right:192px;top:300px}
.badge{display:inline-block;font:700 34px/1 var(--sans);letter-spacing:.12em;color:var(--ink);background:var(--amber);padding:14px 26px;border-radius:40px}
.badge.warn{background:var(--red);color:#fff}
.title{margin-top:28px;font:900 92px/1.02 var(--serif);letter-spacing:-.02em;color:var(--cream)}
.title em{font-style:italic;font-weight:600;color:var(--amber)}
.title.big{font-size:100px;text-align:center;margin-top:0}
.label{position:absolute;font:500 40px/1.3 var(--sans);color:rgba(244,234,216,.85)}
.label b{color:var(--amber);font-weight:700}
/* hook */
.hook{position:absolute;left:120px;right:192px;top:330px;text-align:center}
.hook-l1{font:600 italic 150px/1 var(--serif);color:#e2563b}
.hook-l2{font:700 104px/1.05 var(--serif);color:var(--cream);margin-top:14px}
.hook-l3{font:900 132px/1 var(--serif);color:var(--cream);margin-top:4px}
.cay-wrap{position:absolute;left:240px;top:1060px;width:600px;height:660px}
/* hero leaf */
#hero{position:absolute;left:480px;top:930px;width:120px;height:60px}
#hero .dry,#hero .wet{position:absolute;inset:0}
/* water pot */
.pot{position:absolute;left:290px;top:1080px;width:500px;height:520px;border-radius:60px 60px 140px 140px;border:10px solid #c9ced8;overflow:hidden;background:rgba(255,255,255,.03)}
.water{position:absolute;left:0;right:0;bottom:0;height:400px;background:linear-gradient(#5f86b7,#2f4f7a);opacity:.75;transform-origin:50% 100%}
.boil{position:absolute;border-radius:50%;border:3px solid rgba(235,245,255,.85);background:rgba(255,255,255,.08)}
.flake{position:absolute;width:16px;height:12px;background:#bfc3c8;border-radius:3px}
/* demlik */
.demlik{position:absolute;left:340px;top:1100px;width:400px;height:300px;border-radius:40px 40px 120px 120px;border:10px solid #c9ced8;overflow:hidden}
.demlik.big{left:290px;top:1050px;width:500px;height:400px}
.mini{position:absolute;width:30px;height:12px;border-radius:50%;background:#2d3a1c;border:2px solid #57663a}
.steam{position:absolute;top:1380px}
.tea{position:absolute;left:0;right:0;bottom:0;height:100%;background:linear-gradient(#d0452a,#7a1f12);transform-origin:50% 100%}
.stream{position:absolute;left:520px;top:700px;width:40px;height:420px;border-radius:20px;background:linear-gradient(rgba(170,200,240,.2),rgba(170,200,240,.85));transform-origin:50% 0}
.flames{position:absolute;left:330px;top:1500px;width:420px;display:flex;justify-content:space-between}
.flame{display:block;width:70px;height:90px;border-radius:50% 50% 50% 50%/60% 60% 40% 40%;background:linear-gradient(0deg,#bfe6ff 0%,#3f8cff 45%,rgba(40,90,255,.15) 100%);transform-origin:50% 100%}
/* dial */
.dial{position:absolute;left:310px;top:600px;width:440px;height:440px}
.dial-face{position:absolute;inset:0;border-radius:50%;border:8px solid rgba(244,234,216,.25);background:rgba(13,18,34,.6)}
.tick{position:absolute;left:216px;top:210px;width:8px;height:20px;border-radius:4px;background:rgba(244,234,216,.18)}
.tick.on{background:var(--amber)}
.hand{position:absolute;left:214px;top:28px;width:12px;height:84px;border-radius:6px;background:var(--amber);transform-origin:50% 192px}
.dial-hub{display:none}
.count{position:absolute;left:0;right:0;top:140px;text-align:center;font:900 120px/1 var(--serif);color:var(--cream)}
.count small{display:block;font:500 36px/1.2 var(--sans);color:rgba(244,234,216,.7)}
.srcnote{position:absolute;left:130px;right:192px;top:1060px;text-align:center;font:500 28px/1.35 var(--sans);color:rgba(244,234,216,.7)}
/* overbrew */
.darkwash{position:absolute;inset:0;background:radial-gradient(ellipse at 50% 70%,rgba(80,20,10,.55),rgba(30,8,4,.3) 60%,rgba(0,0,0,0) 100%)}
.strip{position:absolute;left:130px;top:580px;width:760px;height:110px;display:flex;border-radius:18px;overflow:visible}
.sw{display:block;flex:1;height:110px}
.sw:first-child{border-radius:18px 0 0 18px}.sw:last-child{border-radius:0 18px 18px 0}
.mark{position:absolute;left:0;top:-20px;width:8px;height:150px;background:#fff;border-radius:4px}
.mark span,.limit span{position:absolute;top:156px;left:-40px;width:90px;text-align:center;font:700 30px/1 var(--sans);color:#fff}
.okline{position:absolute;left:300px;top:-20px;width:8px;height:150px;background:var(--amber);border-radius:4px}
.okline span{position:absolute;top:156px;left:-40px;width:90px;text-align:center;font:700 30px/1 var(--sans);color:var(--amber)}
.limit{position:absolute;left:608px;top:-20px;width:8px;height:150px;background:var(--red);border-radius:4px}
.limit span{color:var(--red)}
.ind{position:absolute;left:130px;width:760px;height:60px;display:flex;align-items:center;gap:20px}
.ind .lab{width:190px;font:700 34px/1 var(--sans)}
.ind .bar{position:relative;width:300px;height:22px;border-radius:11px;background:rgba(244,234,216,.15);overflow:hidden}
.ind .fill{position:absolute;left:0;top:0;width:100%;height:100%;background:var(--amber);transform-origin:0 50%;display:block}
.ind .fill.red{background:var(--red)}
.ind .arw{font:500 32px/1 var(--sans);color:rgba(244,234,216,.8)}
.stamp{position:absolute;left:290px;top:1080px;padding:18px 34px;font:900 64px/1 var(--serif);color:#fff;border:8px solid var(--red);border-radius:20px;background:rgba(120,20,10,.6);transform:rotate(-6deg)}
/* glass */
.glass-wrap{position:absolute;left:380px;top:860px;width:320px;height:520px}
.glass-wrap.end{left:380px;top:1270px}
.scale6{position:absolute;left:130px;right:192px;top:1150px;display:flex;gap:14px}
.chip{flex:1;height:70px;border-radius:14px;display:flex;align-items:center;justify-content:center;font:700 28px/1 var(--sans);color:#fff;opacity:.85}
.chip.ok{outline:5px solid #fff;opacity:1}
/* outro */
.tips{position:absolute;left:150px;right:220px;top:600px;display:flex;flex-direction:column;gap:22px}
.tip{display:flex;align-items:center;gap:26px;font:700 52px/1 var(--sans);color:var(--cream);background:rgba(244,234,216,.08);border:2px solid rgba(240,176,74,.5);border-radius:22px;padding:22px 30px}
.tip .num{width:66px;height:66px;border-radius:50%;background:var(--amber);color:var(--ink);display:flex;align-items:center;justify-content:center;font:900 40px/1 var(--serif)}
.afiyet{position:absolute;left:120px;right:192px;top:1030px;text-align:center;font:600 italic 96px/1 var(--serif);color:#e2563b}
/* sources */
.srcs{position:absolute;left:130px;right:192px;top:540px;list-style:none;display:flex;flex-direction:column;gap:22px;counter-reset:s}
.srcs li{counter-increment:s;position:relative;padding-left:58px;font:500 31px/1.3 var(--sans);color:rgba(244,234,216,.9)}
.srcs li::before{content:counter(s);position:absolute;left:0;top:0;width:42px;height:42px;border-radius:50%;background:var(--amber);color:var(--ink);font:900 26px/42px var(--serif);text-align:center}
.cta{position:absolute;left:120px;right:192px;top:1180px;text-align:center;font:500 36px/1 var(--sans);color:rgba(244,234,216,.7);letter-spacing:.04em}
/* captions */
#caps{position:absolute;left:0;top:0;width:1080px;height:1920px}
.cap{position:absolute;left:130px;right:200px;bottom:690px;text-align:center;opacity:0}
.cap span{display:inline-block;font:700 46px/1.25 var(--sans);color:#fff;background:rgba(8,10,20,.74);padding:12px 26px;border-radius:18px}
'''

# ------------------------------------------------------------------ ambient steam wisps
amb, amb_js = [], []
for k in range(10):
    x, y0, dur_ = r(40, 1040), r(1500, 2000), r(8, 14)
    amb.append(f'<i id="amb{k}" class="wisp" style="left:{x}px;top:{y0}px"></i>')
    amb_js.append((k, dur_, round(-(y0 + 200), 1), round(r(0, 6), 1), round(r(-60, 60), 1)))

audio = [f'<audio id="vo{i}" src="assets/vo{i}.mp3" data-start="{round(S[i] + LEAD, 2)}" data-duration="{mdur(COMP / f"assets/vo{i}.mp3")}" data-track-index="10" data-volume="1"></audio>'
         for i in range(8)]
audio.append(f'<audio id="bgm" src="assets/music.mp3" data-start="0" data-duration="{TOTAL}" data-track-index="11" data-volume="0.2"></audio>')
caps_html = "".join(f'<div id="cap{k}" class="cap"><span>{t}</span></div>' for k, (_, _, t) in enumerate(captions))
HERO = ('<div id="hero" class="clip" data-start="0" data-duration="{}" data-track-index="3">'
        '<div id="leafdry" class="dry">{}</div><div id="leafwet" class="wet">{}</div></div>').format(
    round(S[4], 2), LEAF_SVG.format(w=120, h=60, fill="#2f3b1e", vein="#6f7f4a"), LEAF_SVG.format(w=120, h=60, fill="#9a3a1c", vein="#f0b04a"))

BODY = f'''<div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="1080" data-height="1920" data-fps="30">
<div id="bg" class="clip full" data-start="0" data-duration="{TOTAL}" data-track-index="0"><div class="base"></div><div id="glow" class="glow"></div>{"".join(amb)}</div>
{scene(0, s0)}
{scene(1, s1)}
{scene(2, s2)}
{scene(3, s3)}
{scene(4, s4)}
{scene(5, s5)}
{scene(6, s6)}
{scene(7, s7)}
{scene(8, s8)}
{HERO}
<div id="caps" class="clip" data-start="0" data-duration="{TOTAL}" data-track-index="4">{caps_html}</div>
{chr(10).join(audio)}
</div>'''

# ------------------------------------------------------------------ timeline
J = []
a = J.append
a('const tl = gsap.timeline({ paused: true });')
for k, dur_, dy, delay, dx in amb_js:
    rep = max(0, math.floor((TOTAL - delay) / dur_) - 1)
    a(f'tl.fromTo("#amb{k}",{{y:0,x:0,opacity:0.9}},{{y:{dy},x:{dx},opacity:0.3,duration:{dur_},ease:"none",repeat:{rep}}},{delay});')
a(f'tl.fromTo("#glow",{{scale:0.9,opacity:0.7}},{{scale:1.12,opacity:1,duration:{round(TOTAL / 2, 2)},ease:"sine.inOut",yoyo:true,repeat:1}},0);')
for i in range(9):
    if i:
        a(f'tl.fromTo("#sc{i}",{{opacity:0}},{{opacity:1,duration:0.35,ease:"power2.out"}},{S[i]});')
    if i < 8:
        a(f'tl.to("#sc{i}",{{opacity:0,duration:0.3,ease:"power2.in"}},{round(S[i] + D[i] - 0.3, 2)});')
for i in range(1, 7):
    a(f'tl.fromTo("#b{i}",{{x:-60,opacity:0}},{{x:0,opacity:1,duration:0.5,ease:"power3.out"}},{round(S[i] + 0.15, 2)});')
    a(f'tl.fromTo("#t{i}",{{y:60,opacity:0}},{{y:0,opacity:1,duration:0.7,ease:"expo.out"}},{round(S[i] + 0.3, 2)});')

# S0 hook (visible at frame 0)
a('tl.fromTo("#h0a",{scale:0.94},{scale:1.05,duration:0.5,ease:"back.out(2.4)"},0.2);')
a('tl.to("#h0a",{scale:1,duration:0.4,ease:"power2.out"},0.7);')
a('tl.fromTo("#h0c",{y:20},{y:0,duration:0.6,ease:"expo.out"},0.9);')
a('tl.fromTo("#cay0",{y:120,opacity:0.2},{y:0,opacity:1,duration:1.2,ease:"power3.out"},0.3);')
a(f'tl.to("#cay0",{{y:-20,duration:{round(D[0] - 1.6, 2)},ease:"sine.inOut"}},1.5);')

# hero leaf journey
a('tl.fromTo("#hero",{x:-260,y:-60,rotation:-30,scale:0.9,opacity:0},{opacity:1,duration:0.4},1.6);')
a('tl.to("#hero",{x:0,y:200,rotation:25,duration:2.6,ease:"sine.inOut"},1.6);')
a('tl.fromTo("#leafwet",{opacity:0},{opacity:0,duration:0.01},0);')
a(f'tl.to("#hero",{{opacity:0,duration:0.3}},{round(S[1] - 0.3, 2)});')
s = S[2]
a(f'tl.set("#hero",{{x:0,y:-360,rotation:-20,scale:1.4}},{s});')
a(f'tl.to("#hero",{{opacity:1,duration:0.4}},{round(s + 0.6, 2)});')
a(f'tl.to("#hero",{{y:330,rotation:40,duration:2.2,ease:"power2.in"}},{round(s + 0.6, 2)});')
a(f'tl.to("#hero",{{y:300,rotation:10,scale:1.6,duration:1.2,ease:"sine.inOut",yoyo:true,repeat:1}},{round(s + 2.9, 2)});')
s = S[3]
a(f'tl.set("#hero",{{x:0,y:220,rotation:10,scale:1.6}},{s});')
a(f'tl.to("#hero",{{scale:2.6,rotation:-8,y:260,duration:2.5,ease:"power2.out"}},{round(s + 2.4, 2)});')
a(f'tl.to("#leafwet",{{opacity:1,duration:2.0}},{round(s + 2.4, 2)});')
a(f'tl.to("#hero",{{opacity:0,duration:0.3}},{round(S[4] - 0.3, 2)});')

# S1 water
s = S[1]
a(f'tl.fromTo("#water1",{{scaleY:0}},{{scaleY:1,duration:1.4,ease:"power2.out"}},{round(s + 0.5, 2)});')
for k in range(10):
    a(f'tl.fromTo("#fk{k}",{{opacity:0.9,y:0}},{{opacity:0,y:-80,duration:0.8,ease:"power1.in"}},{round(s + 1.0 + k * 0.08, 2)});')
for k in range(18):
    t0 = round(s + 2.0 + (k % 9) * 0.22, 2)
    rep = max(0, int((S[2] - t0 - 0.3) / 1.1) - 1)
    a(f'tl.fromTo("#bo{k}",{{y:0,opacity:0}},{{y:-{int(r(160, 300))},opacity:1,duration:1.1,ease:"power1.in",repeat:{rep}}},{t0});')
a(f'tl.fromTo("#nolime",{{opacity:0,x:30}},{{opacity:1,x:0,duration:0.5}},{round(s + 1.0, 2)});')
a(f'tl.fromTo("#l1",{{opacity:0,x:30}},{{opacity:1,x:0,duration:0.5}},{round(s + 2.6, 2)});')

# S2 dry leaves + steam
s = S[2]
for k in range(26):
    a(f'tl.fromTo("#lf{k}",{{y:-{int(r(500, 700))},opacity:0}},{{y:0,opacity:1,duration:0.9,ease:"bounce.out"}},{round(s + 0.6 + (k % 13) * 0.07, 2)});')
for k in range(5):
    a(f'tl.fromTo("#sm{k}",{{y:80,opacity:0,scaleY:0.6}},{{y:-120,opacity:1,scaleY:1,duration:2.2,ease:"sine.out",yoyo:true,repeat:1}},{round(s + 1.4 + k * 0.15, 2)});')
a(f'tl.fromTo("#l2",{{opacity:0,y:20}},{{opacity:1,y:0,duration:0.5}},{round(s + 2.2, 2)});')

# S3 pour + flame down
s = S[3]
a(f'tl.fromTo("#stream",{{scaleY:0,opacity:1}},{{scaleY:1,duration:0.6,ease:"power2.in"}},{round(s + 0.8, 2)});')
a(f'tl.to("#stream",{{opacity:0,duration:0.4}},{round(s + 2.4, 2)});')
a(f'tl.fromTo("#tea3",{{scaleY:0,opacity:0.35}},{{scaleY:0.85,opacity:0.35,duration:1.6,ease:"power1.out"}},{round(s + 1.0, 2)});')
a(f'tl.to("#tea3",{{opacity:1,duration:3.2,ease:"sine.inOut"}},{round(s + 2.6, 2)});')
for k in range(4):
    a(f'tl.fromTo("#fl{k}",{{scale:1.5}},{{scale:0.55,duration:0.9,ease:"power2.inOut"}},{round(s + 1.6 + k * 0.05, 2)});')
    a(f'tl.to("#fl{k}",{{scaleY:0.7,duration:0.45,ease:"sine.inOut",yoyo:true,repeat:{int((D[3] - 3) / 0.45) - 1}}},{round(s + 2.6 + k * 0.1, 2)});')
a(f'tl.fromTo("#l3a",{{opacity:0,x:30}},{{opacity:1,x:0,duration:0.5}},{round(s + 1.6, 2)});')
a(f'tl.fromTo("#l3b",{{opacity:0,x:30}},{{opacity:1,x:0,duration:0.5}},{round(s + 2.9, 2)});')

# S4 dial: hand sweeps 0 -> 90deg (15 of 60 min), ticks light up
s = S[4]
sweep_t0, sweep_d = round(s + 1.0, 2), 4.2
a(f'tl.fromTo("#hand",{{rotation:0}},{{rotation:90,duration:{sweep_d},ease:"power1.inOut"}},{sweep_t0});')
for k in range(16):
    a(f'tl.set("#tk{k}",{{backgroundColor:"#f0b04a"}},{round(sweep_t0 + sweep_d * k / 15, 2)});')
a(f'tl.fromTo("#cnt",{{scale:0.6,opacity:0}},{{scale:1,opacity:1,duration:0.6,ease:"back.out(2)"}},{round(s + 0.9, 2)});')
a(f'tl.to("#cnt",{{scale:1.15,duration:0.3,ease:"power2.out",yoyo:true,repeat:1}},{round(s + LEAD + [w for w in WORDS[4]['words'] if w[0] == 'on'][0][1], 2)});')
a(f'tl.fromTo("#src4",{{opacity:0,y:20}},{{opacity:1,y:0,duration:0.6}},{round(s + 1.8, 2)});')

# S5 overbrew
s = S[5]
a(f'tl.fromTo("#dark5",{{opacity:0}},{{opacity:1,duration:3,ease:"sine.inOut"}},{round(s + 1.4, 2)});')
for k in range(5):
    a(f'tl.fromTo("#sw{k}",{{scaleY:0}},{{scaleY:1,duration:0.4,ease:"back.out(2)"}},{round(s + 0.6 + k * 0.08, 2)});')
a(f'tl.fromTo("#mark",{{x:0}},{{x:300,duration:0.8,ease:"power2.out"}},{round(s + 1.4, 2)});')
a(f'tl.to("#mark",{{x:740,duration:3.4,ease:"power1.inOut"}},{round(s + 2.6, 2)});')
a(f'tl.fromTo("#br0",{{scaleX:0.3}},{{scaleX:1,duration:1.4,ease:"power2.out"}},{round(s + 2.6, 2)});')
a(f'tl.fromTo("#br1",{{scaleX:1}},{{scaleX:0.2,duration:1.4,ease:"power2.out"}},{round(s + 3.6, 2)});')
a(f'tl.fromTo("#br2",{{scaleX:0.15}},{{scaleX:0.95,duration:1.4,ease:"power2.out"}},{round(s + 4.3, 2)});')
a(f'tl.fromTo("#stamp5",{{scale:2.2,opacity:0,rotation:-14}},{{scale:1,opacity:1,rotation:-6,duration:0.35,ease:"power4.in"}},{round(s + LEAD + [w for w in WORDS[5]['words'] if w[0] == 'Otuz'][0][1], 2)});')

# S6 glass
s = S[6]
a(f'tl.fromTo("#glass6",{{y:60,opacity:0}},{{y:0,opacity:1,duration:0.7,ease:"power3.out"}},{round(s + 0.3, 2)});')
a(f'tl.fromTo("#demfill",{{scaleY:0,transformOrigin:"50% 100%"}},{{scaleY:1,duration:1.4,ease:"power2.out"}},{round(s + 1.0, 2)});')
a(f'tl.fromTo("#redfill",{{opacity:0,scaleY:0.45,transformOrigin:"50% 100%"}},{{opacity:1,scaleY:1,duration:1.8,ease:"power2.inOut"}},{round(s + 2.8, 2)});')
a(f'tl.fromTo("#l6a",{{opacity:0,x:30}},{{opacity:1,x:0,duration:0.5}},{round(s + 1.0, 2)});')
a(f'tl.fromTo("#l6b",{{opacity:0,x:30}},{{opacity:1,x:0,duration:0.5}},{round(s + 2.8, 2)});')
a(f'tl.fromTo("#chipok",{{scale:1}},{{scale:1.12,duration:0.3,ease:"power2.out",yoyo:true,repeat:1}},{round(s + 4.6, 2)});')

# S7 outro
s = S[7]
a(f'tl.fromTo("#t7",{{y:-40,opacity:0}},{{y:0,opacity:1,duration:0.8,ease:"expo.out"}},{round(s + 0.2, 2)});')
w7 = WORDS[7]["words"]
for k, wi in enumerate([0, 2, 4]):
    a(f'tl.fromTo("#tip{k}",{{x:-80,opacity:0}},{{x:0,opacity:1,duration:0.5,ease:"back.out(1.6)"}},{round(s + LEAD + w7[wi][1], 2)});')
a(f'tl.fromTo("#afiyet",{{scale:0.7,opacity:0}},{{scale:1,opacity:1,duration:0.6,ease:"back.out(2)"}},{round(s + LEAD + w7[7][1], 2)});')
a(f'tl.fromTo("#glass7",{{y:80,opacity:0}},{{y:0,opacity:1,duration:0.9,ease:"power3.out"}},{round(s + 0.4, 2)});')

# S8 sources
s = S[8]
a(f'tl.fromTo("#b8",{{x:-60,opacity:0}},{{x:0,opacity:1,duration:0.5,ease:"power3.out"}},{round(s + 0.1, 2)});')
a(f'tl.fromTo("#t8",{{y:40,opacity:0}},{{y:0,opacity:1,duration:0.6,ease:"expo.out"}},{round(s + 0.2, 2)});')
for k in range(len(SRC_LINES)):
    a(f'tl.fromTo("#sr{k}",{{x:40,opacity:0}},{{x:0,opacity:1,duration:0.45,ease:"power2.out"}},{round(s + 0.5 + k * 0.25, 2)});')
a(f'tl.fromTo("#cta",{{opacity:0}},{{opacity:1,duration:0.5}},{round(s + 1.9, 2)});')

for k, (t0, t1, _) in enumerate(captions):
    a(f'tl.fromTo("#cap{k}",{{opacity:0,y:14}},{{opacity:1,y:0,duration:0.14,ease:"power2.out"}},{t0});')
    a(f'tl.to("#cap{k}",{{opacity:0,duration:0.1}},{round(max(t0 + 0.2, t1 - 0.1), 2)});')
a(f'tl.fromTo("#bgm",{{volume:0.2}},{{volume:0.32,duration:1.0,ease:"none"}},{round(S[8], 2)});')
a(f'tl.to("#bgm",{{volume:0,duration:2.0,ease:"none"}},{round(TOTAL - 2.1, 2)});')
a('window.__timelines = window.__timelines || {};')
a('window.__timelines["main"] = tl;')
a('tl.seek(0);')

HTML = f'''<!doctype html>
<html lang="tr" data-resolution="portrait">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1920" />
<title>Çay nasıl demlenir? — Bir çay yaprağının yolculuğu</title>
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
