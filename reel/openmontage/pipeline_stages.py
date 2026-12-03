#!/usr/bin/env python3
"""Write script/scene_plan/assets/edit checkpoints, then render through video_compose.

Run from the OpenMontage root:  .venv/bin/python projects/turk-kahvesi-kopuk-v2/pipeline_stages.py [render]
The user approved the proposal, then the script, and pre-authorized all remaining
gates ("kalan onayları atla") — recorded as an approval_policy decision.
"""
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, ".")
from lib.checkpoint import write_checkpoint  # noqa: E402

PID = "turk-kahvesi-kopuk-v2"
ROOT = Path("projects")
P = ROOT / PID
COMP = P / "composition"
TODAY = "2026-12-03"

script = json.loads((P / "checkpoint_script.json").read_text())["artifacts"]["script"]
proposal = json.loads((P / "checkpoint_proposal.json").read_text())["artifacts"]
decisions = proposal["decision_log"]
SEC = script["sections"]


def dur(p):
    return round(float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)],
                                      capture_output=True, text=True).stdout), 2)


def opt(i, label, reason, rej=None, score=1.0):
    o = {"option_id": i, "label": label, "score": score, "reason": reason}
    if rej:
        o["rejected_because"] = rej
    return o


def wc(stage, status, artifacts, **kw):
    p = write_checkpoint(ROOT, PID, stage, status, artifacts, pipeline_type="animation", **kw)
    print("OK", stage, status, p)


# --- decision log additions ------------------------------------------------
have = {d["decision_id"] for d in decisions["decisions"]}
new = [
    {"decision_id": "d6", "stage": "script", "category": "approval_policy", "subject": "Remaining gates",
     "selected": "pre_authorized", "reason": "Kullanıcı: 'Onay , 1 kalan onayları atla' — metin onaylandı, kalan kapılar önceden yetkilendirildi",
     "options_considered": [opt("pre_authorized", "Kalan onayları atla", "kullanıcı isteği"),
                            opt("per_gate", "Her kapıda onay", "varsayılan", "kullanıcı atlamayı seçti", 0.2)],
     "user_visible": True, "user_approved": True},
    {"decision_id": "d7", "stage": "script", "category": "music_source", "subject": "Background music",
     "selected": "elevenlabs_music_v2_5", "reason": "Pixabay otomatik istekleri 403 ile reddediyor (bot koruması); kullanıcı seçenek 1'i onayladı",
     "options_considered": [opt("elevenlabs_music_v2_5", "ElevenLabs Music v2.5 (≈$0.16)", "en iyi sonuç"),
                            opt("pixabay_music", "Pixabay", "telifsiz", "pixabay.com otomatik istekleri 403 ile reddediyor", 0.0),
                            opt("byo", "Kullanıcı parçası", "ücretsiz", "kullanıcı 1'i seçti", 0.5),
                            opt("none", "Müziksiz", "sade", "kullanıcı 1'i seçti", 0.3)],
     "user_visible": True, "user_approved": True},
]
decisions["decisions"] += [d for d in new if d["decision_id"] not in have]

# --- script (approved) -------------------------------------------------------
wc("script", "completed", {"script": script}, human_approval_required=True, human_approved=True)

# --- scene plan ---------------------------------------------------------------
ROLES = ["establish_context", "introduce_subject", "evidence", "build_tension", "evidence", "deliver_payload",
         "emotional_beat", "call_to_action"]
SUBJECT = ["Kinetik başlık + doğan kabarcık", "Tanecik bulutu → kalkan halkası", "CO₂ molekül diyagramı + tomurcuklanan kabarcıklar",
           "Termometre + kısık mavi alev + istiflenen kabarcıklar", "Dev zar kesiti: yağ damlaları ve protein zinciri",
           "Bakır cezve profili, dar boğazda yükselen köpük kubbesi", "Kırmızı uyarı: patlayan kabarcıklar + DİKKAT damgası",
           "Üstten fincan + üç sır kartı + Afiyet olsun"]
scenes = []
for i, s in enumerate(SEC):
    scenes.append({"id": f"sc{i}", "type": "animation", "script_section_id": s["id"],
                   "description": SUBJECT[i], "start_seconds": s["start_seconds"], "end_seconds": s["end_seconds"],
                   "narrative_role": ROLES[i], "hero_moment": i == 6,
                   "transition_in": "fade 0.35s", "transition_out": "fade 0.3s"})
scene_plan = {"version": "1.0", "style_playbook": "custom (atelier)", "scenes": scenes,
              "metadata": {"scene_distinctness": "Her sahnenin ana görsel öznesi farklı (bkz. description); "
                           "kahraman kabarcık süreklilik öğesi, imza an sahne 7 (patlama)."}}
