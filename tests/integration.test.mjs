import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import { fileURLToPath } from 'node:url';
import { spawnSync } from 'node:child_process';
import { JSDOM } from 'jsdom';
import { PNG } from 'pngjs';
import { chromium } from 'playwright';
import { installedBrowser } from '../scripts/preview.mjs';
import { mergeProfiles } from '../scripts/brand.mjs';
import { flattenDecorations } from '../scripts/flatten-decorations.mjs';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const CLI = path.join(ROOT, 'scripts/wechat.mjs');
const EXAMPLES = path.join(ROOT, 'assets/examples');
const TEMP = fs.mkdtempSync(path.join(os.tmpdir(), 'wechat-integration-test-'));
process.on('exit', () => fs.rmSync(TEMP, { recursive: true, force: true }));
function run(args) {
  return spawnSync(process.execPath, [CLI, ...args], { cwd: ROOT, encoding: 'utf8', timeout: 60000 });
}
function render(input, name, extra = []) {
  const output = path.join(TEMP, `${name}.html`);
  const result = run(['render', input, '--out', output, ...extra]);
  assert.equal(result.status, 0, result.stderr);
  return { output, html: fs.readFileSync(output, 'utf8'), report: JSON.parse(fs.readFileSync(output.replace('.html', '.report.json'), 'utf8')) };
}

test('series may vary permitted tokens, but cannot override publisher locks or another publisher', () => {
  const base = { id: 'a', kind: 'publisher', status: 'approved', tokens: { bodyFontSize: 15, primaryColor: '#223344' }, lockedTokens: ['bodyFontSize'] };
  const series = { id: 's', kind: 'series', publisher: 'a', status: 'approved', tokens: { primaryColor: '#315D55' } };
  assert.equal(mergeProfiles([base, series]).tokens.primaryColor, '#315D55');
  assert.throws(() => mergeProfiles([base, { ...series, tokens: { bodyFontSize: 12 } }]), /locked token/);
  assert.throws(() => mergeProfiles([base, { ...series, publisher: 'other' }]), /requires publisher/);
});

test('Wenyan renders table/code/math, preserves checked facts and strips frontmatter from body', () => {
  const input = path.join(TEMP, 'technical.md');
  fs.writeFileSync(input, '---\ntitle: Metadata only\n---\n# 技术检查\n\nLayoutCheck，37.5%。\n\n| 指标 | 值 |\n| --- | --- |\n| 示例 | 42 |\n\n```python\nprint(42)\n```\n\n公式 $E=mc^2$。\n');
  const { html } = render(input, 'technical');
  const doc = new JSDOM(html).window.document;
  assert.ok(doc.querySelector('table'));
  assert.ok(doc.querySelector('pre code'));
  assert.ok(doc.querySelector('svg'));
  assert.ok(doc.body.textContent.includes('LayoutCheck，37.5%。'));
  assert.ok(!doc.body.textContent.includes('Metadata only'));
  assert.ok(!doc.body.textContent.includes('$E=mc^2$'));
});

test('article images are packaged relative to output and approved words remain present', () => {
  const { output, html, report } = render(path.join(EXAMPLES, 'article.md'), 'assets', ['--brand', path.join(EXAMPLES, 'profiles/publisher.json'), '--series', path.join(EXAMPLES, 'profiles/series.json')]);
  const doc = new JSDOM(html).window.document;
  const img = doc.querySelector('img');
  assert.ok(img);
  assert.ok(fs.existsSync(path.resolve(path.dirname(output), img.getAttribute('src'))));
  assert.ok(doc.body.textContent.includes('LayoutCheck'));
  assert.ok(doc.body.textContent.includes('37.5%'));
  assert.equal(report.brand.tokens.primaryColor, '#315D55');
  assert.equal(report.wechat_verified, false);
  assert.equal(report.assets.length, 1);
});

test('existing layout-kit receives series tokens without modifying the source specification', () => {
  const input = path.join(EXAMPLES, 'layout.json');
  const before = fs.readFileSync(input, 'utf8');
  const { html, report } = render(input, 'layout', ['--engine', 'layout', '--brand', path.join(EXAMPLES, 'profiles/publisher.json'), '--series', path.join(EXAMPLES, 'profiles/series.json')]);
  assert.ok(html.includes('rgb(49, 93, 85)') || html.includes('#315D55'));
  assert.equal(fs.readFileSync(input, 'utf8'), before);
  assert.equal(report.upstreamReport.wechat_verified, false);
});

test('layout images use local inputs and are copied into the deliverable', () => {
  const input = path.join(TEMP, 'local-layout.json');
  fs.copyFileSync(path.join(EXAMPLES, 'assets/workshop.svg'), path.join(TEMP, 'local.svg'));
  fs.writeFileSync(input, JSON.stringify({ version: '1.0', namespace: 'local', assets: { photo: { url: 'local.svg', alt: '演示图片' } }, body: [{ type: 'image', asset: 'photo', ratio: 2 }] }));
  const { output, html, report } = render(input, 'local-layout', ['--engine', 'layout']);
  const src = new JSDOM(html).window.document.querySelector('img').getAttribute('src');
  assert.ok(fs.existsSync(path.resolve(path.dirname(output), src)));
  assert.equal(report.assets.length, 1);
});

