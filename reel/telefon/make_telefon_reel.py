#!/usr/bin/env python3
"""'2026'da dünyada en çok satan telefon' — @herkesintercihi dikey reels (1080x1920).

Akış: voice/*.mp3 + voice/words.json  ->  zaman çizelgesi  ->  reel.html kare kare
(Playwright, render_frames.js)  ->  müzik + 'pop' efektleri + dış ses  ->  ffmpeg MP4.

Kullanım:  python3 make_telefon_reel.py [--preview]
"""
import json
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
VOICE = HERE / "voice"
BUILD = HERE / "build"
OUT = HERE / "en_cok_satan_telefon_2026_reel.mp4"
FPS, SR = 30, 44100
TEMPO = 1.10          # dış ses hızlandırma
LEAD, TAIL, END_TAIL = 0.30, 0.45, 1.6

# Altyazıda okunuşla yazılan sayıları rakama çevir (ilk kelimenin başı, son kelimenin sonu)
CAP_MERGE = [
    (["iPhone", "on", "yedi!"], "iPhone 17!"), (["iPhone", "on", "yedi"], "iPhone 17"),
    (["yüz", "yirmi", "hertz"], "120 Hz"), (["iki", "yüz", "elli", "altı", "gigabayttan"], "256 GB'tan"),
    (["kırk", "sekiz", "megapiksel"], "48 MP"), (["A", "on", "dokuz"], "A19"),
    (["doksan", "dokuz", "bin", "dokuz", "yüz", "doksan", "dokuz", "lira."], "99.999 TL."),
    (["seksen", "dört", "bin", "liraya"], "84 bin liraya"), (["yedi", "bin", "liraya"], "7.000 TL'ye"),
    (["yedi", "bin", "lira."], "7.000 TL."), (["on", "altı", "buçuk", "milyon"], "16,6 milyon"),
    (["yüz"], "100"), (["altısı"], "6'sı"), (["sekiz", "kat"], "8 kat"), (["Üç..."], "3..."),
    (["iki..."], "2..."), (["bir..."], "1..."),
]


def merge_caps(words):
    out, i = [], 0
    while i < len(words):
        for pat, rep in CAP_MERGE:
            seg = [w["text"] for w in words[i:i + len(pat)]]
            if seg == pat:
                out.append({"text": rep, "start": words[i]["start"], "end": words[i + len(pat) - 1]["end"]})
                i += len(pat)
                break
        else:
            out.append(words[i])
            i += 1
    return out


def dur(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)],
                       capture_output=True, text=True, check=True)
    return float(r.stdout)


def timeline():
    words = json.loads((VOICE / "words.json").read_text())
    scenes, t = [], 0.0
    n = len(words)
    for i in range(n):
        d = LEAD + dur(VOICE / f"{i}.mp3") / TEMPO + (END_TAIL if i == n - 1 else TAIL)
        scenes.append({"start": round(t, 3), "dur": round(d, 3), "lead": LEAD, "words": merge_caps(words[str(i)])})
        t += d
    return {"tempo": TEMPO, "scenes": scenes, "total": round(t, 3)}


def voice_track(tl, n):
    v = np.zeros(n)
    for i, s in enumerate(tl["scenes"]):
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(VOICE / f"{i}.mp3"), "-af", f"atempo={TEMPO}",
                              "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
        a = np.frombuffer(raw, dtype=np.float32).astype(np.float64)
        i0 = int((s["start"] + s["lead"]) * SR)
        a = a[: max(0, n - i0)]
        v[i0:i0 + len(a)] += a
    return v / max(1e-6, np.abs(v).max())


