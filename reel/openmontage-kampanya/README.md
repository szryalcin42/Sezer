# Peşinatsız, taksitle — kampanya reel'i (OpenMontage)

Bu reel, önceki reel'lerle aynı yöntemle hazırlandı: OpenMontage `animation` hattı ve HyperFrames (HTML/GSAP, atelier).

## Dosyalar

- `pesinatsiz_taksit_kampanya.mp4`: video (1080×1920, 30 fps, 27,4 sn)
- Ses ve müzik:
  - Dış ses: ElevenLabs "Aras – Energetic Commercial" sesi (`PfUjY8BsgGYwLKokwLKi`), tek kayıt.
  - `tighten_narration.py`, duraklamaları en fazla 0,28 saniyeye indirir.
  - Kura kartı okunabilsin diye son cümleden ("Birikim yapmaya başla…") önce 0,9 saniyelik bir müzik nefesi bırakıldı.
  - Müzik: ElevenLabs Music v2.5, sözsüz, iyimser bir reklam parçası.
- Tüm kampanya rakamları ekranda yazılı. Dış ses her teklifin yalnızca en düşük taksitini söyler.
- Görsel süreklilik: her teklifte büyüyen altın jeton kulesi ("birikim" fikri).
- Üretim betikleri:
  - `stages.py`: OpenMontage aşama kayıtlarını (araştırma → kurgu) yazar ve `video_compose` ile render alır.
  - `build_index.py`: `index.html` kompozisyonunu üretir.

## Kampanya metni ve rakamlar

Rakamlar kullanıcının verdiği metinden alındı; videoya ek bir koşul (vade, faiz, şirket adı) eklenmedi.

| Tutar | En düşük taksit | En yüksek taksit |
|---|---|---|
| 1 milyon TL (araba) | 10.000 TL | 41.667 TL |
| 2 milyon TL (ev) | 8.333 TL | 83.333 TL |
| 3 milyon TL (ev) | 12.500 TL | 125.000 TL |
| 5 milyon TL (ev) | 20.833 TL | 208.333 TL |

**Rakam kontrolü:** Bütün rakamlar kendi içinde tutarlı.
- En yüksek taksitler tutarın 24'e bölümüne eşit.
- Evlerde en düşük taksitler tutarın 240'a, arabada 100'e bölümüne eşit.
- Ekranda yalnızca bu oranlardan çıkan TL tutarları var; vadeler (ay sayıları) yazmıyor.

**Yazım:** Metindeki "sende bir adım at" ifadesi "sen de bir adım at" olarak düzeltildi.

## Yayından önce

- Kampanyayı sunan şirketin adı/logosu videoda yok; eklenmesi gerekebilir.
- Tasarruf finansman sektörü BDDK tarafından düzenlenir ve denetlenir.
  - [BDDK'nın SSS sayfasına](https://www.bddk.org.tr/Sss/Liste/117) göre tasarruf fonları kamusal bir sigorta kapsamında değildir.
  - Reklamda "BDDK güvencesinde" gibi ifadelerden kaçınılmalı.
  - Gerekli yasal notlar ve organizasyon ücreti bilgisi için şirketin hukuk birimine danışılmalı.

## Yeniden üretme

OpenMontage içindeki `projects/kampanya-pesinatsiz/` klasörü gerekir; fontlar, GSAP ve ses dosyaları orada.
