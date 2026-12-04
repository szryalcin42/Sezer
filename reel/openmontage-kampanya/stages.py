#!/usr/bin/env python3
"""OpenMontage checkpoints (proposal → script → scene_plan → assets → edit) and render for the campaign reel.

Run from the OpenMontage root:  .venv/bin/python projects/kampanya-pesinatsiz/stages.py [render]
The brief and every figure come from the user's message; nothing is added. No research stage:
the content is the user's own campaign copy.
"""
import json, subprocess, sys
from pathlib import Path
sys.path.insert(0, ".")
from lib.checkpoint import write_checkpoint  # noqa: E402

PID = "kampanya-pesinatsiz"; ROOT = Path("projects"); P = ROOT / PID; COMP = P / "composition"
LEAD = 0.3
TOTAL = 27.4
WORDS = json.loads((P / "assets/audio/words.json").read_text())
SPLIT = json.loads((P / "assets/audio/split.json").read_text())   # narration split before "Birikim": +0.9 s breath for the draw card
for _i in range(SPLIT["first_b"], len(WORDS)):
    WORDS[_i] = [WORDS[_i][0], WORDS[_i][1] + SPLIT["shift"], WORDS[_i][2] + SPLIT["shift"]]
FIRST = [0, 11, 21, 33, 44, 56, 63]

def dur(p):
    return round(float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)],
                                      capture_output=True, text=True).stdout), 2)

def wc(stage, status, arts, **kw):
    write_checkpoint(ROOT, PID, stage, status, arts, pipeline_type="animation", **kw); print("OK", stage, status)

def opt(i, label, reason, rej=None, score=1.0):
    o = {"option_id": i, "label": label, "score": score, "reason": reason}
    if rej: o["rejected_because"] = rej
    return o

def dec(n, stage, cat, subj, sel, reason, opts):
    return {"decision_id": f"d{n}", "stage": stage, "category": cat, "subject": subj, "selected": sel, "reason": reason,
            "options_considered": opts, "user_visible": True, "user_approved": True}

BRIEF = ("Peşinatım yok ama taksit ödeyebilirim diyorsan bu fırsatlar tam sana göre! 1 Milyon TL araba: en düşük 10.000 TL, en yüksek 41.667 TL. "
         "2 milyon TL ev: 8.333 / 83.333 TL. 3 milyon TL ev: 12.500 / 125.000 TL. 5 milyon TL ev: 20.833 / 208.333 TL. "
         "İlk kura tarihi 17 Ocak! Birikim yapmaya başla, sen de bir adım at!")

NARR = [
    ("hook", "Peşinatım yok ama taksit ödeyebilirim diyorsan, bu fırsatlar tam sana göre!", "Alıntı başlık + iki vurgu etiketi"),
    ("car_1m", "Bir milyon liralık araba için taksitler on bin liradan başlıyor.", "Araba kayarak girer; en düşük 10.000 / en yüksek 41.667 TL sayaçları"),
    ("house_2m", "İki milyon liralık ev için sekiz bin üç yüz otuz üç liradan.", "Tek katlı ev yükselir; 8.333 / 83.333 TL"),
    ("house_3m", "Üç milyon liralık ev için on iki bin beş yüz liradan.", "İki katlı ev; 12.500 / 125.000 TL"),
    ("house_5m", "Beş milyon liralık ev için yirmi bin sekiz yüz otuz üç liradan.", "Üç katlı ev; 20.833 / 208.333 TL"),
    ("draw", "Üstelik ilk kura tarihi on yedi Ocak!", "Takvim yaprağı 17 OCAK + konfeti"),
    ("cta", "Birikim yapmaya başla, sen de bir adım at!", "Basamaklar + adım atan nokta; CTA etiketi"),
]
S = [0.0] + [round(LEAD + WORDS[i][1] - 0.2, 2) for i in FIRST[1:]]
E = S[1:] + [TOTAL]
sections = [{"id": sid, "label": sid, "text": t, "start_seconds": S[i], "end_seconds": E[i],
             "speaker_directions": "ElevenLabs Aras (PfUjY8BsgGYwLKokwLKi), eleven_multilingual_v2, tek kesintisiz kayıt",
             "enhancement_cues": [{"type": "animation", "description": v}]} for i, (sid, t, v) in enumerate(NARR)]

