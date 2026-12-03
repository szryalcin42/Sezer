#!/usr/bin/env python3
"""Research / proposal / script checkpoints for 'Samsun'a özgü Çakallı menemeni'. Run from OpenMontage root.

The narration is one continuous ElevenLabs take (pauses capped at 0.3 s by tighten_narration.py),
so scene boundaries are cut on word timestamps instead of per-section audio clips: no silent gaps.
"""
import json, sys
from pathlib import Path
sys.path.insert(0, ".")
from lib.checkpoint import write_checkpoint  # noqa: E402

PID = "cakalli-menemeni"; ROOT = Path("projects"); P = ROOT / PID; TODAY = "2026-12-03"
LEAD = 0.25          # narration starts 0.25 s into the video
TOTAL = 45.0         # requested length
WORDS = json.loads((P / "assets/audio/words.json").read_text())
FIRST = [0, 12, 27, 38, 47, 59, 66, 75]   # first word of each section

SRC = {
    "turkpatent": ("https://ci.turkpatent.gov.tr/cografi-isaretler/detay/802",
                   "TÜRKPATENT Coğrafi İşaretler Portalı — Çakallı Menemeni (C2019/105, geleneksel ürün adı, 25.02.2020)"),
    "kure": ("https://kureansiklopedi.com/tr/detay/cakalli-menemeni-2fbfb",
             "Küre Ansiklopedisi — Çakallı Menemeni (tescil belgesindeki tarif ve ölçüler)"),
    "kavak": ("https://www.samsunkavak.gov.tr/cakalli-menemeni", "T.C. Kavak Kaymakamlığı — Çakallı Menemeni"),
    "milliyet": ("https://www.milliyet.com.tr/galeri/sosyal-medya-onu-konusuyor-talep-patladi-6057925",
                 "Milliyet — Çakallı'da menemen yapan tesisler"),
    "haberturk": ("https://www.haberturk.com/htgastro/lezzetli-hatlar/viral-oldu-cakalli-menemen-3894205",
                  "Habertürk — Viral oldu: Çakallı menemen"),
    "tubitak": ("https://bilimteknik.tubitak.gov.tr/system/files/makale/cografi_isaretler.pdf",
                "TÜBİTAK Bilim ve Teknik — Coğrafi işaretler (Çakallı Menemeni tescilli geleneksel ürün adı)"),
    "yemek": ("https://yemek.com/tarif/samsun-cakalli-menemen/", "yemek.com — Orijinal lezzet: Samsun Çakallı menemen"),
    "cumhuriyet": ("https://www.cumhuriyet.com.tr/gurme/samsun-dan-sofralara-gelen-lezzet-cakalli-menemen-tarifi-2526826",
                   "Cumhuriyet Gurme — Samsun'dan sofralara: Çakallı menemen tarifi"),
    "atauni": ("https://avesis.atauni.edu.tr/yayin/0b8fd7f7-4979-47b2-8255-759b6b4dc19d/gastronomik-bir-urun-ve-turistik-bir-deger-olan-cakalli-menemeninin-yerel-halk-tarafindan-degerlendirilmesi",
               "Atatürk Üniv. AVESİS — Çakallı Menemeni'nin yerel halk tarafından değerlendirilmesi (akademik çalışma)"),
}

