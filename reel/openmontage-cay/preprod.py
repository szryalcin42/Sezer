#!/usr/bin/env python3
"""Research / proposal / script checkpoints for 'Çay nasıl demlenir?'. Run from OpenMontage root."""
import json, subprocess, sys
from pathlib import Path
sys.path.insert(0, ".")
from lib.checkpoint import write_checkpoint  # noqa: E402

PID = "cay-nasil-demlenir"; ROOT = Path("projects"); P = ROOT / PID; TODAY = "2026-12-03"
LEAD, TAIL = 0.35, 0.35
SOURCES_CARD = 5.0

def dur(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)],
                                capture_output=True, text=True).stdout)

SRC = {
    "polat": ("https://www.worldteanews.com/origins/cay-method-first-its-kind-study-evaluates-traditional-turkish-tea-infusion",
              "World Tea News — Polat, Kalcıoğlu & Müezzinoğlu (Atatürk Çay ve Bahçe Kültürleri Araştırma Enstitüsü): geleneksel Türk demleme çalışması"),
    "fernando": ("https://nutritionj.biomedcentral.com/articles/10.1186/s12937-015-0060-x",
                 "Fernando & Soysa (2015), Nutrition Journal — siyah çay demlenirken fitokimyasal salınım kinetiği"),
    "springer": ("https://link.springer.com/content/pdf/10.1007/s002170050406.pdf",
                 "Eur Food Res Technol (1999) — siyah çayda demleme süresi ile fenolik çıkışı"),
    "ankara": ("https://dergipark.org.tr/en/download/article-file/3147556",
               "Ankara Üniv. Eczacılık Fak. Dergisi (2023) — Türk usulü demlemede renk/parlaklık ve florür (DergiPark)"),
    "pasabahce": ("https://www.pasabahce.com/en-ba/ilham-kosesi/cay-demlemenin-puf-noktalari-iyi-cay-nasil-demlenir/",
                  "Paşabahçe — Çay demlemenin püf noktaları"),
    "yummy": ("https://yummyistanbul.com/how-to-make-turkish-tea/", "Yummy Istanbul — iki demlikli çay, adım adım"),
    "tasting": ("https://www.tastingtable.com/1250384/turkish-double-tea-pot/", "Tasting Table — Türk çaydanlığının iki katlı yapısı"),
    "haberturk": ("https://www.haberturk.com/htgastro/lezzetli-hatlar/iyi-cay-nasil-demlenir-3584707", "Habertürk — İyi çay nasıl demlenir?"),
}

NARR = [
    ("hook", "Tavşan kanı çay nasıl demlenir? Sırrı, iki katlı çaydanlıkta.",
     "İki katlı çaydanlık silueti; tavşan kanı renkte tek bir çay damlası (kahraman) belirir."),
    ("water", "Bir: Taze ve kireçsiz su. Alttaki çaydanlıkta kaynat.",
     "Alt çaydanlık kesiti: berrak su, dipten yükselen kaynama kabarcıkları; kireç parçacıkları süzülüp kaybolur."),
    ("dry_leaf", "İki: Kuru çayı üstteki demliğe koy. Buharla hafifçe ısınsın.",
     "Üst demlik: kıvrık kuru çay yaprakları düşer; alttan yükselen buhar kıvrımları onları sarar."),
    ("pour", "Üç: Kaynayan suyu demliğe dök ve ocağı kıs. Çay kaynamaz, alttaki buharla demlenir.",
     "Su akışı demliğe dökülür; alev büyükten küçüğe iner; yapraklar açılır, renk yayılmaya başlar."),
    ("time", "Dört: Sabır. Araştırmalara göre ideal demleme süresi on beş dakika.",
     "Dev kum saati / kadran 0'dan 15'e döner; kaynak notu: Atatürk Çay ve Bahçe Kültürleri Araştırma Enstitüsü."),
    ("overbrew", "Ve dikkat: Fazla bekleyen çayın rengi koyulaşır, parlaklığı düşer, tadı acılaşır. Otuz dakikayı geçirme.",
     "Renk şeridi berrak kehribardan koyu kahveye kayar; parlaklık göstergesi düşer; kırmızı '30 dk' sınırı."),
    ("glass", "Beş: Bardağa önce demi koy, üstünü sıcak suyla tamamla. Tavşan kanı rengini yakala.",
     "İnce belli bardak: önce koyu dem, sonra sıcak su — renk tavşan kanına döner; renk ölçeği."),
    ("outro", "Taze su, kısık ateş, on beş dakika. Afiyet olsun!",
     "Tabakta çay bardağı, üç sır kartı, Afiyet olsun."),
]
sections, t = [], 0.0
for i, (sid, text, vis) in enumerate(NARR):
    length = round(LEAD + dur(P / "composition/assets" / f"vo{i}.mp3") + TAIL + (0.6 if sid == "outro" else 0), 2)
    sections.append({"id": sid, "label": sid, "text": text, "start_seconds": round(t, 2), "end_seconds": round(t + length, 2),
                     "speaker_directions": f"ElevenLabs, Oguz Delioğlu — Turkish Narrator, eleven_multilingual_v2 (vo{i}.mp3)",
                     "enhancement_cues": [{"type": "animation", "description": vis}]})
    t += length
