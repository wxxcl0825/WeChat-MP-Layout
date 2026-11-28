#!/usr/bin/env python3
"""Reproduce checked-in theme cases through the shared WeChat CLI. No publication claims."""
import argparse
import concurrent.futures
import hashlib
import json
import re
from pathlib import Path
import shutil
import subprocess
import sys
from theme_render import ROOT, themes, render_theme


def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def run(*args):
    r=subprocess.run([sys.executable,str(ROOT/'scripts/wechat.py'),*map(str,args)],cwd=ROOT,capture_output=True,text=True)
    if r.returncode:raise RuntimeError(r.stderr or r.stdout)
    return json.loads(r.stdout)

def build_case(record):
    tid=record['id'];base=ROOT/'assets/theme-studies';source=base/(tid+'.html')
    source.write_text(render_theme(tid))
    temp=ROOT/'output/theme-build'/tid;temp.mkdir(parents=True,exist_ok=True)
    target=base/'rendered'/tid;target.mkdir(parents=True,exist_ok=True)
    flat=temp/'flat.html'
    flattened=run('flatten-decorations',source,'--out',flat)
    run('render',flat,'--engine','html','--out',target/'article.html')
    used=set(re.findall(r'src="article.assets/([^"]+)"',(target/'article.html').read_text()))
    for asset in (target/'article.assets').glob('*.png'):
        if asset.name not in used:asset.unlink()
    report=run('preview',target/'article.preview.html','--out',temp/'preview','--widths','320,390,430','--strict')
    for v in report['views']:shutil.copy2(v['full'],target/f'preview-{v["width"]}.png')
    checks={'source_sha256':digest(source),'article_sha256':digest(target/'article.html'),'screenshots':{str(w):digest(target/f'preview-{w}.png') for w in [320,390,430]},'browser':report['browser'],'widths':[{'width':v['width'],'height':v['height'],'badImages':v['badImages'],'horizontalOverflow':v['horizontalOverflow'],'fontStatus':v['fontStatus'],'errors':v['errors']} for v in report['views']],'text_preserved':flattened['text_preserved'],'browser_passed':report['passed'],'visual_review':'pending','wechat_verified':False}
    (target/'checks.json').write_text(json.dumps(checks,ensure_ascii=False,indent=2)+'\n')
    # Runtime reports include machine-local paths. Keep them in output, not the portable case.
    shutil.move(target/'article.report.json',temp/'render-report.json')
    return tid

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--ids',nargs='*');p.add_argument('--jobs',type=int,default=2)
    args=p.parse_args();rows=themes()
    if args.ids:
        unknown=set(args.ids)-{r['id'] for r in rows}
        if unknown:p.error('Unknown IDs: '+', '.join(sorted(unknown)))
        rows=[r for r in rows if r['id'] in args.ids]
    if not 1<=args.jobs<=6:p.error('--jobs must be 1–6')
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.jobs) as pool:
        tasks={pool.submit(build_case,r):r['id'] for r in rows}
        for n,f in enumerate(concurrent.futures.as_completed(tasks),1):print(f'{n}/{len(rows)} {f.result()}',flush=True)
if __name__=='__main__':main()