NARR = [
    ("hook", "Samsun'un en meşhur kahvaltısı: Çakallı menemeni. Peki onu sıradan menemenden ayıran ne?",
     "Kinetik başlık; altta buharı tüten bakır sahanda hazır menemen."),
    ("origin", "Adını Kavak ilçesindeki Çakallı'dan alıyor. Samsun-Ankara yolunun bu durağında bugün yirmi beşe yakın menemenci var.",
     "Samsun → Ankara yol çizgisi, Çakallı iğnesi, ≈25 menemenci sayacı; altta akan yol şeritleri."),
    ("registry", "Ve iki bin yirmide, Türk Patent'ten geleneksel ürün adı tescili aldı.",
     "Dönen 'TESCİLLİ' mührü + tescil kartı (C2019/105 · 25.02.2020)."),
    ("no_onion", "Bir: soğan yok. Sadece yeşil biber, bol tereyağında kavrulur.",
     "Üstü çizilen soğan; kahraman sahanda tereyağı erir, biber halkaları düşer."),
    ("tomato", "İki: domatesin kabuğu soyulur, küçük doğranır, karıştırılarak pişer ve püre gibi ezilir.",
     "Domates kabuğu sıyrılır, ≤1 cm küpler, sahanda kırmızı püre girdabı."),
    ("yolk", "Üç: yumurtanın akı değil, yalnızca sarısı girer.",
     "Kırılan yumurta: ak çarpı ile dışarı, iki sarı sahana."),
    ("kasar", "Dört: en son kaşar eklenir; menemen ipek gibi bağlanır.",
     "Rendelenmiş kaşar yağar, sahanda erir; parlak 'ipek' yansıması."),
    ("outro", "Tereyağı, sarı, kaşar. Ekmeğinizi hazırlayın. Afiyet olsun!",
     "Tescilli ölçü listesi (1 porsiyon), ekmek + sahan, Afiyet olsun, kaynak satırı."),
]
S = [0.0] + [round(LEAD + WORDS[i][1] - 0.25, 2) for i in FIRST[1:]]
E = S[1:] + [TOTAL]
sections = []
for i, (sid, text, vis) in enumerate(NARR):
    sections.append({"id": sid, "label": sid, "text": text, "start_seconds": S[i], "end_seconds": E[i],
                     "speaker_directions": "ElevenLabs, Oguz Delioğlu — Turkish Narrator, eleven_multilingual_v2 (tek kesintisiz kayıt)",
                     "enhancement_cues": [{"type": "animation", "description": vis}]})

