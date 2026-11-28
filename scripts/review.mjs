import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { fileURLToPath } from 'node:url';
import { validateTokens } from './brand.mjs';
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
export function loadRules(file) {
  const defaults = JSON.parse(fs.readFileSync(path.join(root, 'assets/default-rules.json'), 'utf8'));
  const custom = file ? JSON.parse(fs.readFileSync(file, 'utf8')) : {};
  for (const key of Object.keys(custom)) if (!['version', 'tokens', 'review'].includes(key)) throw new Error(`Unknown rules field: ${key}`);
  if (custom.version !== undefined && custom.version !== 1) throw new Error('Rules version must be 1');
  const result = { version: 1, tokens: {...defaults.tokens, ...custom.tokens}, review: {...defaults.review, ...custom.review} };
  validateTokens(result.tokens);
  for (const [key, value] of Object.entries(result.review)) {
    if (!(key in defaults.review) || !Array.isArray(value) || value.some(v => typeof v !== 'string' || !v.trim())) throw new Error(`Invalid review checklist: ${key}`);
  }
  return result;
}
export function createReview(input, rules) {
  return {
    version: 1, article: path.basename(input),
    article_sha256: crypto.createHash('sha256').update(fs.readFileSync(input)).digest('hex'),
    rules,
    agent_review: Object.fromEntries(Object.entries(rules.review).map(([key, checklist]) => [key, {status:'pending', checklist, observations:[], evidence:[]} ])),
    user_review: {status:'pending', scope:[], evidence:[]},
    target_review: {status:'pending', device:null, date:null, evidence:[]},
    wechat_verified: false,
  };
}
// Reports are portable: paths resolve relative to the report directory.
export function portableReport(value, directory) {
  if (typeof value === 'string' && path.isAbsolute(value)) return path.relative(directory, value).split(path.sep).join('/') || '.';
  if (Array.isArray(value)) return value.map(v => portableReport(v, directory));
  if (value && typeof value === 'object') return Object.fromEntries(Object.entries(value).map(([k,v]) => [k, portableReport(v, directory)]));
  return value;
}
