// sahne.html'i kare kare çekip ffmpeg'e verir -> build/goruntu.mp4
// Kullanım: node render.js [başlangıçSn bitişSn]  (aralık verilirse sadece o kısım)
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const path = require('path');
const fs = require('fs');

(async () => {
  const here = __dirname;
  fs.mkdirSync(path.join(here, 'build'), { recursive: true });
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 1 });
  await page.goto('file://' + path.join(here, 'sahne.html') + '?render=1');
  await page.waitForFunction(() => window.ready === true);
  const fps = 30;
  const total = await page.evaluate(() => window.TL.total);
  const a = process.argv[2] ? parseFloat(process.argv[2]) : 0;
  const b = process.argv[3] ? parseFloat(process.argv[3]) : total;
  const out = path.join(here, 'build', 'goruntu.mp4');
  const ff = spawn('ffmpeg', ['-y', '-v', 'error', '-f', 'image2pipe', '-framerate', String(fps), '-c:v', 'mjpeg', '-i', '-',
    '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out],
    { stdio: ['pipe', 'inherit', 'inherit'] });
  const n0 = Math.round(a * fps), n1 = Math.round(b * fps);
  for (let i = n0; i < n1; i++) {
    await page.evaluate((t) => window.render(t), i / fps);
    const buf = await page.screenshot({ type: 'jpeg', quality: 92 });
    if (!ff.stdin.write(buf)) await new Promise((r) => ff.stdin.once('drain', r));
    if (i % 150 === 0) console.log(`kare ${i}/${n1}`);
  }
  ff.stdin.end();
  await new Promise((r) => ff.on('close', r));
  await browser.close();
})();
