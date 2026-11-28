import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { fileURLToPath } from 'node:url';
import { JSDOM } from 'jsdom';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const data = path.join(root, 'references/aesthetics');
const read = p => fs.readFileSync(p, 'utf8');
const hash = p => crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
const text = html => new JSDOM(html).window.document.body.textContent.replace(/\s+/g, '');

test('all packaged cases preserve prose, resources, screenshots and recorded evidence', () => {
  const styles = JSON.parse(read(path.join(data, 'styles.json'))).styles;
  const audit = JSON.parse(read(path.join(data, 'validation.json'))).styles;
  assert.equal(styles.length, audit.length);
  for (const style of styles) {
    const recorded = audit.find(r => r.id === style.id);
    const source = path.resolve(data, style.source_html);
    const article = path.resolve(data, style.example.article);
    const preview = path.resolve(data, style.example.preview_html);
    assert.equal(hash(source), recorded.source_sha256, `${style.id}: stale source evidence`);
    assert.equal(hash(article), recorded.render_sha256, `${style.id}: stale render evidence`);
    assert.equal(text(read(source)), text(read(article)), `${style.id}: lost prose`);
    assert.equal(text(read(article)), text(read(preview)), `${style.id}: preview differs from body`);
    for (const htmlPath of [article, preview]) {
      const document = new JSDOM(read(htmlPath)).window.document;
      assert.equal(document.querySelectorAll('script,svg').length, 0, `${style.id}: nonportable article`);
      for (const img of document.querySelectorAll('img')) {
        const src = img.getAttribute('src');
        assert.ok(src && !/^(?:[a-z][\w+.-]*:|\/)/i.test(src), `${style.id}: image must be relative`);
        const target = path.resolve(path.dirname(htmlPath), src);
        assert.ok(target.startsWith(path.dirname(article) + path.sep));
        assert.ok(fs.statSync(target).isFile(), `${style.id}: missing resource`);
      }
    }
    assert.deepEqual(Object.keys(style.example.screenshots), ['320', '390', '430']);
    for (const [width, rel] of Object.entries(style.example.screenshots)) {
      const p = path.resolve(data, rel);
      const png = fs.readFileSync(p);
      assert.equal(png.subarray(1, 4).toString(), 'PNG');
      assert.equal(png.readUInt32BE(16), Number(width) * 2, `${style.id}: unexpected screenshot width`);
      if (width === '390') assert.equal(hash(p), recorded.preview_390_sha256);
    }
    assert.equal(style.example.user_approved, false);
    assert.equal(style.example.wechat_verified, false);
  }
});

test('gallery links resolve within the repository', () => {
  const file = path.join(root, 'assets/style-studies/index.html');
  const document = new JSDOM(read(file)).window.document;
  assert.equal(document.querySelectorAll('article').length, JSON.parse(read(path.join(data, 'styles.json'))).styles.length);
  for (const node of document.querySelectorAll('[href],[src]')) {
    const link = node.getAttribute('href') || node.getAttribute('src');
    const target = path.resolve(path.dirname(file), link);
    assert.ok(target.startsWith(root + path.sep));
    assert.ok(fs.statSync(target).isFile(), `Broken gallery link: ${link}`);
  }
});
