import test, { before, after } from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import http from 'node:http';
import { fileURLToPath } from 'node:url';
import { spawnSync } from 'node:child_process';
import { JSDOM } from 'jsdom';
import { chromium } from 'playwright';
import { installedBrowser } from '../scripts/preview.mjs';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const DIST = path.join(ROOT, 'dist');
let server, browser, base, catalog;
const files = dir => fs.readdirSync(dir, { withFileTypes: true }).flatMap(entry => entry.isDirectory() ? files(path.join(dir, entry.name)) : [path.join(dir, entry.name)]);

before(async () => {
  const result = spawnSync('python3', ['scripts/build_site.py'], { cwd: ROOT, encoding: 'utf8' });
  assert.equal(result.status, 0, result.stdout + result.stderr);
  catalog = JSON.parse(fs.readFileSync(path.join(DIST, 'catalog.json')));
  server = http.createServer((req, res) => {
    const rel = decodeURIComponent(new URL(req.url, 'http://localhost').pathname);
    const target = path.resolve(DIST, '.' + (rel === '/' ? '/index.html' : rel));
    if (!target.startsWith(DIST + path.sep) || !fs.existsSync(target) || !fs.statSync(target).isFile()) { res.writeHead(404).end(); return; }
    const mime = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.png': 'image/png', '.svg': 'image/svg+xml' };
    res.setHeader('Content-Type', mime[path.extname(target)] || 'application/octet-stream');
    fs.createReadStream(target).pipe(res);
  });
  await new Promise(resolve => server.listen(0, '127.0.0.1', resolve));
  base = 'http://127.0.0.1:' + server.address().port;
  browser = await chromium.launch({ headless: true, executablePath: installedBrowser(chromium.executablePath()) });
});
after(async () => { await browser?.close(); await new Promise(resolve => server ? server.close(resolve) : resolve()); });

test('public site exports the full catalog with resolvable links and no private files', () => {
  assert.deepEqual(['themes', 'styles', 'decorations'].map(kind => catalog.filter(item => item.kind === kind).length), [100, 24, 28]);
  for (const item of catalog) {
    for (const value of [item.preview, ...Object.values(item.screenshots)]) assert.ok(fs.existsSync(path.join(DIST, value)), value);
    assert.ok(item.source.startsWith('https://github.com/wxxcl0825/WeChat-MP-Layout/blob/main/'));
    assert.equal('user_approved' in item, false);
  }
  const tracked = new Set(spawnSync('git', ['ls-files'], { cwd: ROOT, encoding: 'utf8' }).stdout.split('\n'));
  for (const file of files(DIST)) {
    const rel = path.relative(DIST, file).split(path.sep).join('/');
    assert.ok(!/(^|\/)(workspace|local|output|node_modules|\.git|\.env|\.vercel)(\/|$)/.test(rel), rel);
    if (rel.startsWith('assets/')) assert.ok(tracked.has(rel), rel);
    if (!rel.endsWith('.html')) continue;
    const dom = new JSDOM(fs.readFileSync(file, 'utf8'));
    for (const element of dom.window.document.querySelectorAll('[href],[src]')) {
      const value = element.getAttribute('href') ?? element.getAttribute('src');
      const url = new URL(value, base + '/' + rel);
      if (url.origin !== base || !url.pathname) continue;
      const target = path.join(DIST, decodeURIComponent(url.pathname));
      assert.ok(fs.existsSync(target), rel + ' → ' + value);
    }
    dom.window.close();
  }
});

test('visitors can filter, reset, browse all cases, and choose all three preview widths', async () => {
  const context = await browser.newContext({ viewport: { width: 1440, height: 1000 }, permissions: ['clipboard-read', 'clipboard-write'] });
  const page = await context.newPage(), errors = [];
  page.on('pageerror', error => errors.push(error.message));
  page.on('response', response => { if (response.status() >= 400) errors.push(response.url()); });
  await page.goto(base + '/#themes');
  await page.waitForFunction(() => document.querySelector('#result-count').textContent === '100 个主题方向');
  await page.locator('#category').selectOption('节气');
  assert.equal(await page.locator('#result-count').textContent(), '24 个主题方向');
  await page.locator('#color').selectOption('蓝色');
  assert.ok(Number((await page.locator('#result-count').textContent()).split(' ')[0]) > 0);
  await page.locator('#query').fill('zz-no-such-design');
  assert.equal(await page.locator('#empty').isVisible(), true);
  await page.locator('#empty-reset').click();
  assert.equal(await page.locator('#result-count').textContent(), '100 个主题方向');
  await page.locator('#styles').click();
  assert.equal(await page.locator('#result-count').textContent(), '24 个构图风格');
  await page.locator('#more').click();
  assert.equal(await page.locator('.case').count(), 24);
  await page.locator('.case-preview').first().click();
  for (const width of [320, 390, 430]) {
    await page.locator(`[data-width="${width}"]`).click();
    assert.ok((await page.locator('#detail-image').getAttribute('src')).endsWith(`preview-${width}.png`));
    assert.equal(Math.round((await page.locator('.preview-canvas').boundingBox()).width), width);
  }
  await page.locator('#copy-prompt').click();
  assert.match(await page.evaluate(() => navigator.clipboard.readText()), /botanical-observation/);
  await page.keyboard.press('Escape');
  assert.equal(await page.locator('#detail').isVisible(), false);
  await page.goto(base + '/#decorations');
  await page.waitForFunction(() => document.querySelector('#result-count').textContent === '28 个标题装饰');
  await page.locator('.case-preview').first().click();
  await page.frameLocator('#detail-frame').locator('footer').waitFor();
  assert.equal(await page.frameLocator('#detail-frame').locator('.example').count(), 3);
  await page.keyboard.press('Escape');
  for (const width of [320, 390, 430]) {
    await page.setViewportSize({ width, height: 900 });
    assert.equal(await page.evaluate(() => document.documentElement.scrollWidth > innerWidth + 1), false, String(width));
  }
  assert.deepEqual(errors, []);
  await context.close();
});

test('all 28 decorations retain complete short, long and section titles at phone widths', async () => {
  const page = await browser.newPage();
  for (const item of catalog.filter(item => item.kind === 'decorations')) {
    await page.goto(base + item.preview);
    for (const width of [320, 390, 430]) {
      await page.setViewportSize({ width, height: 1000 });
      assert.equal(await page.evaluate(() => document.documentElement.scrollWidth > innerWidth + 1), false, item.id + ':' + width);
      assert.equal(await page.locator('.example').count(), 3);
      assert.match(await page.locator('main').textContent(), /在四季变化与日常细节中，留住值得认真阅读的每一段故事/);
    }
  }
  await page.close();
});