research = {
    "version": "1.0", "topic": "Samsun'a özgü Çakallı menemeni", "research_date": TODAY,
    "landscape": {
        "existing_content": [
            {"title": "Orijinal Lezzet: Samsun Çakallı Menemen", "source": "yemek.com", "url": SRC["yemek"][0], "angle": "tarif",
             "what_it_covers": "malzeme ve yapılış", "what_it_misses": "tescil ve köken bağlamı"},
            {"title": "Samsun'dan sofralara gelen lezzet", "source": "Cumhuriyet Gurme", "url": SRC["cumhuriyet"][0], "angle": "tarif + hikâye",
             "what_it_covers": "Kavak/Çakallı kökeni, soğansız kural", "what_it_misses": "tescilli ölçüler"},
            {"title": "Viral oldu: Çakallı menemen", "source": "Habertürk", "url": SRC["haberturk"][0], "angle": "viral haber",
             "what_it_covers": "püre kıvam, sarı + kaşar", "what_it_misses": "kaynaklı ölçü"},
        ],
        "saturated_angles": ["Menemen soğanlı mı soğansız mı tartışması", "Mekân önerisi listeleri"],
        "underserved_gaps": ["Tescil belgesindeki kurallara dayanan, 45 sn'lik animasyonlu anlatım"],
    },
    "data_points": [
        {"claim": "Çakallı Menemeni, TÜRKPATENT'te C2019/105 dosya numarasıyla 'geleneksel ürün adı' olarak 25.02.2020'de tescil edildi; başvuru sahibi Samsun Ticaret Borsası.",
         "source_url": SRC["turkpatent"][0], "source_name": "TÜRKPATENT Coğrafi İşaretler Portalı (arama özeti; sayfa bu ortamdan açılamadı)",
         "credibility": "primary_source", "surprise_factor": "notable", "usable_as": "tescil sahnesi"},
        {"claim": "Adını Samsun'un Kavak ilçesine bağlı Çakallı'dan alır; Çakallı Samsun–Ankara yolu üzerindedir.",
         "source_url": SRC["kure"][0], "source_name": "Küre Ansiklopedisi / Cumhuriyet", "credibility": "secondary_source", "surprise_factor": "expected",
         "usable_as": "köken sahnesi"},
        {"claim": "Çakallı'da menemen yapan yaklaşık 25 tesis var (bazı kaynaklarda ~30).",
         "source_url": SRC["milliyet"][0], "source_name": "Milliyet", "credibility": "secondary_source", "surprise_factor": "surprising",
         "usable_as": "köken sahnesi sayacı"},
        {"claim": "Tescilli tarif (1 porsiyon): 230 g domates, 50 g tereyağı, 35 g kaşar, 2 yumurta sarısı, 10 g yeşil biber, 3 g pul biber; domates soyulup ≤1 cm doğranır, karıştırılarak pişirilip ezilir; soğan kullanılmaz, yalnızca sarısı kullanılır.",
         "source_url": SRC["kure"][0], "source_name": "Küre Ansiklopedisi (tescil belgesini aktarıyor)", "credibility": "secondary_source",
         "surprise_factor": "surprising", "usable_as": "kural sahneleri + kapanış ölçü listesi"},
        {"claim": "Ustalara göre en lezzetlisi soğansız, yeşil biberle yapılır; kaşar ocaktan almadan hemen önce eklenir.",
         "source_url": SRC["cumhuriyet"][0], "source_name": "Cumhuriyet / yemek.com", "credibility": "anecdotal", "surprise_factor": "expected"},
    ],
    "audience_insights": {
        "common_questions": ["Çakallı menemeninin farkı ne?", "Soğan konur mu?", "Neden sadece yumurta sarısı?"],
        "misconceptions": [{"myth": "Çakallı menemeni, İzmir'in 'Menemen' coğrafi işaretiyle aynı şey",
                            "reality": "Çakallı Menemeni 2020'de ayrı bir 'geleneksel ürün adı' tescili aldı; İzmir'deki Menemen tescili ayrı bir kayıttır",
                            "source": SRC["turkpatent"][0]}],
        "knowledge_level": "general", "pain_points": ["Sulu menemen", "Ak pişince lastikleşen yumurta"],
    },
    "angles_discovered": [
        {"name": "Tescilli dört kural", "hook": "Sıradan menemenden ayıran ne?", "type": "evergreen",
         "why_now": "Tescil belgesi net kurallar veriyor", "grounded_in": [SRC["turkpatent"][0], SRC["kure"][0]]},
        {"name": "Yol üstü efsanesi", "hook": "Samsun–Ankara yolunda 25 menemenci", "type": "narrative", "why_now": "yer hikâyesi"},
        {"name": "Soğan tartışması", "hook": "Soğan koyan kaybeder", "type": "contrarian", "why_now": "sosyal medyada popüler tartışma"},
    ],
    "sources": [{"url": u, "title": tl, "used_for": "data_points",
                 "reliability": "primary" if k in ("turkpatent", "kavak", "tubitak", "atauni") else ("secondary" if k in ("kure", "milliyet", "haberturk") else "anecdotal")}
                for k, (u, tl) in SRC.items()],
    "research_summary": "Tescil bilgisi (C2019/105, 25.02.2020, geleneksel ürün adı) TÜRKPATENT portal kaydının arama özetinden; ölçüler Küre "
                        "Ansiklopedisi'nin tescil belgesi aktarımından. Ağ kısıtı yüzünden sayfalar bu ortamdan açılamadı; bilgiler arama "
                        "sonuçlarındaki özetlerle doğrulandı. '25 tesis' haber kaynaklı ve zamanla değişebilir.",
}

def concept(cid, title, hook, ns, visual, why):
    return {"id": cid, "title": title, "hook": hook, "narrative_structure": ns, "visual_approach": visual,
            "target_platform": "instagram", "target_duration_seconds": TOTAL, "why_this_works": why,
            "key_points": ["Kavak/Çakallı kökeni", "2020 tescili", "Soğan yok", "Soyulmuş, ezilmiş domates", "Sadece sarı", "En son kaşar"],
            "tone": "iştah açıcı, enerjik, güven veren"}

