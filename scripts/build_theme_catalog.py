#!/usr/bin/env python3
"""Portable navigation and integrity checks for all 100 theme studies."""
import argparse
from collections import Counter
import hashlib
import html
import json
import os
from pathlib import Path
from theme_render import ROOT, DATA, themes, render_theme

GALLERY=ROOT/'assets/theme-studies/index.html'
CATALOG=ROOT/'references/aesthetics/theme-catalog.md'

def relative(ref,dest):
    f=(DATA.parent/ref).resolve()
    if not f.is_relative_to(ROOT) or not f.is_file():raise ValueError('Missing or nonportable theme file '+ref)
    return Path(os.path.relpath(f,dest.parent)).as_posix()

def check_integrity():
    rows=themes()
    if not rows or len({r['id'] for r in rows})!=len(rows):raise ValueError('Expected unique themes')
    from theme_decor import TREATMENTS
    for r in rows:
        if any(r['decoration'][k] not in TREATMENTS for k in ['hero','section']):raise ValueError('Missing decoration '+r['id'])
        src=DATA.parent/r['source_html']
        if src.read_text()!=render_theme(r['id']):raise ValueError('Stale theme source '+r['id'])
        ex=r['example'];directory=(DATA.parent/ex['article']).parent;report=json.loads((directory/'checks.json').read_text())
        checks=[(src,report['source_sha256']),(directory/'article.html',report['article_sha256'])]+[(directory/f'preview-{w}.png',h) for w,h in report['screenshots'].items()]
        for p,h in checks:
            if hashlib.sha256(p.read_bytes()).hexdigest()!=h:raise ValueError('Case hash mismatch '+str(p))
        if not report['browser_passed'] or not report['text_preserved'] or report['wechat_verified']:raise ValueError('Invalid check scope '+r['id'])
        if {v['width'] for v in report['widths']}!={320,390,430}:raise ValueError('Missing width '+r['id'])
        if r['wechat_verified'] or ex['wechat_verified']:raise ValueError('No target verification has been recorded')
    for n in range(1,5):
        lab=ROOT/'assets/decoration-studies';folder=lab/'rendered'/str(n)
        report=json.loads((folder/'checks.json').read_text())
        files=[(lab/f'decoration-{n}.html',report['source_sha256']),(folder/'article.html',report['article_sha256'])]+[(folder/f'preview-{w}.png',h) for w,h in report['screenshots'].items()]
        for p,h in files:
            if hashlib.sha256(p.read_bytes()).hexdigest()!=h:raise ValueError('Stale decoration lab '+str(p))
        if not report['browser_passed'] or not report['text_preserved'] or report['wechat_verified']:raise ValueError('Invalid decoration lab check')
    validation=json.loads((DATA.parent/'theme-validation.json').read_text())
    if len(validation['structure_checks'])!=len(rows):raise ValueError('Missing structure checks')
    for r in validation['structure_checks']:
        p=ROOT/'assets/theme-studies/rendered'/r['id']/'article.html'
        if not r['isValid'] or hashlib.sha256(p.read_bytes()).hexdigest()!=r['article_sha256']:raise ValueError('Stale structure result '+r['id'])

