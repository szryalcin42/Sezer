#!/usr/bin/env python3
"""'Ya Öyle Olsaydı?' — Bölüm 1 test sahnesi (Fatih Sultan Mehmet).

1) ses/*.mp3 dosyalarından ağız hareketi zarflarını çıkarır -> timeline.js
2) Dış ses + basit müzik/efektleri karıştırır -> build/ses.wav
3) render.js ile sahne.html'i kare kare çeker -> build/goruntu.mp4
4) Görüntü + sesi birleştirir -> fatih_test_sahnesi.mp4

Kullanım:  python3 build.py            (tam video)
           python3 build.py --sadece-zaman   (sadece timeline.js)
"""
import json
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SES = HERE / "ses"
BUILD = HERE / "build"
FPS = 30
SR = 44100
TOTAL = 45.0

# (dosya, başlangıç sn, konuşan, altyazı)
CLIPS = [
    ("0_anlatici.mp3", 3.0, "anlatici", "İstanbul, 1453. Yirmi bir yaşında bir sultan… imkânsız bir karar vermek üzere."),
    ("1_deniz.mp3", 10.9, "deniz", "Sultanım! Durun! Gemileri karadan yürütmek… bu çılgınlık!"),
    ("2_fatih.mp3", 15.8, "fatih", "Sen de kimsin? Elindeki o parlayan taş da ne?"),
    ("3_deniz.mp3", 19.6, "deniz", "Ben… gelecekten geliyorum. Bakın, burada yazıyor! Haliç'teki zinciri bekleyin, açılacak!"),
    ("4_fatih.mp3", 27.2, "fatih", "Bekleyen kaybeder, genç adam. Madem öyle… Divan karar versin."),
    ("5_anlatici.mp3", 35.9, "anlatici", "Divan oyladı. Karar değişmedi. Tarih… şimdilik aynı kaldı."),
]


def decode(path):
    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", str(path), "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"],
        capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0


