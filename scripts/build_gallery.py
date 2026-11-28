#!/usr/bin/env python3
"""Build portable case navigation from styles.json; never regenerate evidence."""
import argparse
import html
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'references/aesthetics/styles.json'
GALLERY = ROOT / 'assets/style-studies/index.html'
CATALOG = ROOT / 'references/aesthetics/catalog.md'


def relative(value, destination):
    target = (DATA.parent / value).resolve()
    if not target.is_relative_to(ROOT) or not target.is_file():
        raise ValueError(f'Missing or nonportable case file: {value}')
    return Path(os.path.relpath(target, destination.parent)).as_posix()


def build():
    styles = json.loads(DATA.read_text())['styles']
    cards, rows = [], []
    for style in styles:
        e = html.escape
        example = style['example']
        source = relative(style['source_html'], GALLERY)
        article = relative(example['article'], GALLERY)
        preview = relative(example['preview_html'], GALLERY)
        screenshots = {w: relative(p, GALLERY) for w, p in example['screenshots'].items()}
        links = ' · '.join(f'<a href="{e(p)}">{w}px</a>' for w, p in screenshots.items())
        review = ('<p class="review">开篇标题：已按局部审阅恢复同级完整句式</p>'
                  if 'review' in style['headline_design'] else '')
        cards.append(f'''<article id="{e(style['id'])}">
<a class="image" href="{e(preview)}"><img src="{e(screenshots['390'])}" alt="{e(style['name'])}完整排版预览" loading="lazy"></a>
<div class="caption"><p class="number">{style['number']:02d} / {e(style['id'])}</p>
<h2>{e(style['name'])}</h2><p>{e(style['signature'])}</p>{review}
<p><a href="{e(preview)}">打开样例</a> · <a href="{e(source)}">SVG 源稿</a> · <a href="{e(article)}">可编辑正文</a></p>
<p class="small">手机截图 {links}</p></div></article>''')
        md_preview = relative(example['preview_html'], CATALOG)
        md_image = relative(example['screenshots']['390'], CATALOG)
        md_source = relative(style['source_html'], CATALOG)
        rows.append(f"| {style['number']:02d} · {style['name']} | {style['signature']} | [源码]({md_source}) · [正文预览]({md_preview}) · [手机图]({md_image}) |")
    page = '''<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>WeChat MP Layout · 版式案例</title><style>
*{box-sizing:border-box}body{margin:0;background:#f3f2ed;color:#252b2a;font-family:-apple-system,BlinkMacSystemFont,"PingFang SC",sans-serif;line-height:1.7}
main{max-width:1320px;margin:auto;padding:48px 24px 72px}header{max-width:800px;margin-bottom:36px}h1{font-size:clamp(30px,5vw,54px);letter-spacing:-1px;line-height:1.25;margin:12px 0 20px}
a{color:#286253;text-underline-offset:3px}nav{display:flex;flex-wrap:wrap;gap:8px 20px;margin-top:20px}.eyebrow,.number{font-size:12px;letter-spacing:.08em;color:#68746e}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,280px),1fr));gap:24px;align-items:start}article{background:#fff;border:1px solid #dddeda;border-radius:10px;overflow:hidden}.image{display:block;background:#e5e7e1;padding:16px 20px;height:420px;overflow:hidden}.image img{display:block;width:100%;height:auto;box-shadow:0 3px 14px #0001}.caption{padding:18px 22px 20px}h2{font-size:22px;line-height:1.4;margin:8px 0}.caption p{font-size:13px;margin:9px 0}.caption .small{font-size:12px}.caption .review{color:#7e5821;background:#faf3df;padding:6px 9px;font-size:12px}footer{margin-top:40px;color:#68746e;font-size:13px}
</style></head><body><main><header><p class="eyebrow">WECHAT MP LAYOUT / COMPOSITION STUDIES</p>
<h1>24 次构图练习</h1><p>从文字的语气出发，观察标题、图像、线条与留白之间的关系。每组都保留可修改的源稿与完整手机图，供选择、组合和改造。</p>
<p>先浏览整体构图，再查看源码与三种手机宽度的细节。</p>
<nav><a href="../theme-studies/index.html">100 个主题方向</a><a href="../../references/aesthetics/guide.md">设计方法</a><a href="../../references/aesthetics/practice.md">调用方法</a><a href="previews/overview.png">全部概览</a><a href="previews/title-selected.png">三组标题最终选择</a></nav>
</header><section class="grid">''' + '\n'.join(cards) + '''</section><footer>正文保持为文字，只有静态装饰转为图片。预览使用通用示例文案和原创程序图形，不代表真实活动素材。完整来源与检查范围见 references/aesthetics。</footer></main></body></html>\n'''
    catalog = '''# 版式案例索引

主题与色彩优先检索 [100 个主题方向](theme-catalog.md)。

这 24 组可编辑构图练习支持替换内容、调整配色与组合模块。先看图判断内容与构图是否相合，再按需读源码；方法见[构造指南](guide.md)、[标题规则](headlines.md)和[调用与变形](practice.md)。

[打开 HTML 画廊](../../assets/style-studies/index.html) · [整组概览](../../assets/style-studies/previews/overview.png) · [分组 1](../../assets/style-studies/previews/group-1.png) · [分组 2](../../assets/style-studies/previews/group-2.png) · [分组 3](../../assets/style-studies/previews/group-3.png) · [分组 4](../../assets/style-studies/previews/group-4.png)

| 样例 | 构图关系 | 文件 |
| --- | --- | --- |
''' + '\n'.join(rows) + '''

每组 `rendered/<id>/` 含可编辑正文、相对路径图片包、预览 HTML 与 320/390/430px 三张完整截图。`<id>.html` 是保留 SVG 的源稿；`styles.json` 的 `example` 字段提供机器可读路径。文字槽、色彩和构图可以分别修改，不应把示例元信息带入真实文章。


另外保留三份[原语组合例子](../../assets/aesthetic-examples/)以及[普通活动案例](../general-event-announcement.md)，用于展示不同实现路径。来源研究有 22 组、66 个样本；构造证据库另有 1,437 个来源模板，二者用途和统计范围不同。

`validation.json` 保存这轮研究的浏览器与视觉审阅范围，源码/正文/390px 截图哈希绑定实际文件；长文输入在 `long-content.json`。浏览器通过、图片降级、局部审阅与微信验收是不同证据，当前 `wechat_verified` 均为 false。维护导航运行 `python3 scripts/build_gallery.py`，不要手工修改生成的索引。
'''
    return {GALLERY: page.replace('24 次', f'{len(styles)} 次'), CATALOG: catalog.replace('这 24 组', f'这 {len(styles)} 组')}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    from build_theme_catalog import build as build_themes, check_integrity
    check_integrity()
    for path, content in (build() | build_themes()).items():
        if args.check:
            if not path.exists() or path.read_text() != content:
                raise SystemExit(f'Stale gallery index: {path.relative_to(ROOT)}')
        else:
            path.write_text(content)
    print('Case navigation is current.' if args.check else 'Built HTML gallery and Markdown case index.')


if __name__ == '__main__':
    main()