proposal = {
    "version": "1.0",
    "concept_options": [
        concept("A", "Tescilli dört kural", "Sıradan menemenden ayıran ne?", "tutorial",
                "Tek bir bakır sahan (kahraman) her kuralda doluyor: tereyağı → biber → domates püresi → sarı → kaşar. HyperFrames atelier.",
                "Çay/kahve reel'leriyle aynı dil; tescil belgesine dayalı net kurallar"),
        concept("B", "Yol üstü efsanesi", "Samsun–Ankara yolunda 25 menemenci", "journey", "Harita/yol odaklı", "yer hikâyesi"),
        concept("C", "Soğan tartışması", "Soğan koyan kaybeder", "myth_busting", "Mit/gerçek kartları", "tartışma çeker"),
    ],
    "selected_concept": {"concept_id": "A", "rationale": "Kullanıcı: 'Samsun'a özgü Çakallı menemenini anlat, ses boşlukları olmasın, 45 saniyelik olsun' — önceki reel'lerle aynı yol; kurallar araştırmaya dayalı.",
                         "modifications": ["Dış ses tek kesintisiz kayıt; duraklamalar ≤0,3 sn", "Kaynaklar ayrı sessiz kart yerine kapanışta seslendirme altında", "Süre tam 45 sn"]},
    "production_plan": {
        "pipeline": "animation", "playbook": "custom (atelier)", "renderer_family": "animation-first",
        "render_runtime": "hyperframes", "composition_mode": "atelier",
        "art_direction": "Sıcak kahvaltı: koyu ceviz zemin, bakır sahan, domates kırmızısı, tereyağı sarısı, biber yeşili; Fraunces + Inter.",
        "delivery_promise": {"promise_type": "motion_led", "motion_required": True, "source_required": False, "tone_mode": "iştah açıcı, eğitici",
                             "quality_floor": "presentable", "approved_fallback": None},
        "music_source": {"source_type": "ai_generated", "provider": "elevenlabs (eleven_music_v2_5)", "mood_direction": "neşeli Karadeniz sabahı, kemençe + bağlama",
                         "estimated_cost_usd": 0.16},
        "voice_selection": {"provider": "elevenlabs", "voice_id": "jXQQtt6VqErg2FxVySNR", "rationale": "Önceki reel'lerle aynı anlatıcı (seri tutarlılığı)",
                            "estimated_cost_usd": 0.11, "sample_approval_required": False},
        "decision_log_ref": "decision_log",
        "stages": [
            {"stage": "script", "tools": [], "approach": "Araştırmaya dayalı 8 bölüm, ~93 kelime"},
            {"stage": "assets", "tools": [{"tool_name": "elevenlabs_mcp", "role": "TTS + müzik", "available": True}], "approach": "1 TTS, 1 müzik; duraklamalar ffmpeg ile ≤0,3 sn"},
            {"stage": "compose", "tools": [{"tool_name": "video_compose", "role": "HyperFrames atelier render", "available": True}], "approach": "1080x1920 30fps, 45 sn"},
        ],
    },
    "cost_estimate": {"total_estimated_usd": 0.27, "budget_verdict": "within_budget",
                      "line_items": [{"tool": "elevenlabs tts", "operation": "dış ses (693 kredi)", "estimated_usd": 0.11},
                                     {"tool": "elevenlabs music", "operation": "müzik (1055 kredi)", "estimated_usd": 0.16},
                                     {"tool": "video_compose", "operation": "yerel render", "estimated_usd": 0.0}]},
    "approval": {"status": "approved", "user_notes": "Samsuna özgü çakallı menemeni anlat ses boşlukları olmasın 45 saniyelik olsun"},
}

