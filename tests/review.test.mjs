import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { execFileSync } from 'node:child_process';
import {loadRules, createReview} from '../scripts/review.mjs';

test('rules override one group, reject typos, and bind pending review to exact content', () => {
  const dir=fs.mkdtempSync(path.join(os.tmpdir(),'review-rules-'));
  try {
    const file=path.join(dir,'rules.json');
    fs.writeFileSync(file,JSON.stringify({version:1,tokens:{bodyFontSize:17},review:{content:['核对日期']}}));
    const rules=loadRules(file);
    assert.equal(rules.tokens.bodyFontSize,17);
    assert.deepEqual(rules.review.content,['核对日期']);
    assert.ok(rules.review.visual.length);
    const input=path.join(dir,'article.html');fs.writeFileSync(input,'<p>确认正文</p>');
    const first=createReview(input,rules);
    assert.equal(first.agent_review.content.status,'pending');assert.equal(first.wechat_verified,false);
    fs.writeFileSync(input,'<p>修改正文</p>');assert.notEqual(createReview(input,rules).article_sha256,first.article_sha256);
    fs.writeFileSync(file,'{"tokens":{"bodyFontSzie":17}}');assert.throws(()=>loadRules(file),/Unknown brand token/);
  } finally {fs.rmSync(dir,{recursive:true,force:true});}
});

test('render applies explicit rules and stores portable paths', () => {
  const dir=fs.mkdtempSync(path.join(os.tmpdir(),'review-render-'));
  try {
    const source=path.join(dir,'source.html'), rules=path.join(dir,'rules.json'), output=path.join(dir,'article.html');
    fs.writeFileSync(source,'<p>完整正文</p>');fs.writeFileSync(rules,'{"tokens":{"bodyFontSize":17}}');
    execFileSync(process.execPath,['scripts/wechat.mjs','render',source,'--engine','html','--rules',rules,'--out',output]);
    assert.match(fs.readFileSync(output,'utf8'),/font-size: 17px/);
    const report=JSON.parse(fs.readFileSync(path.join(dir,'article.report.json'),'utf8'));
    assert.equal(report.input,'source.html');assert.equal(report.html,'article.html');
  } finally {fs.rmSync(dir,{recursive:true,force:true});}
});
