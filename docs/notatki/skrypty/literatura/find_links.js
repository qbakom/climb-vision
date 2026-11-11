// Render public pages and report text/links around a keyword. Usage: node find_links.js <keyword> <url1> [url2...]
const { chromium } = require('playwright');
(async () => {
  const [kw, ...urls] = process.argv.slice(2);
  const browser = await chromium.launch({ headless: true });
  const page = await (await browser.newContext()).newPage();
  for (const url of urls) {
    try {
      await page.goto(url, { waitUntil: 'networkidle', timeout: 45000 });
      await page.waitForTimeout(3000);
      const res = await page.evaluate((kw) => {
        const body = document.body.innerText;
        const idx = body.toLowerCase().indexOf(kw.toLowerCase());
        const links = Array.from(document.querySelectorAll('a')).filter((a) => {
          let el = a; for (let k = 0; k < 4 && el; k++) { if ((el.innerText || '').toLowerCase().includes(kw.toLowerCase())) return true; el = el.parentElement; }
          return false;
        }).map((a) => [a.innerText.trim().slice(0, 60), a.href]);
        return { found: idx >= 0, context: idx >= 0 ? body.slice(Math.max(0, idx - 300), idx + 700) : body.slice(0, 600), links: links.slice(0, 30) };
      }, kw);
      console.log(JSON.stringify({ url, ...res }, null, 1));
    } catch (e) { console.log(JSON.stringify({ url, error: e.message })); }
  }
  await browser.close();
})();
