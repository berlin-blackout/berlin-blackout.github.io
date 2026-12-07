// Makes the custom print (area map + emergency sheet) the way the website does, in headless Chrome.
// Used by tools/sheet_editor.py.  node tools/print_with_map.js BASE_URL OUT.pdf POSTCODE LANG
// Needs puppeteer-core (NODE_PATH pointing at a node_modules that has it) and Google Chrome.
const puppeteer = require('puppeteer-core');
const wait = ms => new Promise(r => setTimeout(r, ms));
const [, , base, out, code, lang] = process.argv;
(async () => {
  const browser = await puppeteer.launch({ executablePath: '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', headless: 'new' });
  const page = await browser.newPage();
  await page.setViewport({ width: 1100, height: 850 });
  await page.goto(base + '/berlin/berlin_emergency_map.html?lang=' + lang + '&print=1&pdf=0&x=' + Date.now(), { waitUntil: 'load' });
  await page.waitForSelector('#plz', { visible: true, timeout: 20000 });
  await page.type('#plz', code);
  await page.click('button.cont');
  await page.waitForSelector('#frame .go:not([disabled])', { visible: true, timeout: 20000 });
  await wait(1500);
  await page.evaluate(() => { window.print = () => {}; });
  await page.click('#frame .go');
  await wait(3500);
  await page.emulateMediaType('print');
  await page.pdf({ path: out, preferCSSPageSize: true, printBackground: true });
  await browser.close();
})().catch(e => { console.error(String(e)); process.exit(1); });