test('missing images and active HTML fail instead of being silently dropped', () => {
  const missing = path.join(TEMP, 'missing.md');
  fs.writeFileSync(missing, '# 图片\n\n![说明](absent.png)\n');
  assert.notEqual(run(['render', missing, '--out', path.join(TEMP, 'missing.html')]).status, 0);
  const active = path.join(TEMP, 'active.html');
  fs.writeFileSync(active, '<section>正文<script>alert(1)</script></section>');
  assert.notEqual(run(['render', active, '--engine', 'html', '--out', path.join(TEMP, 'unsafe.html')]).status, 0);
  fs.writeFileSync(active, '<html><head><style>p{color:red}</style></head><body><p>需要内联样式</p></body></html>');
  assert.notEqual(run(['render', active, '--engine', 'html', '--out', path.join(TEMP, 'lost-style.html')]).status, 0);
});

test('gzh validator is callable and rejects a deliberately invalid fragment', () => {
  assert.equal(run(['validate', path.join(EXAMPLES, 'gzh-component.html'), '--profile', 'gzh']).status, 0);
  const invalid = path.join(TEMP, 'invalid.html');
  fs.writeFileSync(invalid, '<script>invalid</script><div>正文</div>');
  assert.notEqual(run(['validate', invalid, '--profile', 'gzh']).status, 0);
});

test('preview reports broken images and overflow, and strict mode returns failure', () => {
  const input = path.join(TEMP, 'broken-preview.html');
  fs.writeFileSync(input, '<!doctype html><main id="wechat-article"><p>测试</p><img src="missing.png"><section style="width:1600px;height:20px">溢出</section></main>');
  const dir = path.join(TEMP, 'broken-preview');
  const result = run(['preview', input, '--out', dir, '--strict']);
  assert.equal(result.status, 1, result.stderr);
  const report = JSON.parse(fs.readFileSync(path.join(dir, 'preview-report.json'), 'utf8'));
  assert.equal(report.passed, false);
  assert.equal(report.views[0].badImages.length, 1);
  assert.equal(report.views[0].horizontalOverflow, true);
  assert.ok(fs.existsSync(path.resolve(dir, report.views[0].full)));
});

test('long-article slices preserve every pixel below the initial viewport', () => {
  const input = path.join(TEMP, 'long-preview.html');
  fs.writeFileSync(input, '<!doctype html><style>body{margin:0}</style><main id="wechat-article"><section style="height:600px;background:#123456"></section><section style="height:600px;background:#abcdef"></section><section style="height:600px;background:#fedcba"></section></main>');
  const dir = path.join(TEMP, 'long-preview');
  const result = run(['preview', input, '--out', dir, '--strict']);
  assert.equal(result.status, 0, result.stderr);
  const report = JSON.parse(fs.readFileSync(path.join(dir, 'preview-report.json'), 'utf8'));
  const view = report.views[0];
  const full = PNG.sync.read(fs.readFileSync(path.resolve(dir, view.full)));
  assert.equal(full.height, 3600);
  assert.equal(view.slices.length, 3);
  const second = PNG.sync.read(fs.readFileSync(path.resolve(dir, view.slices[1])));
  assert.equal(second.height, 1800);
  assert.deepEqual(second.data, full.data.subarray(1640 * full.width * 4, 3440 * full.width * 4));
  const last = PNG.sync.read(fs.readFileSync(path.resolve(dir, view.slices[2])));
  assert.equal(last.height, 320);
  assert.deepEqual(last.data, full.data.subarray(3280 * full.width * 4));
});

test('ornament conversion preserves editable prose, meaningful SVG, source and local images', async () => {
  const input = path.join(TEMP, 'decorated.html');
  const photo = path.join(TEMP, 'photo.svg');
  fs.copyFileSync(path.join(EXAMPLES, 'assets/workshop.svg'), photo);
  const source = '<section><h2>可编辑标题</h2><p>正文 A &amp; B。</p><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100" aria-hidden="true" style="width:32%;height:auto"><circle cx="50" cy="50" r="30" fill="#345678"/></svg><svg viewBox="0 0 100 20" aria-label="公式"><text x="0" y="15">E=mc²</text></svg><img src="photo.svg" alt="原图"></section>';
  fs.writeFileSync(input, source);
  const output = path.join(TEMP, 'portable', 'article.html');
  const report = await flattenDecorations(input, output);
  const before = new JSDOM(source).window.document;
  const after = new JSDOM(fs.readFileSync(output, 'utf8')).window.document;
  assert.equal(after.body.textContent, before.body.textContent);
  assert.equal(fs.readFileSync(input, 'utf8'), source);
  assert.equal(after.querySelectorAll('svg').length, 1);
  assert.equal(after.querySelector('svg').getAttribute('aria-label'), '公式');
  const decoration = after.querySelector('img[aria-hidden="true"]');
  assert.equal(decoration.getAttribute('style'), 'width:32%;height:auto');
  const png = PNG.sync.read(fs.readFileSync(path.resolve(path.dirname(output), decoration.getAttribute('src'))));
  assert.equal(png.data[3], 0); // Transparent corners, not a screenshot of the article.
  assert.equal(png.data[(360 * png.width + 360) * 4 + 3], 255);
  const original = after.querySelector('img[alt="原图"]');
  assert.equal(path.resolve(path.dirname(output), original.getAttribute('src')), photo);
  assert.equal(report.text_preserved, true);
  assert.equal(report.wechat_verified, false);
});