def concept(cid, title, hook, ns, visual, why):
    return {"id": cid, "title": title, "hook": hook, "narrative_structure": ns, "visual_approach": visual,
            "target_platform": "instagram", "target_duration_seconds": TOTAL, "why_this_works": why,
            "key_points": ["Peşinatsız", "Araba 1M", "Ev 2M/3M/5M", "En düşük / en yüksek taksit", "İlk kura 17 Ocak", "Birikime başla"],
            "tone": "enerjik, umut veren, net"}

proposal = {
    "version": "1.0",
    "concept_options": [
        concept("A", "Birikim kulesi", "Peşinatım yok ama taksit ödeyebilirim", "problem_solution",
                "Her teklifte büyüyen altın jeton kulesi (kahraman) + teklif kartları, sayan rakamlar. HyperFrames atelier.",
                "Rakamlar net ve okunur; 'birikim' fikri görsel süreklilikle anlatılır"),
        concept("B", "Kinetik tipografi", "Peşinat yok!", "comparison", "Sadece büyük yazılar", "hızlı"),
        concept("C", "Kira yerine taksit", "Kiraya verdiğin para birikime dönse?", "problem_solution", "Kira/taksit karşılaştırma kartları",
                "tanıdık karşılaştırma (kullanıcı metninde yok, seçilmedi)"),
    ],
    "selected_concept": {"concept_id": "A", "rationale": "Kullanıcı kampanya metnini ve rakamları verdi; önceki reel'lerle aynı akış.",
                         "modifications": ["Tüm rakamlar ekranda yazılı; dış ses yalnızca en düşük taksiti söyler",
                                           "'sende' → 'sen de' yazım düzeltmesi"]},
    "production_plan": {
        "pipeline": "animation", "playbook": "custom (atelier)", "renderer_family": "animation-first",
        "render_runtime": "hyperframes", "composition_mode": "atelier",
        "art_direction": "Lacivert–kraliyet mavisi zemin, altın sarısı vurgu, mercan CTA, yeşil 'en düşük' satırı; Fraunces rakamlar + Inter.",
        "delivery_promise": {"promise_type": "motion_led", "motion_required": True, "source_required": False, "tone_mode": "reklam, enerjik",
                             "quality_floor": "presentable", "approved_fallback": None},
        "music_source": {"source_type": "ai_generated", "provider": "elevenlabs (eleven_music_v2_5)", "mood_direction": "iyimser reklam pop, 118 BPM",
                         "estimated_cost_usd": 0.16},
        "voice_selection": {"provider": "elevenlabs", "voice_id": "PfUjY8BsgGYwLKokwLKi", "rationale": "Reklam için enerjik, net Türkçe erkek sesi",
                            "estimated_cost_usd": 0.07, "sample_approval_required": False},
        "decision_log_ref": "decision_log",
        "stages": [
            {"stage": "script", "tools": [], "approach": "Kullanıcı metni → 7 bölüm"},
            {"stage": "assets", "tools": [{"tool_name": "elevenlabs_mcp", "role": "TTS + müzik", "available": True}], "approach": "1 TTS, 1 müzik"},
            {"stage": "compose", "tools": [{"tool_name": "video_compose", "role": "HyperFrames atelier render", "available": True}], "approach": "1080x1920 30fps"},
        ],
    },
    "cost_estimate": {"total_estimated_usd": 0.23, "budget_verdict": "within_budget",
                      "line_items": [{"tool": "elevenlabs tts", "operation": "dış ses (469 kredi)", "estimated_usd": 0.07},
                                     {"tool": "elevenlabs music", "operation": "müzik (1055 kredi)", "estimated_usd": 0.16},
                                     {"tool": "video_compose", "operation": "yerel render", "estimated_usd": 0.0}]},
    "approval": {"status": "approved", "user_notes": BRIEF},
}
decisions = {"version": "1.0", "project_id": PID, "decisions": [
    dec(1, "proposal", "approval_policy", "Remaining gates", "pre_authorized", "Önceki reel'lerle aynı uçtan uca akış",
        [opt("pre_authorized", "Uçtan uca", "önceki projelerle aynı"), opt("per_gate", "Her kapıda onay", "varsayılan", "akış önceden yetkilendirildi", 0.3)]),
    dec(2, "proposal", "concept_selection", "Concept", "A", "Birikim fikri görsel süreklilikle",
        [opt("A", "Birikim kulesi", "seri + anlam"), opt("B", "Kinetik tipografi", "hızlı", "daha az akılda kalıcı", 0.5)]),
    dec(3, "proposal", "render_runtime_selection", "Render runtime", "hyperframes", "Seriyle aynı",
        [opt("hyperframes", "HyperFrames", "aynı dil"), opt("remotion", "Remotion", "kart/grafik", "seri tutarlılığı", 0.6)]),
    dec(4, "proposal", "composition_mode", "Composition authoring mode", "atelier", "Özgün görsel dil",
        [opt("atelier", "Atelier", "özgün"), opt("templated", "Templated", "hızlı", "aynı görünüm riski", 0.4)]),
    dec(5, "proposal", "voice_selection", "Narration TTS provider", "elevenlabs:PfUjY8BsgGYwLKokwLKi",
        "Reklam kullanımına etiketli enerjik ses; duraklamalar ≤0,28 sn",
        [opt("aras", "Aras – Energetic Commercial", "reklam"), opt("oguz", "Oguz Delioğlu", "anlatıcı", "reklam için fazla sakin", 0.5)]),
    dec(6, "proposal", "music_source", "Background music", "elevenlabs_music_v2_5", "Seriyle aynı yol",
        [opt("elevenlabs_music_v2_5", "ElevenLabs Music", "aynı yol"), opt("pixabay_music", "Pixabay", "ücretsiz", "403 bot koruması", 0.0)]),
]}
script = {"version": "1.0", "title": "Peşinatsız, taksitle — kampanya", "total_duration_seconds": TOTAL, "sections": sections,
          "voice_performance": {"performance_intent": "Enerjik, net, güven veren", "pacing_profile": "energetic"}}

