#!/usr/bin/env python3
"""Build a repeatable short/long-title laboratory for all decoration treatments."""
import argparse
import json
from pathlib import Path
import shutil
from theme_render import ROOT
from theme_decor import heading, box, accent_card

def build(out):
    specs=json.loads((ROOT/'references/aesthetics/decorations.json').read_text())['recipes']
    palette={'ink':'#304B43','accent':'#6F9384','paper':'#FBF8F0','secondary':'#D4B99C','muted':'#687C73'}
    for page in range(4):
        markup=''
        for r in specs[page*7:page*7+7]:
            label=f'<p style="font:11px/1.8 sans-serif;color:#65736e;margin:0 0 22px">{r["id"]} · {r["name"]}</p>'
            short=heading(r['id'],'留住一页春色',palette,1,font_size=27)
            long=heading(r['id'],'在四季变化与日常细节中，留住值得认真阅读的每一段故事',palette,1,font_size=27)
            section=heading(r['id'],'让内容自然展开',palette,2,index=2,font_size=18)
            markup+=box(label+short+box('', 'height:30px')+long+box('', 'height:30px')+section,'padding:32px 24px;border-bottom:1px solid #d4ddd6;background:#FBF8F0;')
        (out/f'decoration-{page+1}.html').write_text(markup)
    links=''.join(f'<li>第 {n} 组：<a href="decoration-{n}.html">源稿</a> · <a href="rendered/{n}/article.preview.html">完整练习</a> · <a href="rendered/{n}/preview-320.png">320px</a> · <a href="rendered/{n}/preview-390.png">390px</a> · <a href="rendered/{n}/preview-430.png">430px</a></li>' for n in range(1,5))
    (out/'index.html').write_text('<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>28 种标题构造练习</title><style>body{max-width:1100px;margin:40px auto;padding:0 24px;background:#f5f3ed;color:#304b43;font:16px/1.8 sans-serif}img{width:100%}a{color:#315f63}</style><h1>28 种标题构造练习</h1><p>每种构造都检查短题、长题和节题。长题用于观察空间边界，不代表所有构造都适合长标题；先读配方中的 selection.long_title 再改造。</p><p><a href="../../references/aesthetics/decoration-craft.md">装饰构造关系</a> · <a href="../theme-studies/index.html">100 个主题</a></p><ol>'+links+'</ol><img src="../theme-studies/previews/title-details.png" alt="28 种标题构造概览"><p>正文为可编辑文字。浏览器与结构检查不等于微信端验收，也不等于用户审美认可。</p></html>\n')
    return 4

def preview(out):
    from build_theme_cases import run, digest
    for n in range(1,5):
        source=out/f'decoration-{n}.html'
        temp=ROOT/'output/decoration-build'/str(n);temp.mkdir(parents=True,exist_ok=True)
        dest=out/'rendered'/str(n);dest.mkdir(parents=True,exist_ok=True)
        flat=temp/'flat.html'
        flattened=run('flatten-decorations',source,'--out',flat)
        run('render',flat,'--engine','html','--out',dest/'article.html')
        result=run('preview',dest/'article.preview.html','--out',temp/'preview','--widths','320,390,430','--strict')
        for v in result['views']:shutil.copy2(v['full'],dest/f'preview-{v["width"]}.png')
        report={'source_sha256':digest(source),'article_sha256':digest(dest/'article.html'),'screenshots':{str(w):digest(dest/f'preview-{w}.png') for w in [320,390,430]},'browser_passed':result['passed'],'text_preserved':flattened['text_preserved'],'wechat_verified':False}
        (dest/'checks.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
        shutil.move(dest/'article.report.json',temp/'render-report.json')
        print('Previewed decoration lab',n,flush=True)

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',type=Path,required=True);p.add_argument('--preview',action='store_true');a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True);print('Built',build(a.out),'decoration lab pages',flush=True)
    if a.preview:preview(a.out)
if __name__=='__main__':main()
