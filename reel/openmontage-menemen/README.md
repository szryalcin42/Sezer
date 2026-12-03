# Çakallı menemeni — Tescilli dört kural (OpenMontage)

Bu reel, çay ve kahve reel'leriyle aynı yöntemle hazırlandı: OpenMontage `animation` hattı ve HyperFrames (HTML/GSAP, atelier).

## Dosyalar

- `cakalli_menemeni_tescilli_dort_kural.mp4`: video (1080×1920, 30 fps, tam 45 sn)
- Ses ve müzik:
  - Dış ses: ElevenLabs, ses `jXQQtt6VqErg2FxVySNR`. Tek ve kesintisiz bir kayıt olarak kullanılır.
  - `tighten_narration.py`, cümle aralarındaki duraklamaları en fazla 0,3 saniyeye indirir ve kelime zamanlarını buna göre yeniden hesaplar.
  - Sahneler ses klibine göre değil, kelime zamanlarına göre kesilir. Bu sayede bölüm aralarında sessiz boşluk oluşmaz.
  - Müzik: ElevenLabs Music v2.5, sözsüz Karadeniz esintili bir parça. Videonun sonuna kadar çalar.
- Altyazı: ElevenLabs kelime zamanlarından üretildi ve videoya gömüldü. Ekranda zaten yazan bilgiler altyazıda tekrar edilmedi.
- Araştırma:
  - `ARASTIRMA.md`: kaynaklar ve notlar.
  - `research_brief.json`: OpenMontage araştırma çıktısı.
  - Videoda: tescil kartı, "≈25 menemenci" sayacı ve kapanıştaki kaynak satırı.
- Üretim betikleri:
  - `preprod.py`: araştırma, öneri ve senaryo kayıtları.
  - `build_index.py`: `index.html` kompozisyonunu üretir.
  - `pipeline_stages.py`: sahne planı, varlık ve kurgu kayıtlarını yazar, ardından `video_compose` ile render alır.
- `decision_log.json`: üretim kararları.

## Yeniden üretme

OpenMontage içindeki `projects/cakalli-menemeni/` klasörü gerekir; fontlar, GSAP ve ses dosyaları orada.