sections.append({"id": "sources", "label": "Kaynaklar", "text": "(dış ses yok) Kaynaklar kartı",
                 "start_seconds": round(t, 2), "end_seconds": round(t + SOURCES_CARD, 2),
                 "enhancement_cues": [{"type": "overlay", "description": "Araştırma kaynakları listesi"}]})
TOTAL = round(t + SOURCES_CARD, 2)

research = {
    "version": "1.0", "topic": "Türk çayı nasıl demlenir?", "research_date": TODAY,
    "landscape": {
        "existing_content": [
            {"title": "Çay demlemenin püf noktaları", "source": "Paşabahçe", "url": SRC["pasabahce"][0], "angle": "ipucu listesi",
             "what_it_covers": "su, demlik, süre", "what_it_misses": "kaynak gösterilen bilimsel dayanak"},
            {"title": "İyi çay nasıl demlenir?", "source": "Habertürk", "url": SRC["haberturk"][0], "angle": "haber/ipucu",
             "what_it_covers": "geleneksel yöntem", "what_it_misses": "görsel anlatım"},
            {"title": "How to make Turkish tea", "source": "Yummy Istanbul", "url": SRC["yummy"][0], "angle": "adım adım tarif",
             "what_it_covers": "iki demlik, bardakta seyreltme", "what_it_misses": "neden-sonuç"},
        ],
        "saturated_angles": ["Çay tarifi çekimi", "'Çayı yanlış demliyormuşuz' başlıklı haberler"],
        "underserved_gaps": ["Demlemenin bilimini (süre, renk, acılık) kaynak göstererek anlatan kısa animasyon"],
    },
    "data_points": [
        {"claim": "Geleneksel Türk demlemesinde ideal süre 15 dakika; 30 dakikayı geçmemeli. Süre uzadıkça demin parlaklığı düşer.",
         "source_url": SRC["polat"][0], "source_name": "Polat ve ark. (Atatürk Çay ve Bahçe Kültürleri Araştırma Enst.), World Tea News üzerinden",
         "credibility": "secondary_source", "surprise_factor": "notable", "usable_as": "4. ve dikkat sahneleri"},
        {"claim": "Siyah çayda demleme süresi uzadıkça polifenol/fenolik madde çıkışı artar (acılık ve burukluk kaynağı).",
         "source_url": SRC["fernando"][0], "source_name": "Fernando & Soysa 2015, Nutrition Journal",
         "credibility": "primary_source", "surprise_factor": "expected", "usable_as": "dikkat sahnesi"},
        {"claim": "Bir siyah çay denemesinde toplam fenolikler 0,5 ile 10 dakika arasında yaklaşık iki katına çıktı.",
         "source_url": SRC["springer"][0], "source_name": "Eur Food Res Technol 1999", "credibility": "primary_source", "surprise_factor": "surprising"},
        {"claim": "Çaydanlıkta alttaki kaynar su, üstteki demi uzun demleme boyunca sıcak tutar; dem bardakta sıcak suyla seyreltilir.",
         "source_url": SRC["tasting"][0], "source_name": "Tasting Table", "credibility": "secondary_source", "surprise_factor": "expected"},
        {"claim": "Kireçsiz içme suyu önerilir; kaynar suyun acılaştırabileceği, ideal sıcaklığın türüne göre ~85–95 °C olduğu belirtilir.",
         "source_url": SRC["pasabahce"][0], "source_name": "Paşabahçe / Habertürk", "credibility": "anecdotal", "surprise_factor": "expected"},
    ],
    "audience_insights": {
        "common_questions": ["Çay kaç dakika demlenmeli?", "Çay neden acı olur?", "Tavşan kanı nasıl tutturulur?"],
        "misconceptions": [{"myth": "Ne kadar çok demlenirse o kadar iyi", "reality": "15 dk sonrası parlaklık düşer, 30 dk aşılmamalı; acı maddeler artar",
                            "source": SRC["polat"][0]}],
        "knowledge_level": "general",
        "pain_points": ["Acı çay", "Bulanık/koyu dem"],
    },
    "angles_discovered": [
        {"name": "Bir çay yaprağının yolculuğu", "hook": "Tavşan kanı çay nasıl demlenir?", "type": "narrative",
         "why_now": "Kahve reel'inin 'kabarcığın yolculuğu' kurgusunun kardeşi; seri hissi", "grounded_in": [SRC["polat"][0]]},
        {"name": "15 dakika kuralı", "hook": "Çayın sihirli sayısı: 15", "type": "data_driven", "why_now": "araştırma bulgusu net"},
        {"name": "Acı çay mitleri", "hook": "Çayınız neden acı?", "type": "contrarian", "why_now": "yaygın şikâyet"},
    ],
    "sources": [{"url": u, "title": tl, "used_for": "data_points",
                 "reliability": "primary" if k in ("fernando", "springer", "ankara") else ("secondary" if k in ("polat", "tasting", "yummy") else "anecdotal")}
                for k, (u, tl) in SRC.items()],
    "research_summary": "15 dakika/30 dakika rakamı Polat ve ark. çalışmasından (World Tea News haberi üzerinden; birincil makale doğrulanamadı). "
                        "Süre–polifenol ilişkisi hakemli çalışmalarla destekli. Sıcaklık ve kireçsiz su tavsiyeleri popüler kaynaklardan.",
}

