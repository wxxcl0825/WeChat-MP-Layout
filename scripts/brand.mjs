import fs from 'node:fs';
import path from 'node:path';
const defaults = JSON.parse(fs.readFileSync(new URL('../assets/default-rules.json', import.meta.url), 'utf8')).tokens;

const numeric = {
  bodyFontSize: [12, 24], headingFontSize: [14, 48], lineHeight: [1.2, 2.6],
  pagePadding: [0, 48], letterSpacing: [0, 4],
};
const colors = new Set(['primaryColor', 'textColor', 'mutedColor', 'surfaceColor', 'pageColor']);

export function validateTokens(tokens) {
  for (const [key, value] of Object.entries(tokens)) {
    if (colors.has(key)) {
      if (typeof value !== 'string' || !/^#[0-9a-f]{6}$/i.test(value)) throw new Error(`Invalid color token: ${key}`);
    } else if (numeric[key]) {
      const [min, max] = numeric[key];
      if (typeof value !== 'number' || !Number.isFinite(value) || value < min || value > max) throw new Error(`Invalid numeric token: ${key}`);
    } else throw new Error(`Unknown brand token: ${key}`);
  }
}

export function mergeProfiles(profiles) {
  const result = { tokens: {}, lockedTokens: [], profiles: [], principles: [], warnings: [] };
  const locks = new Set();
  for (const profile of profiles) {
    if (!profile.id || !['draft', 'approved', 'example'].includes(profile.status)) throw new Error('Brand requires id and status (draft/approved/example)');
    if (!['publisher', 'series'].includes(profile.kind)) throw new Error('Profile kind must be publisher or series');
    if (profile.kind === 'series' && !result.profiles.some(p => p.id === profile.publisher)) throw new Error(`Series ${profile.id} requires publisher ${profile.publisher}`);
    validateTokens(profile.tokens ?? {});
    for (const [key, value] of Object.entries(profile.tokens ?? {})) {
      if (locks.has(key) && result.tokens[key] !== value) throw new Error(`Brand conflict: ${profile.id} overrides locked token ${key}`);
      result.tokens[key] = value;
    }
    for (const key of profile.lockedTokens ?? []) {
      if (!(key in result.tokens)) throw new Error(`Cannot lock undefined token: ${key}`);
      locks.add(key);
    }
    result.profiles.push({ id: profile.id, kind: profile.kind, status: profile.status, revision: profile.revision ?? null });
    result.principles.push(...(profile.principles ?? []));
    if (profile.status !== 'approved') result.warnings.push(`${profile.id}: ${profile.status}; not an approved brand standard`);
  }
  result.lockedTokens = [...locks];
  return result;
}

export function loadBrand(paths) {
  const profiles = paths.filter(Boolean).map(p => ({ ...JSON.parse(fs.readFileSync(p, 'utf8')), source: path.resolve(p) }));
  return { ...mergeProfiles(profiles), sourceProfiles: profiles };
}

export function layoutTheme(tokens) {
  const mapping = { primaryColor: 'primary', textColor: 'text', mutedColor: 'muted', surfaceColor: 'surface', pageColor: 'page', bodyFontSize: 'bodySize', lineHeight: 'bodyLineHeight', headingFontSize: 'headingSize' };
  return Object.fromEntries(Object.entries(tokens).filter(([k]) => mapping[k]).map(([k, v]) => [mapping[k], v]));
}

// Apply only configured roles; don't recolor every nested span or decorative shape.
export function applyBrand(root, tokens) {
  const set = (el, key, value) => { if (value !== undefined) el.style.setProperty(key, String(value)); };
  const px = v => v === undefined ? undefined : `${v}px`;
  set(root, 'color', tokens.textColor);
  set(root, 'background-color', tokens.pageColor);
  set(root, 'font-size', px(tokens.bodyFontSize));
  set(root, 'line-height', tokens.lineHeight);
  set(root, 'letter-spacing', px(tokens.letterSpacing));
  set(root, 'padding-left', px(tokens.pagePadding));
  set(root, 'padding-right', px(tokens.pagePadding));
  for (const el of root.querySelectorAll('p,li,[data-role="body"]')) {
    if (el.closest('figure,figcaption,[data-role="caption"],[data-role="decoration"],pre')) continue;
    set(el, 'font-size', px(tokens.bodyFontSize));
    set(el, 'line-height', tokens.lineHeight);
    set(el, 'color', tokens.textColor);
    set(el, 'letter-spacing', px(tokens.letterSpacing));
  }
  for (const el of root.querySelectorAll('h2,[data-role="heading"]')) {
    set(el, 'font-size', px(tokens.headingFontSize));
    const filled = el.style.background || el.style.backgroundColor || el.style.backgroundImage;
    if (filled && tokens.surfaceColor) {
      el.style.background = tokens.surfaceColor;
      set(el, 'color', tokens.primaryColor);
    } else if (!filled) set(el, 'color', tokens.primaryColor);
  }
  for (const el of root.querySelectorAll('strong,[data-role="accent"]')) set(el, 'color', tokens.primaryColor);
  for (const el of root.querySelectorAll('figcaption,[data-role="caption"]')) set(el, 'color', tokens.mutedColor);
  for (const el of root.querySelectorAll('[data-role="surface"]')) set(el, 'background-color', tokens.surfaceColor);
}

export function editorialCss(tokens) {
  const t = { ...defaults, ...tokens };
  validateTokens(t);
  return `
  #wenyan { color:${t.textColor};background:${t.pageColor};font-size:${t.bodyFontSize}px;line-height:${t.lineHeight};letter-spacing:${t.letterSpacing}px; }
  #wenyan h1 { font-size:28px;line-height:1.4;font-weight:700;letter-spacing:0;margin:32px 0 24px;color:${t.primaryColor}; }
  #wenyan h2 { font-size:${t.headingFontSize}px;line-height:1.5;font-weight:650;margin:32px 0 16px;padding-bottom:10px;border-bottom:1px solid ${t.primaryColor};color:${t.primaryColor}; }
  #wenyan h3 { font-size:17px;line-height:1.5;margin:24px 0 12px;color:${t.primaryColor}; }
  #wenyan p { margin:16px 0;font-size:${t.bodyFontSize}px;line-height:${t.lineHeight};color:${t.textColor}; }
  #wenyan strong { font-weight:650;color:${t.primaryColor}; }
  #wenyan blockquote { margin:24px 0;padding:12px 18px;background:${t.surfaceColor};border-left:3px solid ${t.primaryColor}; }
  #wenyan ul, #wenyan ol { padding-left:24px;margin:16px 0; }
  #wenyan li { margin:8px 0;line-height:${t.lineHeight}; }
  #wenyan img { display:block;width:100%;max-width:100%;height:auto;margin:24px 0; }
  #wenyan figcaption { text-align:center;color:${t.mutedColor};font-size:12px;line-height:1.6; }
  #wenyan table { width:100%;border-collapse:collapse;font-size:13px;margin:20px 0; }
  #wenyan th, #wenyan td { padding:10px 8px;border-bottom:1px solid #D5DDDA;text-align:left; }
  #wenyan th { background:${t.surfaceColor};font-weight:600; }
  #wenyan pre { overflow-x:auto;padding:16px;background:${t.surfaceColor};font-size:12px;line-height:1.6; }
  #wenyan code { font-family:Menlo,Consolas,monospace; }
  #wenyan a { color:${t.primaryColor};text-decoration:underline; }
  `;
}