def music(total, n):
    """112 BPM, hafif ve neşeli: kick + hi-hat + pluck akorlar (Am-F-C-G)."""
    t = np.arange(n) / SR
    out = np.zeros(n)
    beat = 60 / 112
    rng = np.random.default_rng(3)
    chords = [[220.0, 261.6, 329.6], [174.6, 220.0, 261.6], [261.6, 329.6, 392.0], [196.0, 246.9, 293.7]]
    k = 0
    while k * beat < total:
        i0 = int(k * beat * SR)
        # kick her vuruşta
        L = int(0.25 * SR)
        lt = np.arange(min(L, n - i0)) / SR
        out[i0:i0 + len(lt)] += 0.55 * np.exp(-lt * 18) * np.sin(2 * np.pi * (50 + 90 * np.exp(-lt * 30)) * lt)
        # hi-hat ara vuruşlarda
        h0 = int((k + 0.5) * beat * SR)
        if h0 < n:
            Lh = min(int(0.05 * SR), n - h0)
            out[h0:h0 + Lh] += 0.08 * rng.standard_normal(Lh) * np.exp(-np.arange(Lh) / SR * 80)
        # pluck akor her vuruşta, 2 ölçüde bir akor değişir
        ch = chords[(k // 8) % 4]
        Lp = min(int(0.4 * SR), n - i0)
        lp = np.arange(Lp) / SR
        f = ch[k % 3] * (2 if k % 2 else 1)
        out[i0:i0 + Lp] += 0.12 * np.exp(-lp * 9) * (np.sin(2 * np.pi * f * lp) + 0.4 * np.sin(4 * np.pi * f * lp))
        k += 1
    # yumuşak pad
    for j in range(int(total / (8 * beat)) + 1):
        a, b = int(j * 8 * beat * SR), min(n, int((j + 1) * 8 * beat * SR))
        if a >= n:
            break
        loc = t[a:b] - j * 8 * beat
        env = np.minimum(1, loc / 0.6) * np.minimum(1, (8 * beat - loc) / 0.6)
        for f in chords[j % 4]:
            out[a:b] += 0.03 * env * np.sin(2 * np.pi * f / 2 * loc)
    fade = np.minimum(1, t / 0.4) * np.minimum(1, (total - t) / 1.5)
    return out * fade / max(1e-6, np.abs(out).max())


def sfx(events, n):
    out = np.zeros(n)
    for e in events:
        i0 = int(e["t"] * SR)
        if i0 >= n:
            continue
        L = min(int(0.12 * SR), n - i0)
        lt = np.arange(L) / SR
        if e["kind"] == "stamp":      # tok vuruş
            s = np.exp(-lt * 35) * np.sin(2 * np.pi * (180 - 400 * lt) * lt) * 0.9
        else:                          # 'pop' baloncuk
            f0 = {"pop": 700, "left": 520, "right": 620, "drop": 440}.get(e["kind"], 600)
            s = np.exp(-lt * 45) * np.sin(2 * np.pi * np.cumsum(f0 * (1 + 2.5 * lt / 0.12)) / SR) * 0.55
        out[i0:i0 + L] += s
    return out


def main():
    BUILD.mkdir(exist_ok=True)
    tl = timeline()
    (BUILD / "timeline.json").write_text(json.dumps(tl, ensure_ascii=False))
    print(f"toplam süre: {tl['total']:.1f} sn, {len(tl['scenes'])} sahne")
    preview = "--preview" in sys.argv
    subprocess.run(["node", str(HERE / "render_frames.js"), str(HERE / "reel.html"), str(BUILD),
                    "preview" if preview else "all", str(FPS)], check=True)
    if preview:
        return
    events = json.loads((BUILD / "events.json").read_text())
    total = tl["total"]
    n = int(total * SR)
    v = voice_track(tl, n)
    env = np.convolve(np.abs(v), np.ones(int(0.3 * SR)) / int(0.3 * SR), mode="same")
    duck = 1 - 0.6 * np.clip(env * 10, 0, 1)
    mix = music(total, n) * 0.30 * duck + sfx(events, n) * 0.25 + v * 0.95
    mix = np.clip(mix / max(1.0, np.abs(mix).max()), -1, 1)
    pcm = (mix * 32767).astype(np.int16)
    wav = BUILD / "audio.wav"
    with wave.open(str(wav), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(np.stack([pcm, pcm], axis=1).tobytes())
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", str(BUILD / "f%05d.jpg"),
                    "-i", str(wav), "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(OUT)], check=True)
    print("hazır:", OUT)


if __name__ == "__main__":
    main()
