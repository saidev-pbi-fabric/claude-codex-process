// Check the local page. Requires Node, Playwright and Edge; run node docs/proofs/check-page.cjs. Saves a PNG and width measurement.
const path = require('path');
const fs = require('fs');
const { pathToFileURL } = require('url');
const { chromium } = require(path.join(process.env.APPDATA, 'npm/node_modules/@playwright/cli/node_modules/playwright'));
(async () => {
  const browser = await chromium.launch({ channel: 'msedge', headless: true });
  try {
    const page = await browser.newPage({ viewport: { width: 1366, height: 900 }, deviceScaleFactor: 1 });
    await page.goto(pathToFileURL(path.resolve('docs/how-we-work.html')).href);
    const result = await page.evaluate(() => ({ innerWidth: window.innerWidth, scrollWidth: document.documentElement.scrollWidth }));
    await page.screenshot({ path: 'docs/proofs/how-we-work-1366.png', fullPage: true });
    fs.writeFileSync('evidence/04-page-check.txt', `Edge Playwright, viewport width 1366\ninnerWidth: ${result.innerWidth}\nscrollWidth: ${result.scrollWidth}\n${result.scrollWidth <= result.innerWidth ? 'PASS' : 'FAIL'}: no page-level horizontal scroll\n`);
    console.log(result);
  } finally { await browser.close(); }
})().catch(error => { console.error(error); process.exitCode = 1; });
