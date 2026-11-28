import test, { before, after } from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { spawnSync } from 'node:child_process';
import { JSDOM } from 'jsdom';
import { chromium } from 'playwright';
import { installedBrowser } from '../scripts/preview.mjs';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const TEMP = fs.mkdtempSync(path.join(os.tmpdir(), 'wechat-gallery-test-'));
const INPUT = path.join(ROOT, 'assets/examples/image-gallery.html');
const OUTPUT = path.join(TEMP, 'article.html');
// Width constraints in the pinned official checker, not a WeChat clipboard emulator.
const EDITOR_CSS = '#wechat-article *{max-width:100% !important;box-sizing:border-box !important;-webkit-box-sizing:border-box !important;word-wrap:break-word !important;}';
let browser;

before(async () => {
  const result = spawnSync(process.execPath, [path.join(ROOT, 'scripts/wechat.mjs'), 'render', INPUT, '--engine', 'html', '--out', OUTPUT], { encoding: 'utf8', timeout: 60000 });
  assert.equal(result.status, 0, result.stdout + result.stderr);
  browser = await chromium.launch({ headless: true, executablePath: installedBrowser(chromium.executablePath()) });
});
after(async () => {
  await browser?.close();
  fs.rmSync(TEMP, { recursive: true, force: true });
});

test('HTML export packages independent PNGs without rasterizing text or claiming WeChat verification', () => {
  const source = new JSDOM(fs.readFileSync(INPUT, 'utf8')).window.document;
  const output = new JSDOM(fs.readFileSync(OUTPUT, 'utf8')).window.document;
  const images = [...output.querySelectorAll('img')];
  assert.equal(images.length, 3);
  assert.equal(output.querySelectorAll('svg image,script').length, 0);
  assert.equal(output.querySelector('[data-gallery-example]').textContent, source.querySelector('[data-gallery-example]').textContent);
  assert.equal(output.querySelector('[data-gallery-example]').hasAttribute('data-ignore-width'), false);
  images.forEach((img, i) => {
    const original = source.querySelectorAll('img')[i];
    assert.deepEqual(fs.readFileSync(path.resolve(TEMP, img.getAttribute('src'))), fs.readFileSync(path.resolve(path.dirname(INPUT), original.getAttribute('src'))));
  });
  assert.equal(JSON.parse(fs.readFileSync(path.join(TEMP, 'article.report.json'))).wechat_verified, false);
});

test('gallery stays equal-height, uncropped and reachable; band stays full-width under editor constraints', async () => {
  const page = await browser.newPage({ viewport: { width: 390, height: 900 } });
  try {
    await page.goto(pathToFileURL(path.join(TEMP, 'article.preview.html')).href);
    await page.evaluate(() => Promise.all([...document.images].map(i => i.decode())));
    const normal = new Map();
    for (const constrained of [false, true]) {
      if (constrained) await page.addStyleTag({ content: EDITOR_CSS });
      for (const width of [320, 375, 390, 430, 585, 677]) {
        await page.setViewportSize({ width, height: 900 });
        const geometry = await page.evaluate(() => {
          const rect = e => e.getBoundingClientRect();
          const root = rect(document.querySelector('[data-gallery-example]'));
          const band = rect(document.querySelector('[data-full-width-band]'));
          const g = document.querySelector('[data-gallery-scroll]');
          const box = rect(g);
          const images = [...g.querySelectorAll('img')];
          const sizes = images.map(img => ({ width: rect(img).width, height: rect(img).height, ratio: img.naturalWidth / img.naturalHeight, dataW: Number(img.dataset.w), naturalWidth: img.naturalWidth, dataRatio: Number(img.dataset.ratio) }));
          const reachable = images.map(img => {
            g.scrollTo({ left: 0, behavior: 'instant' });
            g.scrollTo({ left: rect(img).left - box.left, behavior: 'instant' });
            return rect(img).left >= box.left - 1 && rect(img).right <= box.right + 1;
          });
          g.scrollTo({ left: 0, behavior: 'instant' });
          return { sizes, reachable, clientWidth: g.clientWidth, scrollWidth: g.scrollWidth, leftGap: band.left - root.left, rightGap: root.right - band.right, galleryLeftGap: box.left - root.left, galleryRightGap: root.right - box.right, overflow: document.documentElement.scrollWidth > innerWidth + 1 };
        });
        const label = JSON.stringify({ width, constrained, geometry });
        assert.equal(geometry.overflow, false, label);
        assert.ok(geometry.scrollWidth > geometry.clientWidth, label);
        assert.ok(geometry.reachable.every(Boolean), label);
        assert.ok(Math.abs(geometry.leftGap) < .5 && Math.abs(geometry.rightGap) < .5, label);
        assert.ok(Math.abs(geometry.galleryLeftGap - 24) < .5 && Math.abs(geometry.galleryRightGap - 24) < .5, label);
        const heights = geometry.sizes.map(i => i.height);
        assert.ok(Math.max(...heights) - Math.min(...heights) < .1, label);
        for (const image of geometry.sizes) {
          assert.ok(image.width > 0 && image.height > 0 && Math.abs(image.width / image.height - image.ratio) < .001, label);
          assert.equal(image.dataW, image.naturalWidth);
          assert.ok(Math.abs(image.dataRatio - 1 / image.ratio) < .00001);
        }
        if (constrained) assert.deepEqual(geometry, normal.get(width), label);
        else normal.set(width, geometry);
      }
    }
  } finally { await page.close(); }
});