wc("scene_plan", "completed", {"scene_plan": scene_plan}, human_approval_required=True, human_approved=True)

# --- assets -------------------------------------------------------------------
assets = []
for i, s in enumerate(SEC):
    assets.append({"id": f"vo{i}", "type": "narration", "path": str(COMP / f"assets/vo{i}.mp3"), "source_tool": "reused",
                   "scene_id": f"sc{i}", "provider": "elevenlabs", "cost_usd": 0.0,
                   "duration_seconds": dur(COMP / f"assets/vo{i}.mp3"),
                   "generation_summary": "Sezer/reel/voice altından yeniden kullanıldı"})
assets.append({"id": "music", "type": "music", "path": str(COMP / "assets/music.mp3"), "source_tool": "elevenlabs_mcp",
               "scene_id": "all", "provider": "elevenlabs", "model": "eleven_music_v2_5", "cost_usd": 0.16,
               "duration_seconds": dur(COMP / "assets/music.mp3"),
               "prompt": "Warm, cozy acoustic café instrumental … oud, nylon guitar, brushed darbuka, upright bass, ~90 BPM",
               "generation_summary": "1 deneme, 1055 kredi; Whisper ile sözsüz olduğu doğrulandı"})
assets.append({"id": "composition", "type": "animation", "path": str(COMP / "index.html"), "source_tool": "hand_authored",
               "scene_id": "all", "provider": "hyperframes", "cost_usd": 0.0,
               "generation_summary": "build_index.py ile üretilen atelier HTML/GSAP kompozisyonu"})
for f in ["fraunces", "inter"]:
    assets.append({"id": f"font_{f}", "type": "font", "path": str(COMP / "fonts"), "source_tool": "npm:@fontsource",
                   "scene_id": "all", "license": "SIL OFL 1.1", "cost_usd": 0.0})
manifest = {"version": "1.0", "assets": assets, "total_cost_usd": 0.16}
wc("assets", "completed", {"asset_manifest": manifest}, human_approval_required=True, human_approved=True)

# --- edit decisions -------------------------------------------------------------
TOTAL = SEC[-1]["end_seconds"]
edit = {
    "version": "1.0", "render_runtime": "hyperframes", "composition_mode": "atelier", "renderer_family": "animation-first",
    "cuts": [{"id": f"cut{i}", "source": f"composition#sc{i}", "in_seconds": s["start_seconds"], "out_seconds": s["end_seconds"],
              "layer": "primary", "transition_in": "fade", "transition_duration": 0.35} for i, s in enumerate(SEC)],
    "audio": {"narration": {"segments": [{"asset_id": f"vo{i}", "start_seconds": round(s["start_seconds"] + 0.35, 2)} for i, s in enumerate(SEC)]},
              "music": {"asset_id": "music", "volume": 0.2, "fade_out_seconds": 1.8}},
    "subtitles": {"enabled": True, "style": "burned pill", "source": "whisper word timestamps", "font": "Inter",
                  "font_size": 46, "position": "center"},
    "bespoke": {"entry": str(COMP / "index.html"), "composition_id": "main",
                "art_direction": "Koyu espresso derinliği, bakır/altın vurgu, krem köpük; Fraunces serif başlıklar + Inter; "
                                 "tek kahraman kabarcık sürekliliği, her sahnede farklı ana özne; imza an: kaynama patlaması."},
    "metadata": {"total_seconds": TOTAL, "safe_zone": "reels"},
}
wc("edit", "completed", {"edit_decisions": edit})

# write the decision log alongside (proposal checkpoint keeps the original)
(P / "artifacts").mkdir(exist_ok=True)
(P / "artifacts" / "decision_log.json").write_text(json.dumps(decisions, ensure_ascii=False, indent=1))

if len(sys.argv) > 1 and sys.argv[1] == "render":
    from tools.tool_registry import registry
    registry.discover()
    vc = registry._tools["video_compose"]
    out = P / "renders" / "final.mp4"
    res = vc.execute({"operation": "render", "edit_decisions": edit, "asset_manifest": manifest,
                      "workspace_path": str(COMP.resolve()), "output_path": str(out.resolve()), "quality": "high", "fps": 30})
    print("RENDER success:", res.success)
    print(json.dumps(res.data, ensure_ascii=False, indent=1, default=str)[:4000] if res.data else res.error)
    (P / "artifacts" / "render_result.json").write_text(json.dumps({"success": res.success, "data": res.data, "error": res.error},
                                                                   ensure_ascii=False, indent=1, default=str))
