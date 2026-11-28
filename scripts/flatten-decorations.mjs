import { portableReport } from './review.mjs';
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { JSDOM } from 'jsdom';
import { installedBrowser } from './preview.mjs';

// Rasterize explicitly decorative, self-contained SVG only. Article text,
// meaningful diagrams and interactive SVG stay outside this conversion.
export async function flattenDecorations(input, output) {
  if (!/\.html$/i.test(output)) throw new Error('flatten-decorations requires --out FILE.html');
  if (path.resolve(input) === path.resolve(output)) throw new Error('Keep the editable SVG source: choose a separate output file');
  const dom = new JSDOM(fs.readFileSync(input, 'utf8'));
  const doc = dom.window.document;
  if (doc.head.querySelector('style,link[rel="stylesheet"]')) throw new Error('Input must use inline article styles');
  const svgs = [...doc.querySelectorAll('svg[aria-hidden="true"]')];
  for (const svg of svgs) {
    if (svg.querySelector('script,foreignObject,foreignobject,animate,animateMotion,animateTransform,set,text,image,style')) throw new Error('Only static, text-free, self-contained ornaments can be flattened');
    for (const el of [svg, ...svg.querySelectorAll('*')]) for (const attr of [...el.attributes]) {
      if (attr.name === 'xmlns' && attr.value === 'http://www.w3.org/2000/svg') continue;
      if (attr.name === 'xmlns:xlink' && attr.value === 'http://www.w3.org/1999/xlink') continue;
      if (/^on/i.test(attr.name) || (/href$/i.test(attr.name) && !attr.value.startsWith('#')) || /(?:https?:|file:|javascript:|data:|@import)/i.test(attr.value)) throw new Error('External or active decoration dependency');
      for (const m of attr.value.matchAll(/url\(\s*["']?([^)'"\s]+)/gi)) if (!m[1].startsWith('#')) throw new Error('External decoration resource');
    }
  }
  const before = doc.body.textContent;
  const assetDir = path.join(path.dirname(output), path.basename(output, '.html') + '.assets');
  fs.mkdirSync(assetDir, { recursive: true });
  const { chromium } = await import('playwright');
  const browser = await chromium.launch({ headless: true, executablePath: installedBrowser(chromium.executablePath()) });
  const assets = [];
  try {
    for (const svg of svgs) {
      const viewBox = (svg.getAttribute('viewBox') || '').trim().split(/[\s,]+/).map(Number);
      if (viewBox.length !== 4 || viewBox.some(n => !Number.isFinite(n)) || viewBox[2] <= 0 || viewBox[3] <= 0) throw new Error('Decorative SVG needs a valid viewBox');
      const width = 720, height = Math.ceil(width * viewBox[3] / viewBox[2]);
      if (height > 6000) throw new Error('Decoration aspect ratio exceeds raster limit');
      const clone = svg.cloneNode(true);
      clone.setAttribute('style', `display:block;width:${width}px;height:${height}px`);
      const name = crypto.createHash('sha256').update(clone.outerHTML).digest('hex').slice(0, 16) + '.png';
      const destination = path.join(assetDir, name);
      const page = await browser.newPage({ viewport: { width, height }, deviceScaleFactor: 1 });
      await page.setContent('<!doctype html><html><head><style>html,body{margin:0;padding:0;background:transparent}</style></head><body>' + clone.outerHTML + '</body></html>');
      await page.locator('svg').screenshot({ path: destination, omitBackground: true });
      await page.close();
      const img = doc.createElement('img');
      img.setAttribute('src', path.relative(path.dirname(output), destination).split(path.sep).join('/'));
      img.setAttribute('alt', ''); img.setAttribute('aria-hidden', 'true');
      img.setAttribute('style', svg.getAttribute('style') || 'display:block;width:100%;height:auto');
      svg.replaceWith(img);
      assets.push({ path: img.getAttribute('src'), width, height });
    }
  } finally { await browser.close(); }
  if (doc.body.textContent !== before) throw new Error('Text changed during decoration flattening');
  // Preserve existing local image references when output is in a new directory.
  for (const img of doc.querySelectorAll('img')) {
    const src = img.getAttribute('src') || '';
    if (assets.some(a => a.path === src) || /^(?:[a-zA-Z][\w+.-]*:|\/\/|#)/.test(src)) continue;
    img.setAttribute('src', path.relative(path.dirname(output), path.resolve(path.dirname(input), src)).split(path.sep).join('/'));
  }
  fs.writeFileSync(output, doc.body.innerHTML);
  const report = { input: path.resolve(input), output: path.resolve(output), decorative_svg_count: svgs.length, text_preserved: true, assets, wechat_verified: false };
  fs.writeFileSync(output.replace(/\.html$/i, '.flatten-report.json'), JSON.stringify(portableReport(report, path.dirname(path.resolve(output))), null, 2) + '\n');
  return report;
}
