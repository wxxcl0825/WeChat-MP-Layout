import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import crypto from 'node:crypto';
import { fileURLToPath } from 'node:url';
import { execFileSync, spawnSync } from 'node:child_process';
import { parseArgs } from 'node:util';
import { loadRules, createReview, portableReport } from './review.mjs';
import { loadBrand, applyBrand, layoutTheme, editorialCss } from './brand.mjs';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const PYTHON = process.env.WECHAT_PYTHON || 'python3';
const json = p => JSON.parse(fs.readFileSync(p, 'utf8'));
const writeJSON = (p, value) => fs.writeFileSync(p, JSON.stringify(value, null, 2) + '\n');
const hash = value => crypto.createHash('sha256').update(value).digest('hex');
const escape = value => String(value).replaceAll('&', '&amp;').replaceAll('<', '&lt;').replaceAll('>', '&gt;').replaceAll('"', '&quot;');

function previewDocument(fragment, title) {
  return `<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>${escape(title)}</title><style>html,body{margin:0;padding:0;background:#fff}body{font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",sans-serif}#wechat-article{display:flow-root;width:100%;max-width:677px;margin:0 auto;box-sizing:border-box}</style></head><body><main id="wechat-article">${fragment}</main></body></html>`;
}

function contentChecks(root) {
  const errors = [];
  const warnings = [];
  if (!root.textContent.trim() && !root.querySelector('img,svg')) errors.push('EMPTY_ARTICLE');
  for (const el of root.querySelectorAll('script,iframe,object,embed,form,input,button')) errors.push(`ACTIVE_OR_UI_ELEMENT: ${el.tagName.toLowerCase()}`);
  for (const el of root.querySelectorAll('*')) for (const attr of el.attributes) {
    if (/^on/i.test(attr.name) || /^(?:javascript|vbscript):/i.test(attr.value.trim())) errors.push(`ACTIVE_ATTRIBUTE: ${el.tagName.toLowerCase()}.${attr.name}`);
  }
  if (root.querySelector('style,link[rel="stylesheet"]')) warnings.push('EXTERNAL_OR_NON_INLINE_CSS: inline before WeChat delivery');
  if (root.querySelector('svg,video,audio')) warnings.push('RICH_MEDIA_REQUIRES_TARGET_VERIFICATION');
  for (const el of root.querySelectorAll('[style]')) {
    if (el.textContent.trim() && /gradient\s*\(/i.test(el.style.backgroundImage || el.style.background)) warnings.push('TEXT_BACKGROUND_GRADIENT: WeChat dark mode converts text gradients; use solid emphasis and run validate --profile wechat');
    if (el.tagName === 'SPAN' && !el.textContent && !el.children.length && /border/i.test(el.getAttribute('style'))) warnings.push('EMPTY_INLINE_DECORATION: a copied empty span can disappear; use a sized section with br or a decorative image');
  }
  return { errors: [...new Set(errors)], warnings: [...new Set(warnings)] };
}

function copyLocalImages(root, input, output, warnings) {
  const records = [];
  const folder = `${path.basename(output, '.html')}.assets`;
  for (const img of root.querySelectorAll('img,svg image')) {
    const attribute = img.tagName.toLowerCase() === 'image' ? 'href' : 'src';
    const src = img.getAttribute(attribute) || img.getAttribute('xlink:href') || '';
    if (/^(https?:|data:|\/\/)/i.test(src)) {
      if (!src.startsWith('data:')) warnings.push(`REMOTE_IMAGE: ${src}`);
      continue;
    }
    if (/^[a-z][\w+.-]*:/i.test(src)) throw new Error(`Unsupported image scheme: ${src}`);
    const original = path.resolve(path.dirname(input), decodeURIComponent(src));
    if (!src || !fs.existsSync(original) || !fs.statSync(original).isFile()) throw new Error(`Local image missing: ${original}`);
    const bytes = fs.readFileSync(original);
    const name = hash(bytes).slice(0, 16) + path.extname(original).toLowerCase();
    fs.mkdirSync(path.join(path.dirname(output), folder), { recursive: true });
    fs.writeFileSync(path.join(path.dirname(output), folder, name), bytes);
    img.setAttribute(attribute, `${folder}/${name}`);
    img.removeAttribute('xlink:href');
    records.push({ original, copied: `${folder}/${name}`, sha256: hash(bytes) });
  }
  if (records.length) warnings.push('LOCAL_IMAGES: packaged for review; upload/replace for actual WeChat delivery');
  return records;
}

async function generate(input, engine, options, brand, temp) {
  const text = fs.readFileSync(input, 'utf8');
  if (engine === 'wenyan') {
    const { createWenyanCore } = await import('@wenyan-md/core');
    const { JSDOM } = await import('jsdom');
    const core = await createWenyanCore({ mermaid: false });
    const front = await core.handleFrontMatter(text);
    const raw = await core.renderMarkdown(front.content);
    const dom = new JSDOM(`<section id="wenyan">${raw}</section>`);
    const rendered = await core.applyStylesWithTheme(dom.window.document.getElementById('wenyan'), {
      themeId: options.theme || 'default',
      ...(options.css ? { themeCss: fs.readFileSync(path.resolve(options.css), 'utf8') } : (!options.theme && Object.keys(brand.tokens).length ? { themeCss: editorialCss(brand.tokens) } : {})),
      isMacStyle: false, isAddFootnote: false,
    });
    return { html: rendered, warnings: /```mermaid/.test(text) ? ['MERMAID_DISABLED: provide a verified static diagram'] : [] };
  }
  if (engine === 'html') return { html: text, selector: options.selector, warnings: [] };
  const generated = path.join(temp, 'upstream.html');
  if (engine === 'layout') {
    const spec = JSON.parse(text);
    if (options.theme) spec.theme = options.theme;
    if (Object.keys(brand.tokens).length) {
      const themes = json(path.join(ROOT, 'references/layout/data/themes.json')).themes;
      const existing = typeof spec.theme === 'object' ? spec.theme : themes[spec.theme || 'editorial']?.tokens;
      if (!existing) throw new Error(`Unknown layout-kit theme: ${spec.theme}`);
      spec.theme = { ...existing, ...layoutTheme(brand.tokens) };
      if (brand.tokens.pagePadding !== undefined) spec.pagePadding = brand.tokens.pagePadding;
    }
    const specPath = path.join(temp, 'spec.json');
    writeJSON(specPath, spec);
    execFileSync(PYTHON, [path.join(ROOT, 'scripts/layout_render.py'), specPath, '--out', generated, '--strict'], { encoding: 'utf8' });
    return { html: fs.readFileSync(generated, 'utf8'), warnings: [], upstreamReport: json(generated.replace(/\.html$/, '.report.json')) };
  }
  throw new Error(`Unknown engine: ${engine}`);
}

async function render(input, options) {
  if (!options.out || !/\.html$/i.test(options.out)) throw new Error('render requires --out FILE.html');
  const engine = options.engine || 'wenyan';
  const output = path.resolve(options.out);
  if (output === input) throw new Error('Output must not overwrite the source');
  fs.mkdirSync(path.dirname(output), { recursive: true });
  const brand = loadBrand([options.brand, options.series]);
  if (options.rules) brand.tokens = { ...loadRules(options.rules).tokens, ...brand.tokens };
  const temp = fs.mkdtempSync(path.join(os.tmpdir(), 'wechat-render-'));
  try {
    const generated = await generate(input, engine, options, brand, temp);
    const { JSDOM } = await import('jsdom');
    const dom = new JSDOM(generated.html);
    const doc = dom.window.document;
    if (engine === 'html' && doc.head.querySelector('style,link[rel="stylesheet"]')) throw new Error('HTML import requires inline article styles; inline the head stylesheet before importing');
    const selected = generated.selector ? doc.querySelectorAll(generated.selector) : null;
    if (selected && selected.length !== 1) throw new Error(`Article selector matched ${selected.length} nodes: ${generated.selector}`);
    const root = doc.createElement('section');
    root.style.cssText = 'box-sizing:border-box;width:100%;display:flow-root;';
    root.innerHTML = selected ? selected[0].outerHTML : doc.body.innerHTML;
    const checks = contentChecks(root);
    if (checks.errors.length) throw new Error(checks.errors.join('\n'));
    const warnings = [...brand.warnings, ...(generated.warnings || []), ...checks.warnings];
    // Library themes are applied before rendering. Other engines receive only explicit brand roles.
    if (engine !== 'layout') applyBrand(root, brand.tokens);
    else if (brand.tokens.letterSpacing !== undefined) root.style.letterSpacing = `${brand.tokens.letterSpacing}px`;
    const assets = copyLocalImages(root, input, output, warnings);
    const fragment = root.outerHTML;
    const preview = output.replace(/\.html$/i, '.preview.html');
    const report = output.replace(/\.html$/i, '.report.json');
    fs.writeFileSync(output, fragment + '\n');
    fs.writeFileSync(preview, previewDocument(fragment, path.basename(input)));
    const result = {
      engine, input, input_sha256: hash(fs.readFileSync(input)), html: output, html_sha256: hash(fragment + '\n'), preview,
      brand, assets, warnings: [...new Set(warnings)], upstreamReport: generated.upstreamReport,
      generated_at: new Date().toISOString(), wechat_verified: false,
    };
    writeJSON(report, portableReport(result, path.dirname(report)));
    return { html: output, preview, report, engine, warnings: result.warnings };
  } finally { fs.rmSync(temp, { recursive: true, force: true }); }
}

const help = `公众号排版工具（在项目根目录运行）
学习贡献与图床入口（用 Python 统一 CLI）：
  python3 scripts/wechat.py clipboard --out workspace/research/example/reference.html
  python3 scripts/wechat.py study INPUT.html --out ANALYSIS.json
  python3 scripts/wechat.py contribute --help
  python3 scripts/wechat.py images --help

python3 scripts/wechat.py inventory
python3 scripts/wechat.py brand --brand assets/examples/profiles/publisher.json [--series FILE.json]
python3 scripts/wechat.py render INPUT --out FILE.html [--engine wenyan|layout|html] [--theme NAME] [--brand FILE.json] [--series FILE.json] [--css FILE.css] [--selector CSS]
python3 scripts/wechat.py preview FILE.preview.html --out DIR [--widths 320,390,430] [--selector CSS] [--strict]
python3 scripts/wechat.py flatten-decorations FILE.html --out FILE.html
python3 scripts/wechat.py validate FILE.html [--profile basic|gzh|wechat] [--out REPORT.json]
python3 scripts/wechat.py review FILE.html --out REPORT.json [--rules FILE.json]
render 可使用 --rules FILE.json 应用排版参数。`;

async function main() {
  const { values: opts, positionals } = parseArgs({ allowPositionals: true, options: {
    out: { type: 'string' }, engine: { type: 'string' }, theme: { type: 'string' }, brand: { type: 'string' }, series: { type: 'string' },
    css: { type: 'string' }, selector: { type: 'string' }, widths: { type: 'string' }, profile: { type: 'string' }, rules: { type: 'string' }, strict: { type: 'boolean' }, help: { type: 'boolean' },
  } });
  const [command, rawInput] = positionals;
  if (opts.help || !command) { console.log(help); return; }
  if (command === 'inventory') {
    const manifest = json(path.join(ROOT, 'references/upstream.json'));
    console.log(JSON.stringify(manifest.repositories.map(s => ({ id: s.id, selection: s.selection, license: s.license, role: s.role, commit: s.commit })), null, 2));
    return;
  }
  if (command === 'brand') { console.log(JSON.stringify(loadBrand([opts.brand, opts.series]), null, 2)); return; }
  if (!rawInput) throw new Error('An input file is required');
  const input = path.resolve(rawInput);
  if (!fs.existsSync(input)) throw new Error(`Input does not exist: ${input}`);
  if (command === 'review') {
    if (!opts.out) throw new Error('review requires --out FILE.json');
    const output = path.resolve(opts.out);
    if (output === input) throw new Error('Review must not overwrite article');
    fs.mkdirSync(path.dirname(output), { recursive: true });
    const result = createReview(input, loadRules(opts.rules));
    result.article = path.relative(path.dirname(output), input);
    writeJSON(output, result);
    console.log(JSON.stringify({report:opts.out, status:'pending'}, null, 2));
    return;
  }
  if (command === 'render') { console.log(JSON.stringify(await render(input, opts), null, 2)); return; }
  if (command === 'flatten-decorations') {
    if (!opts.out) throw new Error('flatten-decorations requires --out FILE.html');
    const { flattenDecorations } = await import('./flatten-decorations.mjs');
    console.log(JSON.stringify(await flattenDecorations(input, path.resolve(opts.out)), null, 2));
    return;
  }
  if (command === 'preview') {
    if (!opts.out) throw new Error('preview requires --out DIR');
    const widths = (opts.widths || '390').split(',').map(Number);
    if (!widths.length || widths.some(w => !Number.isInteger(w) || w < 280 || w > 1200)) throw new Error('Widths must be integers between 280 and 1200');
    const { previewFile } = await import('./preview.mjs');
    const result = await previewFile(input, { out: path.resolve(opts.out), widths, selector: opts.selector || '#wechat-article' });
    console.log(JSON.stringify(result, null, 2));
    if (opts.strict && !result.passed) process.exitCode = 1;
    return;
  }
  if (command === 'validate') {
    if (opts.profile === 'wechat') {
      const { validateOfficial } = await import('./official-validation.mjs');
      const result = await validateOfficial(input);
      if (opts.out) {
        const output = path.resolve(opts.out);
        if (output === input) throw new Error('Report must not overwrite the article');
        fs.mkdirSync(path.dirname(output), { recursive: true });
        writeJSON(output, portableReport(result, path.dirname(output)));
      }
      console.log(JSON.stringify(result, null, 2));
      if (!result.isValid) process.exitCode = 1;
    } else if (opts.profile === 'gzh') {
      const result = spawnSync(PYTHON, [path.join(ROOT, 'vendor/gzh-design/scripts/validate_gzh_html.py'), input], { encoding: 'utf8' });
      process.stdout.write(result.stdout || ''); process.stderr.write(result.stderr || '');
      console.log('这是 gzh-design 的项目规则检查，不是微信官方兼容认证。');
      process.exitCode = result.status ?? 1;
    } else if (!opts.profile || opts.profile === 'basic') {
      const { JSDOM } = await import('jsdom');
      const result = contentChecks(new JSDOM(fs.readFileSync(input, 'utf8')).window.document.body);
      console.log(JSON.stringify({ ...result, wechat_verified: false }, null, 2));
      if (result.errors.length) process.exitCode = 1;
    } else throw new Error(`Unknown validation profile: ${opts.profile}`);
    return;
  }
  throw new Error(`Unknown command: ${command}`);
}

main().catch(error => { console.error(error.message); process.exitCode = 1; });
