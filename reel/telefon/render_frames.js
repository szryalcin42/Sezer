// reel.html'i kare kare JPEG'e çevirir. Kullanım: node render_frames.js reel.html build/ [all|preview] 30
const {chromium} = require('playwright');
const fs = require('fs');
const [html, out, mode = 'all', fpsArg = '30'] = process.argv.slice(2);
const FPS = +fpsArg;
(async () => {
  const tl = JSON.parse(fs.readFileSync(out + '/timeline.json', 'utf8'));
  const b = await chromium.launch();
  const p = await b.newPage({viewport: {width: 1080, height: 1920}});
  p.on('pageerror', e => console.error('sayfa hatası:', e.message));
  await p.addInitScript(t => { window.TIMELINE = t; }, tl);
  await p.goto('file://' + html);
  await p.evaluate(() => document.fonts.ready);
  await p.waitForTimeout(500);
  fs.writeFileSync(out + '/events.json', JSON.stringify(await p.evaluate(() => window.EVENTS)));
  if (mode === 'preview') {
    // her sahnenin ortası ve sonundan birer kare
    let i = 0;
    for (const s of tl.scenes) for (const f of [0.55, 0.97]) {
      await p.evaluate(t => window.render(t), s.start + s.dur * f);
      await p.screenshot({path: `${out}/prev_${i++}.jpg`, type: 'jpeg', quality: 80});
    }
  } else {
    const n = Math.ceil(tl.total * FPS);
    for (let i = 0; i < n; i++) {
      await p.evaluate(t => window.render(t), i / FPS);
      await p.screenshot({path: `${out}/f${String(i).padStart(5, '0')}.jpg`, type: 'jpeg', quality: 92});
      if (i % 150 === 0) console.log(`kare ${i}/${n}`);
    }
  }
  await b.close();
})();
