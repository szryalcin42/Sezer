#!/usr/bin/env python3
"""Write scene_plan/assets/edit checkpoints, then render through video_compose.

Run from the OpenMontage root:  .venv/bin/python projects/cay-nasil-demlenir/pipeline_stages.py [render]
Gates were pre-authorized by the user ("aynı şekilde yap") — see decision d1 (approval_policy).
"""
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, ".")
from lib.checkpoint import write_checkpoint  # noqa: E402

PID = "cay-nasil-demlenir"
ROOT = Path("projects")
P = ROOT / PID
COMP = P / "composition"

script = json.loads((P / "checkpoint_script.json").read_text())["artifacts"]["script"]
proposal = json.loads((P / "checkpoint_proposal.json").read_text())["artifacts"]
decisions = proposal["decision_log"]
SEC = script["sections"]
LEAD = 0.35


def dur(p):
    return round(float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)],
                                      capture_output=True, text=True).stdout), 2)


def wc(stage, status, artifacts, **kw):
    p = write_checkpoint(ROOT, PID, stage, status, artifacts, pipeline_type="animation", **kw)
    print("OK", stage, status, p)


# --- scene plan ---------------------------------------------------------------
ROLES = ["establish_context", "introduce_subject", "evidence", "evidence", "deliver_payload", "build_tension",
         "emotional_beat", "call_to_action", "call_to_action"]
SUBJECT = ["Kinetik başlık + iki katlı çaydanlık", "Su kabı, kaynama kabarcıkları, kireç taneleri",
           "Buharda ısınan kuru yapraklar (kahraman yaprak)", "Dökülen su akışı, küçülen alev, dolan dem rengi",
           "15 dakikalık kadran + araştırma notu", "DİKKAT: renk şeridi, 3 gösterge çubuğu, 30 DK SINIR damgası",
           "İnce belli bardak: önce dem, sonra su; renk çipleri", "Üç sır kartı + Afiyet olsun",
           "Kaynaklar kartı + CTA"]
scenes = []
for i, s in enumerate(SEC):
    scenes.append({"id": f"sc{i}", "type": "animation", "script_section_id": s["id"],
                   "description": SUBJECT[i], "start_seconds": s["start_seconds"], "end_seconds": s["end_seconds"],
                   "narrative_role": ROLES[i], "hero_moment": i == 6,
                   "transition_in": "fade 0.35s", "transition_out": "fade 0.3s"})
scene_plan = {"version": "1.0", "style_playbook": "custom (atelier)", "scenes": scenes,
              "metadata": {"scene_distinctness": "Her sahnenin ana görsel öznesi farklı; kahraman yaprak sahne 0-3 sürekliliği, "
                           "imza an sahne 6 (bardakta tavşan kanı)."}}
wc("scene_plan", "completed", {"scene_plan": scene_plan}, human_approval_required=True, human_approved=True)

# --- assets -------------------------------------------------------------------
assets = []
for i in range(8):
    f = COMP / f"assets/vo{i}.mp3"
    assets.append({"id": f"vo{i}", "type": "narration", "path": str(f), "source_tool": "elevenlabs_mcp",
                   "scene_id": f"sc{i}", "provider": "elevenlabs", "cost_usd": 0.0125,
                   "duration_seconds": dur(f),
                   "generation_summary": "Tek TTS çağrısı (673 kredi, ses jXQQtt6VqErg2FxVySNR) kelime zamanlarıyla bölündü"})
assets.append({"id": "music", "type": "music", "path": str(COMP / "assets/music.mp3"), "source_tool": "elevenlabs_mcp",
               "scene_id": "all", "provider": "elevenlabs", "model": "eleven_music_v2_5", "cost_usd": 0.16,
               "duration_seconds": dur(COMP / "assets/music.mp3"),
               "generation_summary": "1 deneme, 1055 kredi; Whisper ile sözsüz olduğu doğrulandı"})
assets.append({"id": "composition", "type": "animation", "path": str(COMP / "index.html"), "source_tool": "hand_authored",
               "scene_id": "all", "provider": "hyperframes", "cost_usd": 0.0,
               "generation_summary": "build_index.py ile üretilen atelier HTML/GSAP kompozisyonu"})
for f in ["fraunces", "inter"]:
    assets.append({"id": f"font_{f}", "type": "font", "path": str(COMP / "fonts"), "source_tool": "npm:@fontsource",
                   "scene_id": "all", "license": "SIL OFL 1.1", "cost_usd": 0.0})
manifest = {"version": "1.0", "assets": assets, "total_cost_usd": 0.26}
wc("assets", "completed", {"asset_manifest": manifest}, human_approval_required=True, human_approved=True)

# --- edit decisions -------------------------------------------------------------
TOTAL = SEC[-1]["end_seconds"]
edit = {
    "version": "1.0", "render_runtime": "hyperframes", "composition_mode": "atelier", "renderer_family": "animation-first",
    "cuts": [{"id": f"cut{i}", "source": f"composition#sc{i}", "in_seconds": s["start_seconds"], "out_seconds": s["end_seconds"],
              "layer": "primary", "transition_in": "fade", "transition_duration": 0.35} for i, s in enumerate(SEC)],
    "audio": {"narration": {"segments": [{"asset_id": f"vo{i}", "start_seconds": round(s["start_seconds"] + LEAD, 2)} for i, s in enumerate(SEC[:8])]},
              "music": {"asset_id": "music", "volume": 0.2, "fade_out_seconds": 1.5}},
    "subtitles": {"enabled": True, "style": "burned pill", "source": "ElevenLabs word timestamps", "font": "Inter",
                  "font_size": 40, "position": "bottom-center"},
    "bespoke": {"entry": str(COMP / "index.html"), "composition_id": "main",
                "art_direction": "Gece mavisi zemin, kehribar vurgu, tavşan kanı kırmızısı; Fraunces serif başlıklar + Inter; "
                                 "kahraman çay yaprağı sürekliliği, her sahnede farklı ana özne; imza an: bardakta tavşan kanı."},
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
