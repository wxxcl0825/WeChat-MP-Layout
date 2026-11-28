import test from 'node:test';
import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { analyze } from '../scripts/study.mjs';

test('study extracts structure without running source code or retaining original text and image URLs', () => {
  const result = analyze('<html><head><link rel="stylesheet" href="https://example.com/private.css"></head><body><section id="js_content"><h1 style="font-size:24px;color:#123456">private-title</h1><img data-src="https://example.com/private.png"><script>throw new Error("execute me")</script></section></body></html>');
  assert.equal(result.counts.h1, 1);
  assert.equal(result.counts.img, 1);
  assert.equal(result.inline_styles['font-size']['24px'], 1);
  assert.equal(result.external_stylesheets, 1);
  assert.equal(result.blocks.find(b => b.tag === 'img').image.lazy, true);
  assert.doesNotMatch(JSON.stringify(result), /private-title|private.png|private.css|execute me/);
  assert.throws(() => analyze('<p>hello</p>', '#missing'), /did not match/);
});

test('clipboard, image hosting and contribution workflows preserve boundaries and evidence', () => {
  const result = spawnSync('python3', ['-m','unittest','discover','-s','tests','-p','test_workflows.py','-v'], {encoding:'utf8', env:{...process.env,WECHAT_NODE:process.execPath}, timeout:120000});
  assert.equal(result.status,0,result.stdout+result.stderr);
});