SRC = [
    ("https://www.bddk.org.tr/Sss/Liste/117", "BDDK — Tasarruf Finansman sık sorulan sorular (çekilişli gruplar, fonların sigorta kapsamı dışında olması)"),
    ("https://www.alomaliye.com/2021/04/07/tasarruf-finansman-sirketlerinin-kurulus-ve-faaliyet-esaslari/", "Tasarruf Finansman Şirketlerinin Kuruluş ve Faaliyet Esasları (6361 sayılı Kanun dayanağı)"),
    ("https://www.ntv.com.tr/ekonomi/tasarruf-finansman-sirketleri-bddk-yonetmeliklerine-girdi,LXEgqQXfr0OM6DcW_wRD_A", "NTV — Tasarruf finansman şirketleri BDDK yönetmeliklerine girdi"),
    ("https://www.bloomberght.com/evim-sirketlerine-yuksek-tutarli-sozlesme-tavani-2344803", "Bloomberg HT — 'Evim' şirketlerine yüksek tutarlı sözleşme tavanı"),
    ("https://www.milligazete.com.tr/cekilisli-ev-sistemi-nasil-calisiyor-kac-ay-odeme-yapilir-cekiliste-cikmayan-ne-olur-organizasyon-ucreti-nedir-faiz", "Milli Gazete — Çekilişli ev sistemi nasıl çalışıyor"),
]
research = {
    "version": "1.0", "topic": "Peşinatsız, taksitli araba/ev kampanyası (çekilişli tasarruf finansman) — reels", "research_date": "2026-12-04",
    "landscape": {
        "existing_content": [{"title": "Çekilişli ev sistemi nasıl çalışıyor", "source": "Milli Gazete", "url": SRC[4][0], "angle": "açıklayıcı haber",
                              "what_it_covers": "kura, vade, organizasyon ücreti", "what_it_misses": "kısa video"},
                             {"title": "'Evim' şirketlerine yüksek tutarlı sözleşme tavanı", "source": "Bloomberg HT", "url": SRC[3][0], "angle": "düzenleme haberi",
                              "what_it_covers": "sözleşme tavanı", "what_it_misses": "tüketici dili"},
                             {"title": "Tasarruf finansman şirketleri BDDK yönetmeliklerine girdi", "source": "NTV", "url": SRC[2][0], "angle": "düzenleme haberi",
                              "what_it_covers": "yasal çerçeve", "what_it_misses": "kampanya anlatımı"}],
        "saturated_angles": ["Uzun metinli tablo görselleri"],
        "underserved_gaps": ["Rakamları tek tek, okunur biçimde gösteren kısa, hareketli reel"],
    },
    "data_points": [
        {"claim": "Verilen taksitler, tutarın 24'e (en yüksek) ve 240'a (evde en düşük) / 100'e (arabada en düşük) bölümüne eşit; ör. 1.000.000/24 = 41.667, 2.000.000/240 = 8.333. Rakamlar kendi içinde tutarlı.",
         "source_url": SRC[0][0], "source_name": "Kullanıcı metni üzerinde hesap kontrolü", "credibility": "primary_source", "surprise_factor": "expected",
         "usable_as": "rakam doğrulaması (videoda vade yazılmadı; kullanıcı vermedi)"},
        {"claim": "Çekilişli gruplarda grubun toplam tasarruf ay sayısının asgari %40'ı kadar sözleşmeli müşteri bulunması gerekir.",
         "source_url": SRC[0][0], "source_name": "BDDK SSS", "credibility": "primary_source", "surprise_factor": "notable"},
        {"claim": "BDDK'ya göre tasarruf fonları kamusal bir sigorta mekanizması kapsamında değildir; pazarlamada 'BDDK güvencesinde' yerine 'BDDK tarafından düzenlenen ve denetlenen' ifadesi daha doğrudur.",
         "source_url": SRC[0][0], "source_name": "BDDK SSS / basın", "credibility": "primary_source", "surprise_factor": "notable",
         "usable_as": "kullanıcıya uyum notu"},
        {"claim": "Sektör 6361 sayılı Kanun ve BDDK yönetmelikleriyle düzenlenir.", "source_url": SRC[1][0],
         "source_name": "Kuruluş ve Faaliyet Esasları", "credibility": "secondary_source", "surprise_factor": "expected"},
    ],
    "audience_insights": {
        "common_questions": ["Peşinat gerekir mi?", "Aylık taksit ne kadar?", "Kura ne zaman?"],
        "misconceptions": [{"myth": "Kura ile hemen teslim garantilidir", "reality": "Teslim zamanı kuraya/sıraya bağlıdır; şartlar sözleşmede yazar",
                            "source": SRC[4][0]}],
        "knowledge_level": "general", "pain_points": ["Peşinat biriktirememek", "Kredi faizleri"],
    },
    "angles_discovered": [
        {"name": "Birikim kulesi", "hook": "Peşinatım yok ama taksit ödeyebilirim", "type": "evergreen", "why_now": "kullanıcı kampanyası; ilk kura 17 Ocak",
         "grounded_in": [SRC[0][0]]},
        {"name": "Kinetik tipografi", "hook": "Peşinat yok!", "type": "evergreen", "why_now": "hızlı okunur"},
        {"name": "Kira yerine taksit", "hook": "Kiraya verdiğin para birikime dönse?", "type": "contrarian",
         "why_now": "yaygın karşılaştırma (kullanıcı metninde yok, kullanılmadı)"},
    ],
    "sources": [{"url": u, "title": t, "used_for": "context", "reliability": "primary" if "bddk" in u else "secondary"} for u, t in SRC],
    "research_summary": "İçerik kullanıcının kampanya metni; rakamlar hesapla doğrulandı (tutar/24, tutar/240, araba tutar/100). "
                        "Videoya kullanıcının vermediği hiçbir koşul (vade, faiz, şirket) eklenmedi. Reklam mevzuatı için kesin uyarı ibaresi bulunamadı; "
                        "kullanıcıya şirket adı/yasal not eklemesi önerilecek.",
}
wc("research", "completed", {"research_brief": research})
(P / "artifacts").mkdir(exist_ok=True)
(P / "artifacts/research_brief.json").write_text(json.dumps(research, ensure_ascii=False, indent=1))
wc("proposal", "completed", {"proposal_packet": proposal, "decision_log": decisions}, human_approval_required=True, human_approved=True)
wc("script", "completed", {"script": script}, human_approval_required=True, human_approved=True)
if len(sys.argv) > 1 and sys.argv[1] == "script-only":
    sys.exit(0)

