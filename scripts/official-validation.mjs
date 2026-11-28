import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import crypto from 'node:crypto';
import { createRequire } from 'node:module';
import { pathToFileURL } from 'node:url';
import { chromium } from 'playwright';
import { JSDOM } from 'jsdom';
import { installedBrowser } from './preview.mjs';

const require = createRequire(import.meta.url);
const pkg = require('verify-article-structure/package.json');

export async function validateOfficial(input) {
  const raw = fs.readFileSync(input, 'utf8');
  const doc = new JSDOM(raw).window.document;
  if (doc.querySelector('script,iframe,object,embed') || [...doc.querySelectorAll('*')].some(el => [...el.attributes].some(a => /^on/i.test(a.name) || /^(?:javascript|vbscript):/i.test(a.value.trim())))) {
    throw new Error('Active HTML is not allowed in structure checks');
  }
  // Preview chrome and its stylesheet are not part of the published article.
  const html = (doc.querySelector('#wechat-article') || doc.body).innerHTML;
  const browser = await chromium.launch({ headless: true, executablePath: installedBrowser(chromium.executablePath()) });
  const temp = fs.mkdtempSync(path.join(os.tmpdir(), 'wechat-check-'));
  try {
    const page = await browser.newPage({ viewport: { width: 677, height: 800 } });
    // Never execute scripts from the input; only inject the pinned checker.
    const shell = path.join(temp, 'check.html');
    fs.writeFileSync(shell, '<!doctype html><html><head><meta charset="utf-8"></head><body></body></html>');
    await page.goto(pathToFileURL(shell).href);
    await page.evaluate(base => {
      const el = document.createElement('base'); el.href = base; document.head.append(el);
    }, pathToFileURL(path.dirname(path.resolve(input)) + path.sep).href);
    await page.addScriptTag({ path: require.resolve('verify-article-structure/browser') });
    const result = await page.evaluate(async article => {
      const container = document.createElement('div');
      container.innerHTML = article;
      return await Promise.race([
        window.VerifyArticleStructure.verifyArticleStructure(container),
        new Promise((_, reject) => setTimeout(() => reject(new Error('Official structure check timed out')), 60000)),
      ]);
    }, html);
    return {
      checker: `${pkg.name}@${pkg.version}`,
      input: path.resolve(input),
      sha256: crypto.createHash('sha256').update(raw).digest('hex'),
      ...result,
      coverage_limits: ['No font-family or span[leaf]/section[nodeleaf] validation in this upstream version', 'Does not reproduce clipboard import or prove WeChat client rendering'],
      wechat_verified: false,
    };
  } finally { await browser.close(); fs.rmSync(temp, { recursive: true, force: true }); }
}