test('real horizontal wheel and touch input move the gallery without moving the page horizontally', async () => {
  const page = await browser.newPage({ viewport: { width: 390, height: 900 }, hasTouch: true, isMobile: true });
  try {
    await page.goto(pathToFileURL(path.join(TEMP, 'article.preview.html')).href);
    await page.addStyleTag({ content: EDITOR_CSS });
    const gallery = page.locator('[data-gallery-scroll]');
    const box = await gallery.boundingBox();
    await page.mouse.move(box.x + box.width / 2, box.y + 50);
    await page.mouse.wheel(250, 0);
    await page.waitForFunction(() => document.querySelector('[data-gallery-scroll]').scrollLeft > 30);
    // Finish inertia/snap, then verify the reset before testing a second gesture.
    await page.waitForTimeout(1000);
    await gallery.evaluate(g => g.scrollTo({ left: 0, behavior: 'instant' }));
    await page.waitForTimeout(100);
    assert.ok(await gallery.evaluate(g => g.scrollLeft <= 1));
    const cdp = await page.context().newCDPSession(page);
    const x = box.x + box.width - 24, y = box.y + 70;
    await cdp.send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [{ x, y }] });
    for (let i = 1; i <= 12; i++) {
      await cdp.send('Input.dispatchTouchEvent', { type: 'touchMove', touchPoints: [{ x: x - i * 17, y }] });
      await page.waitForTimeout(20);
    }
    await cdp.send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] });
    await page.waitForFunction(() => document.querySelector('[data-gallery-scroll]').scrollLeft > 30);
    await page.waitForTimeout(1000);
    assert.equal(await page.evaluate(() => window.scrollX), 0);
    await gallery.evaluate(g => g.scrollTo({ left: 0, behavior: 'instant' }));
    await page.waitForTimeout(100);
    assert.ok(await gallery.evaluate(g => g.scrollLeft <= 1));
    await cdp.detach();
  } finally { await page.close(); }
});

test('negative controls reproduce a collapsed SVG strip and a 48px band gap under the same constraints', async () => {
  const page = await browser.newPage({ viewport: { width: 390, height: 700 } });
  try {
    await page.setContent('<body style="margin:0"><main id="wechat-article"><section style="padding:24px"><section id="bad-band" style="margin:0 -24px;background:#345;height:60px"></section></section><section id="bad-gallery" style="width:100%;overflow-x:auto"><svg viewBox="0 0 900 200" style="display:block;width:230%;max-width:none;height:auto"><rect width="900" height="200" fill="#abc"/></svg></section></main></body>');
    const measure = () => page.evaluate(() => {
      const g = document.querySelector('#bad-gallery');
      return { scrollable: g.scrollWidth > g.clientWidth, bandGap: innerWidth - document.querySelector('#bad-band').getBoundingClientRect().right };
    });
    assert.deepEqual(await measure(), { scrollable: true, bandGap: 0 });
    await page.addStyleTag({ content: EDITOR_CSS });
    assert.deepEqual(await measure(), { scrollable: false, bandGap: 48 });
  } finally { await page.close(); }
});