test('ornament conversion refuses text, interaction and external resources even when marked decorative', async () => {
  const bodies = ['<text>不能烘焙</text>', '<animate attributeName="opacity"/>', '<image href="https://example.org/asset.png"/>', '<path style="fill:url(https://example.org/image)"/>', '<path onclick="alert(1)"/>'];
  for (const [i, body] of bodies.entries()) {
    const input = path.join(TEMP, `invalid-ornament-${i}.html`);
    fs.writeFileSync(input, `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100" aria-hidden="true">${body}</svg>`);
    const output = path.join(TEMP, `invalid-result-${i}.html`);
    await assert.rejects(flattenDecorations(input, output), /static|External/);
    assert.ok(!fs.existsSync(output));
  }
});

test('folded heading wraps long unbroken labels inside a narrow phone viewport', () => {
  const input = path.join(TEMP, 'long-heading.json');
  fs.writeFileSync(input, JSON.stringify({version:'1.0',namespace:'heading_test',body:[{type:'editorial_heading',title:'一个需要自然换行而不缩小字号的较长标题',label:'LONG_LABEL_WITHOUT_BREAK_POINTS_ABCDEFGHIJKLMNOPQRSTUVWXYZ'}]}));
  const {output} = render(input, 'long-heading', ['--engine','layout']);
  const result = run(['preview',output.replace('.html','.preview.html'),'--out',path.join(TEMP,'heading-preview'),'--widths','320','--strict']);
  assert.equal(result.status,0,result.stdout+result.stderr);
});

test('official checker catches text gradients, preserves the input and accepts solid emphasis', () => {
  const input = path.join(TEMP, 'official.html');
  const report = path.join(TEMP, 'official-check.json');
  const invalid = '<p style="background:linear-gradient(white,green);color:black">需要在深色模式下读清的正文。</p>';
  fs.writeFileSync(input, invalid);
  const bad = run(['validate',input,'--profile','wechat','--out',report]);
  assert.equal(bad.status,1,bad.stderr);
  const result = JSON.parse(fs.readFileSync(report));
  assert.ok(result.inValidInfo['darkmode-no-gradient']);
  assert.equal(result.wechat_verified,false);
  assert.equal(fs.readFileSync(input,'utf8'),invalid);
  fs.writeFileSync(input,'<section style="width:100%;box-sizing:border-box"><p style="color:#333">一段正常的正文，<strong style="border-bottom:3px solid #CBFFE2">纯色强调</strong>。</p></section>');
  const good = run(['validate',input,'--profile','wechat','--out',report]);
  assert.equal(good.status,0,good.stdout+good.stderr);
  assert.equal(JSON.parse(fs.readFileSync(report)).isValid,true);
});

test('fold remains visible after empty inline decorations are removed and prose stays editable', async () => {
  const input=path.join(TEMP,'fold-preservation.json');
  fs.writeFileSync(input,JSON.stringify({version:'1.0',namespace:'fold_test',body:[{type:'editorial_heading',number:'06',title:'标题保留完整并自然换行'}]}));
  const {html}=render(input,'fold-preservation',['--engine','layout']);
  const browser=await chromium.launch({executablePath:installedBrowser(chromium.executablePath())});
  try {
    const page=await browser.newPage({viewport:{width:320,height:500}});
    await page.setContent(html);
    const result=await page.evaluate(()=>{
      const text=document.body.textContent;
      for(const el of document.querySelectorAll('span:empty'))el.remove();
      const fold=document.querySelector('[data-decoration="fold"]');
      const box=fold.getBoundingClientRect();const css=getComputedStyle(fold);
      return {before:text,after:document.body.textContent,width:box.width,height:box.height,color:css.borderLeftColor,overflow:document.documentElement.scrollWidth>320};
    });
    assert.equal(result.before,result.after);
    assert.equal(result.width,10);assert.equal(result.height,10);
    assert.notEqual(result.color,'rgba(0, 0, 0, 0)');assert.equal(result.overflow,false);
  } finally {await browser.close();}
});