def opt(i, label, reason, rej=None, score=1.0):
    o = {"option_id": i, "label": label, "score": score, "reason": reason}
    if rej: o["rejected_because"] = rej
    return o

def dec(n, stage, cat, subj, sel, reason, opts):
    return {"decision_id": f"d{n}", "stage": stage, "category": cat, "subject": subj, "selected": sel, "reason": reason,
            "options_considered": opts, "user_visible": True, "user_approved": True}

decisions = {"version": "1.0", "project_id": PID, "decisions": [
    dec(1, "proposal", "approval_policy", "Remaining gates", "pre_authorized",
        "Önceki iki reel kapılar atlanarak uçtan uca üretildi; kullanıcı yeni konuyu aynı akışta istedi",
        [opt("pre_authorized", "Uçtan uca", "önceki projelerle aynı"), opt("per_gate", "Her kapıda onay", "varsayılan", "kullanıcı akışı önceden yetkilendirdi", 0.3)]),
    dec(2, "proposal", "concept_selection", "Concept", "A", "Tescil belgesindeki kurallar en sağlam, en anlatılabilir içerik",
        [opt("A", "Tescilli dört kural", "araştırmaya dayalı"), opt("B", "Yol üstü efsanesi", "hikâye", "tarifi anlatmaz", 0.5), opt("C", "Soğan tartışması", "tartışma", "tek kural", 0.4)]),
    dec(3, "proposal", "render_runtime_selection", "Render runtime", "hyperframes", "Önceki reel'lerle aynı runtime",
        [opt("hyperframes", "HyperFrames", "aynı dil"), opt("remotion", "Remotion", "kart/grafik", "seri tutarlılığı", 0.6)]),
    dec(4, "proposal", "composition_mode", "Composition authoring mode", "atelier", "Sıfırdan görsel dil",
        [opt("atelier", "Atelier", "özgün"), opt("templated", "Templated", "hızlı", "aynı görünüm riski", 0.4)]),
    dec(5, "proposal", "voice_selection", "Narration TTS provider", "elevenlabs:jXQQtt6VqErg2FxVySNR",
        "Seri anlatıcısı; tek kayıt, duraklamalar ≤0,3 sn'ye kısaltıldı ('ses boşlukları olmasın')",
        [opt("elevenlabs", "ElevenLabs Oguz Delioğlu", "seri tutarlılığı"), opt("piper_tr", "Piper", "ücretsiz", "kalite", 0.4)]),
    dec(6, "proposal", "music_source", "Background music", "elevenlabs_music_v2_5", "Pixabay otomatik isteklere kapalı; seriyle aynı yol",
        [opt("elevenlabs_music_v2_5", "ElevenLabs Music", "aynı yol"), opt("pixabay_music", "Pixabay", "ücretsiz", "403 bot koruması", 0.0)]),
]}

script = {"version": "1.0", "title": "Çakallı menemeni — Tescilli dört kural", "total_duration_seconds": TOTAL,
          "sections": sections, "voice_performance": {"performance_intent": "Sıcak, enerjik, iştah açıcı", "pacing_profile": "conversational"}}

def wc(stage, status, arts, **kw):
    write_checkpoint(ROOT, PID, stage, status, arts, pipeline_type="animation", **kw); print("OK", stage, status)

wc("research", "completed", {"research_brief": research})
wc("proposal", "completed", {"proposal_packet": proposal, "decision_log": decisions}, human_approval_required=True, human_approved=True)
wc("script", "completed", {"script": script}, human_approval_required=True, human_approved=True)
(P / "artifacts").mkdir(exist_ok=True)
(P / "artifacts/decision_log.json").write_text(json.dumps(decisions, ensure_ascii=False, indent=1))
(P / "artifacts/research_brief.json").write_text(json.dumps(research, ensure_ascii=False, indent=1))
print("TOTAL", TOTAL)
for s in sections: print(f"{s['start_seconds']:6.2f}-{s['end_seconds']:6.2f} {s['id']}")
