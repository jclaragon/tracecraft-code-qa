const { chromium } = require('playwright');
const fs = require('node:fs'),
  path = require('node:path'),
  { pathToFileURL } = require('node:url');
(async () => {
  const browser = await chromium.launch({ headless: true, channel: 'chrome' });
  try {
    const c = await browser.newContext({
      offline: true,
      serviceWorkers: 'block',
      permissions: [],
      viewport: { width: 870, height: 360 },
    });
    const page = await c.newPage(),
      errs = [],
      outside = [];
    page.setDefaultTimeout(3000);
    page.on('pageerror', (e) => {
      errs.push(e.message);
      console.error(e.message.slice(0, 250));
    });
    page.on('request', (r) => {
      if (!r.url().startsWith('file:')) outside.push(r.url().split(':')[0]);
    });
    const runs = [];
    const controlled = process.argv.includes('--controlled');
    const fixed = process.argv.includes('--corrected');
    const name = (controlled ? 'controlled' : 'observed') + (fixed ? '-fixed' : '');
    const cases = [
      ['google.com', 'Backspace', 0.5, 'double'],
      ['google.com', 'Delete', 0.78, 'double'],
      ['hello world', 'Delete', 0.22, 'double'],
      ['google.com', 'Backspace', 0.25, 'all'],
      ['hello world', 'Backspace', 0.75, 'double'],
      ['test google.com', 'Backspace', 0.81, 'double'],
      ['google.com', 'Backspace', 0.46, 'triple'],
      ['google.com', 'Backspace', 0.45, 'drag'],
    ];
    if (controlled)
      for (const text of ['google.com', 'hello world', 'planets', 'tea', '*hello*', 'https://example.org']) {
        for (const method of ['double', 'triple', 'held', 'immediate', 'drag']) {
          for (const key of ['Backspace', 'Delete']) {
            if (!cases.some((a) => a[0] === text && a[1] === key && a[3] === method))
              cases.push([text, key, 0.31, method]);
          }
        }
      }
    for (const [text, key, offset, method] of cases) {
      await page.goto(
        pathToFileURL(path.resolve(fixed ? 'out/fixed.html' : 'out/app.html')).href +
          '?run=' +
          runs.length +
          (controlled ? '#controlled' : ''),
      );
      const box = page.getByRole('textbox');
      await box.click();
      await page.keyboard.type(text, { delay: 5 });
      await page.waitForTimeout(30);
      const initial = await page.evaluate(() => {
        const el = document.querySelector('[role=textbox]');
        const range = document.createRange();
        const nodes = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
        const start = nodes.nextNode();
        let end = start;
        while (nodes.nextNode()) end = nodes.currentNode;
        range.setStart(start, 0);
        range.setEnd(end, end.length);
        const rect = range.getBoundingClientRect();
        window.events.length = 0;
        return {
          state: window.snap('initial'),
          html: el.innerHTML.slice(0, 800),
          x: rect.left,
          y: rect.top + rect.height / 2,
          width: rect.width,
        };
      });
      if (initial.state.dom !== text || initial.state.value !== text)
        throw Error('Contaminated start: ' + method + ' ' + runs.length);
      const { x, y, width } = initial;
      if (method === 'all') await page.keyboard.press('ControlOrMeta+a');
      else if (method === 'drag') {
        await page.mouse.move(x + 1, y);
        await page.mouse.down();
        await page.mouse.move(x + width + 5, y, { steps: 10 });
        await page.mouse.up();
      } else if (method === 'held') {
        await page.mouse.move(x + offset * width, y);
        await page.mouse.down({ clickCount: 1 });
        await page.mouse.up({ clickCount: 1 });
        await page.mouse.down({ clickCount: 2 });
        await page.mouse.up({ clickCount: 2 });
        await page.mouse.down({ clickCount: 3 });
      } else
        await page.mouse.click(x + offset * width, y, {
          clickCount: method === 'double' ? 2 : 3,
          delay: method === 'immediate' ? 0 : 14,
        });
      if (method !== 'immediate') await page.waitForTimeout(38);
      const atCopy = await page.evaluate(() => {
        const transfer = new DataTransfer();
        const event = new ClipboardEvent('copy', {
          bubbles: true,
          cancelable: true,
          clipboardData: transfer,
        });
        document.querySelector('[role=textbox]').dispatchEvent(event);
        return window.snap('copied', { copy: transfer.getData('text/plain') });
      });
      await page.keyboard.press(key);
      if (method === 'held') await page.mouse.up({ clickCount: 3 });
      await page.waitForTimeout(35);
      const result = await page.evaluate(() => ({
        after: window.snap('finish'),
        events: window.events,
        model: document.querySelector('#outcome').textContent,
      }));
      runs.push({ text, key, offset, method, initial, atCopy, ...result });
      if (result.model.length > text.length || atCopy.native !== atCopy.copy)
        console.log(
          JSON.stringify([text, key, method, atCopy.native, atCopy.cached, atCopy.copy, result.model]),
        );
    }
    console.log(name, runs.length, errs.length, outside.length);
    fs.writeFileSync(
      name + '.json',
      JSON.stringify({ browser: browser.version(), outside, errs, runs }, null, 2) + '\n',
    );
    if (errs.length || outside.length) process.exitCode = 1;
  } finally {
    await browser.close();
  }
})().catch((e) => {
  console.error(e.message.slice(0, 450));
  process.exitCode = 1;
});