def concept(cid, title, hook, ns, visual, why):
    return {"id": cid, "title": title, "hook": hook, "narrative_structure": ns, "visual_approach": visual,
            "target_platform": "instagram", "target_duration_seconds": TOTAL, "why_this_works": why,
            "key_points": ["Taze kireçsiz su", "Kuru çayı ısıt", "Kısık ateş/buhar", "15 dakika", "30 dk sınırı", "Bardakta seyreltme"],
            "tone": "sıcak, sakin, güven veren"}

proposal = {
    "version": "1.0",
    "concept_options": [
        concept("A", "Bir çay yaprağının yolculuğu", "Tavşan kanı çay nasıl demlenir?", "journey",
                "Tek bir kıvrık çay yaprağı: kuru → buharla ısınır → suda açılır → renk verir → bardakta tavşan kanı. HyperFrames atelier.",
                "Kahve reel'iyle aynı dil (seri), araştırma bulgusu net bir doruk sahnesi"),
        concept("B", "15 dakika kuralı", "Çayın sihirli sayısı: 15", "data_narrative", "Sayaç/kadran odaklı veri anlatımı", "tek net bulgu"),
        concept("C", "Acı çay mitleri", "Çayınız neden acı?", "myth_busting", "Mit/gerçek kartları", "yaygın şikâyet"),
    ],
    "selected_concept": {"concept_id": "A", "rationale": "Kullanıcı: 'Aynı şekilde yap. Araştırmaları ekle' — kahve reel'iyle aynı yol (yolculuk konsepti, HyperFrames, ElevenLabs ses+müzik), araştırma kaynakları videoya ve rapora eklenir.",
                         "modifications": ["Sona 'Kaynaklar' kartı eklendi", "Yeni dış ses ElevenLabs ile üretildi (mevcut kayıt yok)"]},
    "production_plan": {
        "pipeline": "animation", "playbook": "custom (atelier)", "renderer_family": "animation-first",
        "render_runtime": "hyperframes", "composition_mode": "atelier",
        "art_direction": "Akşamüstü bakır-çini: koyu lacivert/is zemin, tavşan kanı kırmızısı ve kehribar vurgu, ince belli bardak; Fraunces + Inter.",
        "delivery_promise": {"promise_type": "motion_led", "motion_required": True, "source_required": False, "tone_mode": "sıcak, eğitici",
                             "quality_floor": "presentable", "approved_fallback": None},
        "music_source": {"source_type": "ai_generated", "provider": "elevenlabs (eleven_music_v2_5)", "mood_direction": "sakin Anadolu sabahı, bağlama+kanun",
                         "estimated_cost_usd": 0.16},
        "voice_selection": {"provider": "elevenlabs", "voice_id": "jXQQtt6VqErg2FxVySNR", "rationale": "Doğal İstanbul Türkçesi, sıcak anlatıcı",
                            "estimated_cost_usd": 0.10, "sample_approval_required": False},
        "decision_log_ref": "decision_log",
        "stages": [
            {"stage": "script", "tools": [], "approach": "Araştırmaya dayalı 8 bölüm + kaynak kartı"},
            {"stage": "assets", "tools": [{"tool_name": "elevenlabs_mcp", "role": "TTS + müzik", "available": True}], "approach": "1 TTS, 1 müzik"},
            {"stage": "compose", "tools": [{"tool_name": "video_compose", "role": "HyperFrames atelier render", "available": True}], "approach": "1080x1920 30fps"},
        ],
    },
    "cost_estimate": {"total_estimated_usd": 0.27, "budget_verdict": "within_budget",
                      "line_items": [{"tool": "elevenlabs tts", "operation": "dış ses (673 kredi)", "estimated_usd": 0.10},
                                     {"tool": "elevenlabs music", "operation": "müzik (1055 kredi)", "estimated_usd": 0.16},
                                     {"tool": "video_compose", "operation": "yerel render", "estimated_usd": 0.0}]},
    "approval": {"status": "approved", "user_notes": "Çay nasıl demlenir? Aynı şekilde yap. Araştırmaları ekle"},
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
        "Kullanıcı 'aynı şekilde yap' dedi; önceki projede kalan onaylar atlanmıştı",
        [opt("pre_authorized", "Önceki proje gibi uçtan uca", "kullanıcı isteği"), opt("per_gate", "Her kapıda onay", "varsayılan", "kullanıcı aynı yolu istedi", 0.3)]),
    dec(2, "proposal", "concept_selection", "Concept", "A", "Kahve reel'inin 'yolculuk' kurgusuyla seri",
        [opt("A", "Çay yaprağının yolculuğu", "seri"), opt("B", "15 dakika kuralı", "veri", "A seriyle uyumlu", 0.6), opt("C", "Acı çay mitleri", "mit", "A seriyle uyumlu", 0.5)]),
    dec(3, "proposal", "render_runtime_selection", "Render runtime", "hyperframes", "Kahve reel'iyle aynı runtime (kullanıcı 'aynı şekilde')",
        [opt("hyperframes", "HyperFrames", "organik hareket, aynı dil"), opt("remotion", "Remotion", "kart/grafik", "kullanıcı aynı yolu istedi", 0.6),
         opt("ffmpeg", "FFmpeg", "kesme", "hareket odaklı brief için yetersiz", 0.1)]),
    dec(4, "proposal", "composition_mode", "Composition authoring mode", "atelier", "Sıfırdan görsel dil",
        [opt("atelier", "Atelier", "özgün"), opt("templated", "Templated", "hızlı", "aynı görünüm riski", 0.4)]),
    dec(5, "proposal", "voice_selection", "Narration TTS provider", "elevenlabs:jXQQtt6VqErg2FxVySNR",
        "Mevcut kayıt yok; ElevenLabs Türkçe anlatıcı, eleven_multilingual_v2, tek kayıt",
        [opt("elevenlabs", "ElevenLabs Oguz Delioğlu", "doğal Türkçe"), opt("piper_tr", "Piper", "ücretsiz", "kalite ve tutarlılık", 0.4)]),
    dec(6, "proposal", "music_source", "Background music", "elevenlabs_music_v2_5", "Pixabay otomatik isteklere kapalı; kahve reel'iyle aynı yol",
        [opt("elevenlabs_music_v2_5", "ElevenLabs Music", "aynı yol"), opt("pixabay_music", "Pixabay", "ücretsiz", "403 bot koruması", 0.0)]),
]}

script = {"version": "1.0", "title": "Çay nasıl demlenir? — Bir çay yaprağının yolculuğu", "total_duration_seconds": TOTAL,
          "sections": sections, "voice_performance": {"performance_intent": "Sıcak, sakin, güven veren", "pacing_profile": "conversational"}}

def wc(stage, status, arts, **kw):
    p = write_checkpoint(ROOT, PID, stage, status, arts, pipeline_type="animation", **kw); print("OK", stage, status)

wc("research", "completed", {"research_brief": research})
wc("proposal", "completed", {"proposal_packet": proposal, "decision_log": decisions}, human_approval_required=True, human_approved=True)
wc("script", "completed", {"script": script}, human_approval_required=True, human_approved=True)
(P / "artifacts").mkdir(exist_ok=True)
(P / "artifacts/decision_log.json").write_text(json.dumps(decisions, ensure_ascii=False, indent=1))
(P / "artifacts/research_brief.json").write_text(json.dumps(research, ensure_ascii=False, indent=1))
print("TOTAL", TOTAL)
for s in sections: print(f"{s['start_seconds']:6.2f}-{s['end_seconds']:6.2f} {s['id']}")
