import { portableReport } from './review.mjs';
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import crypto from 'node:crypto';
import { pathToFileURL } from 'node:url';
import { PNG } from 'pngjs';

export function installedBrowser(defaultPath) {
  if (process.env.WECHAT_BROWSER) return process.env.WECHAT_BROWSER;
  if (fs.existsSync(defaultPath)) return defaultPath;
  const cache = process.env.PLAYWRIGHT_BROWSERS_PATH || path.join(os.homedir(), process.platform === 'darwin' ? 'Library/Caches/ms-playwright' : '.cache/ms-playwright');
  if (!fs.existsSync(cache)) return undefined;
  const dirs = fs.readdirSync(cache).filter(n => /^chromium-\d+$/.test(n)).sort((a, b) => Number(b.split('-')[1]) - Number(a.split('-')[1]));
  for (const dir of dirs) {
    for (const suffix of ['chrome-mac-arm64/Google Chrome for Testing.app/Contents/MacOS/Google Chrome for Testing', 'chrome-mac/Google Chrome for Testing.app/Contents/MacOS/Google Chrome for Testing', 'chrome-linux64/chrome', 'chrome-linux/chrome', 'chrome-win64/chrome.exe']) {
      const candidate = path.join(cache, dir, suffix);
      if (fs.existsSync(candidate)) return candidate;
    }
  }
  return undefined;
}

export async function previewFile(input, { out, widths = [390], selector = '#wechat-article', sliceHeight = 900, scale = 2 }) {
  const { chromium } = await import('playwright');
  fs.mkdirSync(out, { recursive: true });
  const browser = await chromium.launch({ headless: true, executablePath: installedBrowser(chromium.executablePath()) });
  const report = { input: path.resolve(input), sha256: crypto.createHash('sha256').update(fs.readFileSync(input)).digest('hex'), browser: browser.version(), deviceScaleFactor: scale, wechat_verified: false, views: [] };
  try {
    for (const width of widths) {
      const page = await browser.newPage({ viewport: { width, height: sliceHeight }, deviceScaleFactor: scale });
      const errors = [];
      page.on('pageerror', e => errors.push(e.message));
      page.on('requestfailed', req => errors.push(`${req.url()}: ${req.failure()?.errorText}`));
      await page.goto(pathToFileURL(path.resolve(input)).href, { waitUntil: 'load', timeout: 30000 });
      const locator = page.locator(selector);
      if (await locator.count() !== 1) throw new Error(`Preview selector must match exactly one article: ${selector}`);
      await page.evaluate(async () => {
        await Promise.race([
          Promise.all([document.fonts.ready, ...Array.from(document.images, img => img.decode().catch(() => undefined))]),
          new Promise(resolve => setTimeout(resolve, 10000)),
        ]);
      });
      const checks = await locator.evaluate(root => {
        const images = Array.from(root.querySelectorAll('img'));
        const badImages = images.filter(i => !i.complete || i.naturalWidth === 0).map(i => i.getAttribute('src'));
        const rootRect = root.getBoundingClientRect();
        const overflow = document.documentElement.scrollWidth > window.innerWidth + 1 || rootRect.width > window.innerWidth + 1;
        return { badImages, imageCount: images.length, horizontalOverflow: overflow, documentWidth: document.documentElement.scrollWidth, fontStatus: document.fonts.status, dynamicElements: root.querySelectorAll('animate,animateMotion,animateTransform,video,audio').length };
      });
      const box = await locator.boundingBox();
      if (!box || box.width <= 0 || box.height <= 0) throw new Error('Article is empty or invisible');
      const full = path.join(out, `article-${width}-full.png`);
      const pixels = PNG.sync.read(await locator.screenshot({ path: full, animations: 'disabled', timeout: 30000 }));
      const slices = [];
      // Crop the exact screenshot pixels: page clips beyond the viewport can be truncated.
      const slicePixels = Math.round(sliceHeight * scale);
      const stepPixels = Math.round((sliceHeight - 80) * scale);
      for (let y = 0, i = 1; y < pixels.height; y += stepPixels, i++) {
        const file = path.join(out, `article-${width}-${String(i).padStart(2, '0')}.png`);
        const height = Math.min(slicePixels, pixels.height - y);
        const part = new PNG({ width: pixels.width, height });
        pixels.data.copy(part.data, 0, y * pixels.width * 4, (y + height) * pixels.width * 4);
        fs.writeFileSync(file, PNG.sync.write(part));
        slices.push(path.resolve(file));
        if (y + slicePixels >= pixels.height) break;
      }
      report.views.push({ width, height: Math.ceil(box.height), ...checks, errors, full: path.resolve(full), slices });
      await page.close();
    }
  } finally { await browser.close(); }
  report.passed = report.views.every(v => !v.badImages.length && !v.horizontalOverflow && v.fontStatus === 'loaded' && !v.errors.length);
  const reportPath = path.join(out, 'preview-report.json');
  fs.writeFileSync(reportPath, JSON.stringify(portableReport(report, path.dirname(reportPath)), null, 2) + '\n');
  return { ...report, report: path.resolve(reportPath) };
}
