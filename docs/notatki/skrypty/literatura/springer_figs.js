// Visit the public figure pages of a Springer article (normal browsing) and save caption + image.
// Usage: node springer_figs.js <articleUrl> <n> <outdir>
const { chromium } = require('playwright');
const fs = require('fs');

(async () => {
  const [base, nStr, outdir] = process.argv.slice(2);
  const n = parseInt(nStr, 10);
  const browser = await chromium.launch({ headless: true });
  const context = await browser.newContext({ locale: 'en-US' });
  const page = await context.newPage();
  const out = [];
  for (let i = 1; i <= n; i++) {
    const url = `${base}/figures/${i}`;
    try {
      const resp = await page.goto(url, { waitUntil: 'domcontentloaded', timeout: 60000 });
      await page.waitForTimeout(4000);
      const info = await page.evaluate(() => {
        const fig = document.querySelector('figure') || document.body;
        const cap = document.querySelector('figcaption, .c-article-figure-description, [data-test="figure-caption-text"]');
        const imgs = Array.from(document.querySelectorAll('img')).map((im) => im.src).filter((s) => s.includes('MediaObjects'));
        return { caption: cap ? cap.innerText.trim() : null, imgs, text: document.body.innerText.slice(0, 1500) };
      });
      let saved = null;
      if (info.imgs.length) {
        const r = await page.request.get(info.imgs[0]);
        if (r.ok()) {
          saved = `${outdir}/fig${i}.png`;
          fs.writeFileSync(saved, await r.body());
        }
      }
      out.push({ i, url, status: resp ? resp.status() : null, caption: info.caption, imgs: info.imgs, saved, textStart: info.text });
      await page.waitForTimeout(2000);
    } catch (e) {
      out.push({ i, url, error: e.message });
    }
  }
  fs.writeFileSync(`${outdir}/figures.json`, JSON.stringify(out, null, 2));
  console.log(JSON.stringify(out.map((o) => ({ i: o.i, status: o.status, caption: o.caption, saved: o.saved, error: o.error })), null, 1));
  await browser.close();
})();
