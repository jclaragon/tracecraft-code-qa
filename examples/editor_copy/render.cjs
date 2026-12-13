'use strict';
const fs = require('node:fs');
const path = require('node:path');
const { pathToFileURL } = require('node:url');
const { chromium } = require('playwright');
const data = JSON.parse(fs.readFileSync('report.json', 'utf8'));
const { summary: s, results: rows } = data;
const escape = (value) =>
  String(value).replaceAll('&', '&amp;').replaceAll('<', '&lt;').replaceAll('>', '&gt;');
const failures = rows.filter((r) => r.selected !== r.copy_before);
const examples = Array.from(new Map(failures.map((r) => [r.input, r])).values());
const documentText = `<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Editor copy test • TraceCraft</title>
<style>
*{box-sizing:border-box}body{font:18px/1.5 -apple-system,BlinkMacSystemFont,system-ui,sans-serif;background:#f1f4ef;color:#122e2c;margin:0}
main{max-width:1120px;margin:auto;padding:48px 54px}header,footer{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap}
header{font-weight:600;font-size:18px}header span:first-child{font-weight:750;letter-spacing:-.5px}header span:last-child,footer{font-family:ui-monospace,monospace;font-size:14px}
h1{font-size:clamp(29px,4vw,50px);line-height:1.1;letter-spacing:-.045em;margin:35px 0 14px}p{max-width:800px;color:#3f5551;margin:0 0 28px}
.results{border:1px solid #c8d4ce;background:#fff;border-radius:12px;overflow:hidden}
table{border-collapse:collapse;width:100%;text-align:left}td,th{padding:14px 24px;border-bottom:1px solid #e0e8e3}
th{font-size:15px;color:#4f615d;font-weight:600}td{font:18px/1.45 ui-monospace,monospace}tr:last-child td{border-bottom:none}
td:nth-child(1) mark{background:#dfeafc;color:#18385e;padding:1px 2px}
td:nth-child(2){color:#a34224}td:nth-child(3){color:#00674f}
.bar{background:#103f36;color:white;display:flex;flex-wrap:wrap;gap:12px 34px;padding:24px}
.bar div{min-width:123px;flex:1}.bar b{display:block;color:#ceee9d;font-size:32px;line-height:1.2}.bar span{font-size:16px}
footer{margin-top:24px;color:#4d615c}
@media(max-width:750px){main{padding:22px 15px}td,th{padding:11px 8px;font-size:13px;overflow-wrap:anywhere}td{max-width:28vw}.bar{gap:14px;padding:16px}.bar b{font-size:24px}.bar span,footer{font-size:13px}p{font-size:16px}}
</style><main>
<header><span>TraceCraft &nbsp;/&nbsp; Browser QA</span><span>Chrome ${escape(s.browser)}</span></header>
<h1>Did the editor copy the whole selection?</h1>
<p>On the third click, the browser selected the full line while the mouse button was still down. The original handler copied the previous selection. The fix checked the live range first.</p>
<div class="results">
<div class="bar"><div><b>${s.comparison_pairs}</b><span>Paired tests</span></div><div><b>${s.copy_mismatches_before}</b><span>Copy errors before</span></div><div><b>${s.copy_mismatches_after}</b><span>Copy errors after</span></div><div><b>${s.delete_results_changed}</b><span>Changed delete results</span></div></div>
<table><thead><tr><th>Browser selection</th><th>Original copy</th><th>Corrected copy</th></tr></thead><tbody>${examples.map((r) => `<tr><td><mark>${escape(r.selected)}</mark></td><td>${escape(r.copy_before)}</td><td>${escape(r.copy_after)}</td></tr>`).join('')}</tbody></table>
</div><footer><span>Each row ran once with Delete and once with Backspace.</span><span>Local component · Simulated copy event</span></footer>
</main></html>`;
fs.writeFileSync('out/report.html', documentText);
(async () => {
  const browser = await chromium.launch({ channel: 'chrome', headless: true });
  try {
    const page = await browser.newPage({
      offline: true,
      serviceWorkers: 'block',
      viewport: { width: 1120, height: 520 },
    });
    await page.goto(pathToFileURL(path.resolve('out/report.html')).href);
    for (const width of [375, 1120]) {
      await page.setViewportSize({ width, height: 520 });
      if (await page.evaluate(() => document.documentElement.scrollWidth > innerWidth))
        throw Error('Report overflows');
      if ((await page.locator('tbody tr').count()) !== examples.length) throw Error('Row count differs');
    }
    const height = Math.ceil(await page.locator('main').evaluate((n) => n.getBoundingClientRect().height));
    await page.setViewportSize({ width: 1120, height });
    await page.evaluate(async () => {
      await document.fonts.ready;
      await new Promise((resolve) => requestAnimationFrame(() => requestAnimationFrame(resolve)));
      if (document.documentElement.scrollHeight > innerHeight) throw Error('Viewport too short');
    });
    await page.screenshot({ path: 'copy-check.png', fullPage: false });
  } finally {
    await browser.close();
  }
})().catch((e) => {
  console.error(e.message);
  process.exitCode = 1;
});
