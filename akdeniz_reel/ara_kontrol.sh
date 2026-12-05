#!/usr/bin/env bash
# Kullanım: ./ara_kontrol.sh   (ara_kontrol_veri.js güncellendikten sonra)
# Çıktı: gorseller/ara_kontrol/ara_kontrol_HHMM.png  (+ ek görseller: _detay klasörü)
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p gorseller/ara_kontrol
node - "$PWD" <<'JS'
const { chromium } = require('playwright'); const dir = process.argv[2];
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  const errs = []; p.on('pageerror', e => errs.push(e.message));
  await p.goto('file://' + dir + '/ara_kontrol.html'); await p.evaluate(() => document.fonts.ready);
  if (errs.length) { console.error('Sayfa hatası:', errs.join('\n')); process.exit(1); }
  const info = await p.evaluate(() => ({ saat: hh(SAAT_NOKTASI).replace(':', ''), H, C, E }));
  const out = `${dir}/gorseller/ara_kontrol/ara_kontrol_${info.saat}.png`;
  await p.locator('#s5').screenshot({ path: out });
  console.log(out, `hedef=${info.H.toFixed(1)} ciro=${info.C.toFixed(1)} olmasi_gereken=${info.E.toFixed(1)}`);
  await b.close();
})();
JS
