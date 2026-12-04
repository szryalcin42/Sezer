#!/usr/bin/env python3
"""Shorten the pauses in the ElevenLabs narration so the voice runs without gaps.

Every silence longer than KEEP (found with ffmpeg silencedetect, -40 dB, >= 0.2 s) is cut down to KEEP;
word timestamps are remapped through the same cuts.
Writes composition/assets/narration.mp3 and assets/audio/words.json ([word, start, end] in the new timeline).
"""
import json
import re
import subprocess
from pathlib import Path

P = Path(__file__).resolve().parent
RAW = P / "assets/audio/narration_raw.mp3"
KEEP = 0.28

log = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(RAW), "-af", "silencedetect=n=-40dB:d=0.2", "-f", "null", "-"],
                     capture_output=True, text=True).stderr
starts = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", log)]
ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", log)]
total = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(RAW)],
                             capture_output=True, text=True).stdout)
cuts = []  # (cut_from, cut_to) removed from the raw timeline
for s, e in zip(starts, ends):
    if s > total - 0.8:  # keep the tail of the last word ("at!") untouched
        continue
    if e >= total - 0.05:  # trailing silence: trim to KEEP
        cuts.append((s + KEEP, total)); continue
    if e - s > KEEP:
        mid_keep = KEEP / 2
        cuts.append((s + mid_keep, e - mid_keep))
keep, t = [], 0.0
for a, b in cuts:
    keep.append((t, a)); t = b
if t < total:
    keep.append((t, total))


def remap(x):
    removed = 0.0
    for a, b in cuts:
        if x >= b:
            removed += b - a
        elif x > a:
            removed += x - a
    return round(x - removed, 3)


parts = "".join(f"[0:a]atrim={a:.4f}:{b:.4f},asetpts=PTS-STARTPTS,afade=t=in:d=0.008,afade=t=out:st={b-a-0.008:.4f}:d=0.008[s{i}];"
                for i, (a, b) in enumerate(keep))
flt = parts + "".join(f"[s{i}]" for i in range(len(keep))) + f"concat=n={len(keep)}:v=0:a=1[out]"
out = P / "composition/assets/narration.mp3"
subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(RAW), "-filter_complex", flt, "-map", "[out]",
                "-c:a", "libmp3lame", "-b:a", "192k", str(out)], check=True)
words = json.loads((P / "assets/audio/words_raw.json").read_text())
new = [[w, remap(s), remap(e)] for w, s, e in words]
(P / "assets/audio/words.json").write_text(json.dumps(new, ensure_ascii=False))
print("cuts", len(cuts), "removed", round(sum(b - a for a, b in cuts), 2), "new last word end", new[-1][2])