def build():
    rows=themes();cards=[];md=[];e=html.escape
    for r in rows:
        ex=r['example'];src=relative(r['source_html'],GALLERY);article=relative(ex['article'],GALLERY);preview=relative(ex['preview_html'],GALLERY)
        screenshots={w:relative(p,GALLERY) for w,p in ex['screenshots'].items()}
        meta=' '.join([r['id'],r['name'],*r['keywords'],*r['colors'],*r['moods'],r['composition_name']])
        dots=''.join(f'<i style="background:{v}" title="{e(k)} {v}"></i>' for k,v in r['palette'].items())
        links=' · '.join(f'<a href="{p}">{w}px</a>' for w,p in screenshots.items())
        cards.append(f'''<article data-search="{e(meta)}" data-category="{e(r['category'])}" data-colors="{e(' '.join(r['colors']))}" data-moods="{e(' '.join(r['moods']))}"><a class="image" href="{preview}"><img loading="lazy" src="{screenshots['390']}" alt="{e(r['name'])}手机预览"></a><div class="caption"><p class="eyebrow">{r['number']:03d} / {e(r['category'])} / {e(r['composition_name'])}</p><h2>{e(r['name'])}</h2><div class="swatches">{dots}</div><p>{e(r['aesthetic_thesis'])}</p><p><a href="{preview}">完整预览</a> · <a href="{src}">SVG 源稿</a> · <a href="{article}">可编辑正文</a></p><p>{links}</p><code>{e(r['id'])}</code></div></article>''')
        md.append(f"| {r['number']:03d} | {r['name']} | `{r['id']}` | {r['composition_name']} | [预览]({relative(ex['preview_html'],CATALOG)}) · [源码]({relative(r['source_html'],CATALOG)}) |")
    category_options=''.join(f'<option>{e(c)}</option>' for c in dict.fromkeys(r['category'] for r in rows))
    colors=sorted({c for r in rows for c in r['colors']});moods=sorted({m for r in rows for m in r['moods']})
    color_options=''.join(f'<option>{e(c)}</option>' for c in colors);mood_options=''.join(f'<option>{e(m)}</option>' for m in moods)
    page='''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>100 个主题方向 · WeChat MP Layout</title><style>
*{box-sizing:border-box}body{margin:0;background:#f3f1ec;color:#292f30;font:15px/1.7 -apple-system,BlinkMacSystemFont,"PingFang SC",sans-serif}main{max-width:1480px;margin:auto;padding:46px 24px 70px}header{max-width:860px;margin-bottom:28px}h1{font-size:clamp(28px,5vw,52px);line-height:1.25;margin:12px 0 24px;font-weight:650}a{color:#315d65;text-underline-offset:3px}.eyebrow,code{font-size:11px;letter-spacing:.05em;color:#667171}.filters{position:sticky;top:0;z-index:2;display:flex;gap:10px;flex-wrap:wrap;padding:15px 0;background:#f3f1ecf5;border-bottom:1px solid #d8dad6;margin-bottom:24px}input,select{font:inherit;padding:8px 10px;border:1px solid #c5ccc8;border-radius:4px;background:#fff;color:#293637}input{flex:1;min-width:180px}#count{align-self:center;padding:0 10px}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,290px),1fr));gap:22px;align-items:start}article{background:#fff;border:1px solid #daddd7;border-radius:6px;overflow:hidden}article[hidden]{display:none}.image{display:block;height:395px;overflow:hidden;background:#e1e6e2;padding:14px 20px 0}.image img{width:100%;height:auto;display:block;box-shadow:0 3px 14px #0001}.caption{padding:16px 21px 22px}.caption p{font-size:13px;margin:11px 0}h2{font-size:20px;line-height:1.45;margin:6px 0 13px}.swatches{display:flex;gap:7px}.swatches i{width:21px;height:21px;border-radius:50%;border:1px solid #0002}.note{font-size:13px;color:#63716b}footer{margin-top:40px;font-size:13px;color:#63716b}
</style></head><body><main><header><div class="eyebrow">WECHAT MP LAYOUT / TOPIC × COLOR × COMPOSITION</div><h1>100 个主题方向</h1><p>节气、节日、事件、季节、物象与色彩，共用可变的构图语言。每个方向都有完整正文、可编辑源稿和三种手机宽度预览。</p><p class="note">按题材、色系和气质筛选，选择适合正文的构图，再替换文字与图片。</p><p><a href="../../references/aesthetics/themes-guide.md">Agent 调用与变形</a> · <a href="../decoration-studies/index.html">28 种标题细部</a> · <a href="../style-studies/index.html">24 组构图练习</a></p></header>
<div class="filters"><input id="q" type="search" aria-label="搜索主题、物象或气质" placeholder="搜索主题、物象或气质"><select id="category" aria-label="分类"><option value="">所有分类</option>'''+category_options+'''</select><select id="color" aria-label="色系"><option value="">所有色系</option>'''+color_options+'''</select><select id="mood" aria-label="气质"><option value="">所有气质</option>'''+mood_options+'''</select><span id="count" aria-live="polite">100 / 100</span></div><section class="grid">'''+''.join(cards)+'''</section><footer>示例采用通用练习文案与原创程序装饰。正文保持文字，静态装饰单独成图。微信兼容性须另在目标编辑器与手机中确认。</footer></main><script>
const fields=['q','category','color','mood'].map(id=>document.getElementById(id)),cards=[...document.querySelectorAll('article')];
function filter(){const [q,c,color,mood]=fields.map(f=>f.value.trim().toLowerCase());let count=0;for(const card of cards){const show=q.split(/\\s+/).every(t=>card.dataset.search.toLowerCase().includes(t))&&(!c||card.dataset.category===c)&&(!color||card.dataset.colors.split(' ').includes(color))&&(!mood||card.dataset.moods.split(' ').includes(mood));card.hidden=!show;if(show)count++;}document.getElementById('count').textContent=`${count} / 100`;}
fields.forEach(f=>f.addEventListener('input',filter));
</script></body></html>\n'''
    catalog='''# 100 个主题方向

这是一层题材与色彩设计方案；[24 组构图练习](catalog.md)是另一层构造研究，不重复计入这 100 个。默认先用 `layout_query.py --themes` 检索，不必把整个 JSON 读进上下文。

[筛选画廊](../../assets/theme-studies/index.html) · [28 种标题练习](../../assets/decoration-studies/index.html) · [调用与变形](themes-guide.md) · [颜色关系](color-systems.md)

| 序号 | 主题 | ID | 构图 | 文件 |
| --- | --- | --- | --- | --- |
'''+ '\n'.join(md)+'\n\n案例目录中的 `checks.json` 记录源稿、正文、截图哈希与浏览器检查；审美审阅范围另见 `theme-validation.json`，不自动授予审美或微信兼容认可。\n'
    return {GALLERY:page.replace('100 个', f'{len(rows)} 个').replace('100 / 100', f'{len(rows)} / {len(rows)}').replace(' / 100`', f' / {len(rows)}`'),CATALOG:catalog.replace('100 个', f'{len(rows)} 个')}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--check',action='store_true');args=p.parse_args()
    check_integrity()
    for path,content in build().items():
        if args.check:
            if not path.exists() or path.read_text()!=content:raise SystemExit('Stale theme catalog '+str(path))
        else:path.write_text(content)
    print('100 theme cases and catalog are current.')
if __name__=='__main__':main()
