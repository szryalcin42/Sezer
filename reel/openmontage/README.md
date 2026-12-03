# Türk kahvesi neden köpürür? — Kabarcığın yolculuğu (OpenMontage)

OpenMontage `animation` hattıyla, HyperFrames (HTML/GSAP, atelier) ile üretildi.

- Video: `turk_kahvesi_kopuk_kabarcigin_yolculugu.mp4` — 1080×1920, 30 fps, 52 sn
- Dış ses: `../voice/0-7.mp3` (mevcut ElevenLabs kaydı, yeniden kullanıldı)
- Müzik: ElevenLabs Music v2.5 (sözsüz akustik kafe parçası)
- Altyazı: Whisper kelime zamanlamalarından, videoya gömülü
- `index.html`: HyperFrames kompozisyonu (`build_index.py` ile üretilir)
- `pipeline_stages.py`: OpenMontage aşama kayıtları + `video_compose` render
- `decision_log.json`: üretim kararları ve onaylar

Yeniden üretmek için OpenMontage içinde `projects/turk-kahvesi-kopuk-v2/` klasörü gerekir
(fontlar, GSAP ve ses dosyaları orada).
