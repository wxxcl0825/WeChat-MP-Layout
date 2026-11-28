#!/usr/bin/env python3
"""Build the public showcase from an explicit set of source files."""
import html
import json
from pathlib import Path
import re
import shutil
import subprocess
from urllib.parse import unquote, urlsplit

from theme_decor import heading

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'dist'
REPO = 'https://github.com/wxxcl0825/WeChat-MP-Layout'
COLLECTIONS = ('theme-studies', 'style-studies', 'decoration-studies')
EXTENSIONS = {'.html', '.png', '.svg', '.jpg', '.jpeg', '.webp', '.gif'}
PALETTE = {'ink':'#304B43','accent':'#6F9384','paper':'#FBF8F0','secondary':'#D4B99C','muted':'#687C73'}


def public_path(value):
    target = (ROOT / 'references/aesthetics' / value).resolve()
    rel = target.relative_to(ROOT)
    if len(rel.parts) < 3 or rel.parts[0] != 'assets' or rel.parts[1] not in COLLECTIONS:
        raise ValueError('Catalog reference outside public assets')
    if not target.is_file() or target.is_symlink():
        raise ValueError(f'Missing public asset: {rel}')
    return '/' + rel.as_posix()


def read_catalog(name, key):
    return json.loads((ROOT / f'references/aesthetics/{name}.json').read_text())[key]


def rewrite_links(text, source):
    def replace(match):
        attr, quote, value = match.groups()
        parts = urlsplit(html.unescape(value))
        if parts.scheme or parts.netloc or not parts.path:
            return match.group(0)
        target = (source.parent / unquote(parts.path)).resolve()
        rel = target.relative_to(ROOT).as_posix()
        if not (OUT / rel).is_file():
            value = f'{REPO}/blob/main/{rel}'
            if parts.fragment:
                value += '#' + parts.fragment
        return f'{attr}={quote}{html.escape(value, quote=True)}{quote}'
    return re.sub(r'''\b(href|src)=(['"])(.*?)\2''', replace, text)


def build():
    if OUT.is_symlink():
        raise ValueError('Build output must be a directory')
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    for name in ('index.html', 'site.css', 'site.js', 'favicon.svg'):
        shutil.copyfile(ROOT / 'site' / name, OUT / name)
    # Git supplies the asset list: local scratch files never enter this export.
    tracked = subprocess.check_output(['git', 'ls-files', '-z', '--', *[f'assets/{c}' for c in COLLECTIONS]], cwd=ROOT).decode().split('\0')
    for name in filter(None, tracked):
        src = ROOT / name
        if src.is_symlink():
            raise ValueError(f'Symlink in public assets: {name}')
        if src.suffix.lower() not in EXTENSIONS:
            continue
        dest = OUT / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dest)
    # The original gallery files remain unchanged; web copies link to hosted source.
    for page in (OUT / 'assets').rglob('*.html'):
        source = ROOT / page.relative_to(OUT)
        page.write_text(rewrite_links(page.read_text(), source))
    catalog = []
    for name, key in [('themes', 'themes'), ('styles', 'styles')]:
        for item in read_catalog(name, key):
            example = item['example']
            catalog.append({
                'id': item['id'], 'name': item['name'], 'kind': name,
                'description': item.get('aesthetic_thesis', item.get('signature', '')),
                'category': item.get('category', '构图风格'),
                'tags': item.get('keywords', []) + item.get('moods', []) + item.get('fit', []),
                'colors': item.get('colors', []), 'palette': list(item['palette'].values()),
                'preview': public_path(example['preview_html']),
                'screenshots': {w: public_path(p) for w,p in example['screenshots'].items()},
                'source': REPO + '/blob/main' + public_path(item['source_html']),
            })
    (OUT / 'decorations').mkdir()
    for item in read_catalog('decorations', 'recipes'):
        recipe = item['id']
        examples = [
            ('短标题', heading(recipe, '留住一页春色', PALETTE, 1, font_size=27)),
            ('长标题', heading(recipe, '在四季变化与日常细节中，留住值得认真阅读的每一段故事', PALETTE, 1, font_size=27)),
            ('章节标题', heading(recipe, '让内容自然展开', PALETTE, 2, index=2, font_size=18)),
        ]
        sections = ''.join(f'<section class="example"><p class="label">{label}</p>{markup}</section>' for label,markup in examples)
        page = f'''<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{html.escape(item['name'])} · 标题装饰</title><style>*{{box-sizing:border-box}}body{{margin:0;background:#FBF8F0;color:#304B43;font-family:system-ui,sans-serif}}main{{max-width:430px;margin:auto;padding:24px}}.example{{margin:0 0 42px}}.label{{font-size:11px;color:#687C73;letter-spacing:2px;margin:0 0 24px}}a{{color:inherit}}footer{{font-size:12px;line-height:1.8;padding-top:12px;border-top:1px solid #d7ddd5}}</style><main>{sections}<footer>{html.escape(item['name'])} · 三种标题长度<br><a href="{REPO}/blob/main/scripts/theme_decor.py" target="_blank" rel="noopener">查看源码</a> · <a href="{REPO}/blob/main/LICENSE" target="_blank" rel="noopener">AGPL-3.0-or-later</a></footer></main></html>'''
        (OUT / f'decorations/{recipe}.html').write_text(page)
        catalog.append({
            'id': recipe, 'name': item['name'], 'kind':'decorations',
            'description': item['transfer'], 'category':'标题装饰',
            'tags': [item['selection']['best_for']], 'colors':[], 'palette':list(PALETTE.values()),
            'preview': f'/decorations/{recipe}.html', 'screenshots':{},
            'source': REPO + '/blob/main/scripts/theme_decor.py',
            'thumbnail_html': heading(recipe, '留住一页春色', PALETTE, 1, font_size=22),
        })
    (OUT / 'catalog.json').write_text(json.dumps(catalog, ensure_ascii=False, separators=(',', ':')))
    (OUT / 'robots.txt').write_text('User-agent: *\nAllow: /\n')
    files = [p for p in OUT.rglob('*') if p.is_file()]
    print(f'Built {len(catalog)} designs; {len(files)} public files; {sum(p.stat().st_size for p in files)/1024**2:.1f} MiB → dist/')

if __name__ == '__main__':
    build()
