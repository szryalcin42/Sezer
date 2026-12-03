# Çay nasıl demlenir? — Bir çay yaprağının yolculuğu (OpenMontage)

Bu reel, kahve reel'iyle aynı yöntemle hazırlandı: OpenMontage `animation` hattı ve HyperFrames (HTML/GSAP, atelier).

## Dosyalar

- `cay_nasil_demlenir_yapragin_yolculugu.mp4`: video (1080×1920, 30 fps, 54 sn)
- Ses ve müzik:
  - Dış ses: ElevenLabs TTS (ses `jXQQtt6VqErg2FxVySNR`). Tek kayıt olarak alındı, kelime zamanlarına göre `split_narration.py` ile 8 parçaya bölündü.
  - Müzik: ElevenLabs Music v2.5, sözsüz Anadolu esintili akustik bir parça.
- Altyazı: ElevenLabs kelime zamanlarından üretildi ve videoya gömüldü. Ekranda zaten yazan bilgiler altyazıda tekrar edilmedi.
- Araştırma:
  - `ARASTIRMA.md`: kaynaklar ve notlar.
  - `research_brief.json`: OpenMontage araştırma çıktısı.
  - Videonun son 5 saniyesindeki "Kaynaklar" kartı.
- Üretim betikleri:
  - `preprod.py`: araştırma, öneri ve senaryo kayıtları.
  - `build_index.py`: `index.html` kompozisyonunu üretir.
  - `pipeline_stages.py`: sahne planı, varlık ve kurgu kayıtlarını yazar, ardından `video_compose` ile render alır.
- `decision_log.json`: üretim kararları.

## Yeniden üretme

OpenMontage içindeki `projects/cay-nasil-demlenir/` klasörü gerekir; fontlar, GSAP ve ses dosyaları orada.
