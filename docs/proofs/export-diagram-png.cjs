// Export the diagram SVG to PNG through an <img> tag (the SVG alone stalls the screenshot). Requires Node, Playwright and Edge; run node docs/proofs/export-diagram-png.cjs from the repo root. Output: docs/diagrams/spec-to-evidence.png
const path = require('path');
const fs = require('fs');
const { pathToFileURL } = require('url');
const { chromium } = require(path.join(process.env.APPDATA, 'npm/node_modules/@playwright/cli/node_modules/playwright'));
(async () => {
  const browser = await chromium.launch({ channel: 'msedge', headless: true });
  try {
    const page = await browser.newPage({ viewport: { width: 1366, height: 900 }, deviceScaleFactor: 2 });
    const svgUrl = pathToFileURL(path.resolve('docs/diagrams/spec-to-evidence.svg')).href;
    const wrapper = path.resolve('docs/diagrams/_wrap.html');
    fs.writeFileSync(wrapper, `<body style="margin:0;background:#fff"><img src="${svgUrl}" style="width:1366px;display:block"></body>`);
    await page.goto(pathToFileURL(wrapper).href);
    await page.waitForTimeout(1500);
    await page.screenshot({ path: 'docs/diagrams/spec-to-evidence.png', fullPage: true, animations: 'disabled', timeout: 60000 });
    fs.unlinkSync(wrapper);
  } finally { await browser.close(); }
})().catch(e => { console.error(e); process.exitCode = 1; });