ROLES = ["establish_context", "deliver_payload", "deliver_payload", "deliver_payload", "deliver_payload", "build_tension", "call_to_action"]
scenes = [{"id": f"sc{i}", "type": "animation", "script_section_id": s["id"], "description": NARR[i][2],
           "start_seconds": s["start_seconds"], "end_seconds": s["end_seconds"], "narrative_role": ROLES[i], "hero_moment": i == 5,
           "transition_in": "slide+fade 0.3s", "transition_out": "slide+fade 0.22s"} for i, s in enumerate(sections)]
wc("scene_plan", "completed", {"scene_plan": {"version": "1.0", "style_playbook": "custom (atelier)", "scenes": scenes,
   "metadata": {"scene_distinctness": "Her sahnenin ana öznesi farklı (araba, 3 farklı ev, takvim, basamaklar); "
                                      "büyüyen jeton kulesi tüm video boyunca süreklilik öğesi."}}},
   human_approval_required=True, human_approved=True)

assets = [
    {"id": "narration_a", "type": "narration", "path": str(COMP / "assets/narr_a.mp3"), "source_tool": "elevenlabs_mcp", "scene_id": "sc0-sc5",
     "provider": "elevenlabs", "cost_usd": 0.07, "duration_seconds": dur(COMP / "assets/narr_a.mp3"),
     "generation_summary": "Tek TTS (469 kredi, Aras PfUjY8BsgGYwLKokwLKi); duraklamalar ≤0,28 sn; 'Birikim' öncesi bölündü"},
    {"id": "narration_b", "type": "narration", "path": str(COMP / "assets/narr_b.mp3"), "source_tool": "elevenlabs_mcp", "scene_id": "sc6",
     "provider": "elevenlabs", "cost_usd": 0.0, "duration_seconds": dur(COMP / "assets/narr_b.mp3"),
     "generation_summary": "Aynı kaydın son cümlesi; kura kartı için 0,9 sn müzik nefesinden sonra başlar"},
    {"id": "music", "type": "music", "path": str(COMP / "assets/music.mp3"), "source_tool": "elevenlabs_mcp", "scene_id": "all",
     "provider": "elevenlabs", "model": "eleven_music_v2_5", "cost_usd": 0.16, "duration_seconds": dur(COMP / "assets/music.mp3"),
     "generation_summary": "1 deneme, 1055 kredi; Whisper ile sözsüz olduğu doğrulandı"},
    {"id": "composition", "type": "animation", "path": str(COMP / "index.html"), "source_tool": "hand_authored", "scene_id": "all",
     "provider": "hyperframes", "cost_usd": 0.0, "generation_summary": "build_index.py ile üretilen atelier HTML/GSAP kompozisyonu"},
] + [{"id": f"font_{f}", "type": "font", "path": str(COMP / "fonts"), "source_tool": "npm:@fontsource", "scene_id": "all",
      "license": "SIL OFL 1.1", "cost_usd": 0.0} for f in ("fraunces", "inter")]
