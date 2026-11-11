// Normal headless browsing of a public Springer article page; saves rendered HTML + extracted text.
// Usage: node springer_fetch.js <url> <outdir>
const { chromium } = require('playwright');
const fs = require('fs');

(async () => {
  const [url, outdir] = process.argv.slice(2);
  const browser = await chromium.launch({ headless: true });
  const context = await browser.newContext({ locale: 'en-US' });
  const page = await context.newPage();
  let status = null;
  page.on('response', (r) => { if (r.url().startsWith(url.split('?')[0]) && r.request().resourceType() === 'document') status = r.status(); });
  try {
    await page.goto(url, { waitUntil: 'domcontentloaded', timeout: 60000 });
    await page.waitForTimeout(8000);
    try { await page.waitForSelector('#Abs1-content, section[data-title="Abstract"], .c-article-section__content', { timeout: 20000 }); } catch (e) {}
    const title = await page.title();
    const html = await page.content();
    fs.writeFileSync(`${outdir}/page.html`, html);
    const data = await page.evaluate(() => {
      const q = (s) => Array.from(document.querySelectorAll(s));
      const txt = (el) => (el ? el.innerText.trim() : null);
      return {
        abstract: txt(document.querySelector('#Abs1-content')) || txt(document.querySelector('section[data-title="Abstract"]')),
        sections: q('section[data-title]').map((s) => ({ title: s.getAttribute('data-title'), text: s.innerText.trim().slice(0, 4000) })),
        figures: q('figure').map((f) => ({ caption: txt(f.querySelector('figcaption')) || txt(f), img: (f.querySelector('img') || {}).src || null })),
        meta: q('meta[name^="citation_"], meta[name^="dc."], meta[name="description"], meta[property^="og:"]').map((m) => [m.getAttribute('name') || m.getAttribute('property'), m.getAttribute('content')]),
        accessBox: txt(document.querySelector('.c-article-access-provider, [data-test="access-panel"], .c-nature-box')),
        bodyStart: document.body.innerText.slice(0, 3000),
      };
    });
    fs.writeFileSync(`${outdir}/extract.json`, JSON.stringify({ url, finalUrl: page.url(), status, title, ...data }, null, 2));
    console.log(JSON.stringify({ finalUrl: page.url(), status, title, abstractLen: (data.abstract || '').length, nSections: data.sections.length, nFigures: data.figures.length }));
  } catch (e) {
    console.log('ERROR', e.message);
  } finally {
    await browser.close();
  }
})();