def envelope(x):
    hop = SR // FPS
    n = -(-len(x) // hop)
    rms = np.array([np.sqrt(np.mean(x[i * hop:(i + 1) * hop] ** 2) + 1e-12) for i in range(n)])
    rms = rms / max(1e-6, np.percentile(rms, 95))
    rms = np.clip((rms - 0.12) / 0.88, 0, 1)
    # hafif yumuşatma, ama ağız kapanışları kaybolmasın
    sm = np.convolve(rms, [0.25, 0.5, 0.25], mode="same")
    return [round(float(v), 3) for v in sm]


def make_timeline(audio):
    clips = []
    for (fn, start, who, text), x in zip(CLIPS, audio):
        clips.append({"id": fn, "start": start, "dur": round(len(x) / SR, 3),
                      "who": who, "text": text, "env": envelope(x)})
    js = "window.TL = " + json.dumps({"fps": FPS, "total": TOTAL, "clips": clips}, ensure_ascii=False) + ";\n"
    (HERE / "timeline.js").write_text(js, encoding="utf-8")


def music_and_mix(audio):
    n = int(TOTAL * SR)
    t = np.arange(n) / SR
    rng = np.random.default_rng(7)

    # Dış ses izi
    voice = np.zeros(n, dtype=np.float32)
    for (fn, start, *_), x in zip(CLIPS, audio):
        i0 = int(start * SR)
        voice[i0:i0 + len(x)] += x[: n - i0]

    # Drone: Re (D2) + La, yavaş titreşim — tarihi/gerilimli bir zemin
    def tone(f, amp):
        return amp * (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * 2 * f * t) + 0.12 * np.sin(2 * np.pi * 3 * f * t))
    drone = tone(73.42, 0.5) + tone(110.0, 0.3) + tone(146.83, 0.12)
    drone *= 0.75 + 0.25 * np.sin(2 * np.pi * 0.13 * t)

    # Ney benzeri ince melodi (hicaz havası): D Eb F# G A
    notes = [(3.2, 293.66, 1.6), (5.0, 311.13, 0.9), (6.0, 369.99, 1.2), (7.4, 392.0, 0.8), (8.3, 440.0, 2.0),
             (42.0, 440.0, 0.9), (43.0, 392.0, 0.6), (43.6, 293.66, 1.4)]
    ney = np.zeros(n, dtype=np.float32)
    for st, f, d in notes:
        i0, i1 = int(st * SR), min(n, int((st + d) * SR))
        tt = np.arange(i1 - i0) / SR
        env = np.minimum(1, tt / 0.15) * np.minimum(1, (d - tt) / 0.3)
        vib = np.sin(2 * np.pi * f * tt + 0.004 * f * np.sin(2 * np.pi * 5.2 * tt))
        breath = rng.normal(0, 0.15, len(tt))
        ney[i0:i1] += (0.22 * env * (vib + 0.2 * np.sin(2 * np.pi * 2 * f * tt)) + 0.03 * env * breath)

    # Def/bendir vuruşları (sahne boyunca, oylamada hızlanır)
    drum = np.zeros(n, dtype=np.float32)
    beats = list(np.arange(10.4, 32.4, 1.4)) + list(np.arange(32.8, 35.8, 0.35))
    for b in beats:
        i0 = int(b * SR)
        L = int(0.35 * SR)
        tt = np.arange(L) / SR
        hit = np.sin(2 * np.pi * (70 + 40 * np.exp(-tt * 30)) * tt) * np.exp(-tt * 12)
        drum[i0:i0 + L] += 0.5 * hit[: max(0, min(L, n - i0))]

    # Geçiş "vuuş"ları + damga darbesi
    fx = np.zeros(n, dtype=np.float32)
    for w in [0.2, 2.6, 10.2, 32.5, 41.7]:
        i0 = int(w * SR)
        L = int(0.9 * SR)
        tt = np.arange(L) / SR
        noise = rng.normal(0, 1, L)
        k = np.ones(40) / 40
        noise = np.convolve(noise, k, mode="same")
        envw = np.sin(np.pi * tt / 0.9) ** 2
        fx[i0:i0 + L] += 0.9 * (noise * envw)[: max(0, min(L, n - i0))]
    for s in [37.4]:  # KARAR DEĞİŞMEDİ damgası
        i0 = int(s * SR)
        L = int(0.5 * SR)
        tt = np.arange(L) / SR
        fx[i0:i0 + L] += 0.9 * np.sin(2 * np.pi * 55 * tt) * np.exp(-tt * 9)
    # Zaman yolculuğu: yükselen sinüs
    i0, L = int(0.3 * SR), int(2.4 * SR)
    tt = np.arange(L) / SR
    fx[i0:i0 + L] += 0.18 * np.sin(2 * np.pi * (200 * tt + 260 * tt ** 2)) * np.sin(np.pi * tt / 2.4)

    music = 0.16 * drone + ney + 0.35 * drum
    # Konuşma varken müziği kıs
    env = np.convolve(np.abs(voice), np.ones(int(0.25 * SR)) / int(0.25 * SR), mode="same")
    duck = 1 - 0.6 * np.clip(env / (env.max() + 1e-6) * 4, 0, 1)
    fade = np.minimum(1, t / 0.5) * np.minimum(1, (TOTAL - t) / 1.5)
    out = (music * duck * 0.55 + 0.25 * fx + voice * 1.0) * fade
    out /= max(1e-6, np.abs(out).max()) / 0.92

    BUILD.mkdir(exist_ok=True)
    with wave.open(str(BUILD / "ses.wav"), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((out * 32767).astype(np.int16).tobytes())


def main():
    audio = [decode(SES / c[0]) for c in CLIPS]
    make_timeline(audio)
    if "--sadece-zaman" in sys.argv:
        return
    music_and_mix(audio)
    subprocess.run(["node", str(HERE / "render.js")], check=True)
    out = HERE / "fatih_test_sahnesi.mp4"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(BUILD / "goruntu.mp4"), "-i", str(BUILD / "ses.wav"),
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", str(out)], check=True)
    print("Hazır:", out)


if __name__ == "__main__":
    main()