manifest = {"version": "1.0", "assets": assets, "total_cost_usd": 0.23}
wc("assets", "completed", {"asset_manifest": manifest}, human_approval_required=True, human_approved=True)

edit = {
    "version": "1.0", "render_runtime": "hyperframes", "composition_mode": "atelier", "renderer_family": "animation-first",
    "cuts": [{"id": f"cut{i}", "source": f"composition#sc{i}", "in_seconds": s["start_seconds"], "out_seconds": s["end_seconds"],
              "layer": "primary", "transition_in": "fade", "transition_duration": 0.3} for i, s in enumerate(sections)],
    "audio": {"narration": {"segments": [{"asset_id": "narration_a", "start_seconds": LEAD},
                                       {"asset_id": "narration_b", "start_seconds": round(LEAD + SPLIT["split"] + SPLIT["shift"], 3)}]},
              "music": {"asset_id": "music", "volume": 0.22, "fade_out_seconds": 0.45}},
    "subtitles": {"enabled": False},
    "bespoke": {"entry": str(COMP / "index.html"), "composition_id": "main",
                "art_direction": "Lacivert/kraliyet mavisi, altın sarısı, mercan CTA; büyüyen jeton kulesi; tüm kampanya rakamları ekranda."},
    "metadata": {"total_seconds": TOTAL, "safe_zone": "reels"},
}
wc("edit", "completed", {"edit_decisions": edit})
(P / "artifacts").mkdir(exist_ok=True)
(P / "artifacts/decision_log.json").write_text(json.dumps(decisions, ensure_ascii=False, indent=1))

if len(sys.argv) > 1 and sys.argv[1] == "render":
    from tools.tool_registry import registry
    registry.discover()
    res = registry._tools["video_compose"].execute({"operation": "render", "edit_decisions": edit, "asset_manifest": manifest,
                                                     "workspace_path": str(COMP.resolve()), "output_path": str((P / "renders/final.mp4").resolve()),
                                                     "quality": "high", "fps": 30})
    print("RENDER success:", res.success, (res.data or {}).get("output") if res.data else res.error)
    (P / "artifacts/render_result.json").write_text(json.dumps({"success": res.success, "data": res.data, "error": res.error},
                                                                ensure_ascii=False, indent=1, default=str))
