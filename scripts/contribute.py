#!/usr/bin/env python3
"""Build, review and register reusable article design bundles."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
from urllib.parse import urlsplit
from release_audit import scan
from image_host import sources

ROOT=Path(__file__).resolve().parents[1]
GROUPS=('content','visual','technical','delivery','rights')
KINDS=('theme','style','decoration','component')

def read(p):return json.loads(p.read_text())
def write(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def require(condition,message):
    if not condition:raise ValueError(message)
def inventory(bundle):
    paths=[]
    for name in ('source.html','stress.html','manifest.json'):
        p=bundle/name;require(p.is_file() and not p.is_symlink(),f'Missing or linked {name}');paths.append(p)
    for folder in ('assets','builds'):
        require(not (bundle/folder).is_symlink(),'Linked directories are not allowed')
        if (bundle/folder).exists():
            for p in (bundle/folder).rglob('*'):
                require(not p.is_symlink(),'Linked resources are not allowed')
                if p.is_file():paths.append(p)
    return {p.relative_to(bundle).as_posix():sha(p) for p in sorted(paths)}

def check(bundle,ready=False):
    require(not bundle.is_symlink(),'Bundle must be a real directory')
    d=read(bundle/'manifest.json')
    required={'version','id','name','kind','summary','tags','slots','invariants','adaptation','provenance'}
    require(set(d)==required and d['version']==1,'Manifest fields must match contribution schema v1')
    require(bool(re.fullmatch(r'[a-z][a-z0-9]*(?:-[a-z0-9]+)*',d['id'])) and len(d['id'])<=64,'Use a stable lowercase hyphenated ID')
    require(d['kind'] in KINDS,'Unknown contribution kind')
    for key in ('name','summary'):require(isinstance(d[key],str) and d[key].strip(),f'Fill {key}')
    for key in ('tags','slots','invariants','adaptation'):
        require(isinstance(d[key],list) and d[key] and all(isinstance(s,str) and s.strip() for s in d[key]),f'Fill {key}')
    provenance=d['provenance']
    require(set(provenance)=={'method','sources','license','rights_note'},'Declare provenance method, sources, license and rights_note')
    require(provenance['method'] in ('original','independent-reconstruction','licensed-adaptation'),'Unknown provenance method')
    require(provenance['license']=='AGPL-3.0-or-later','Contribution must be distributable under project license; retain upstream notices')
    require(isinstance(provenance['sources'],list),'sources must be a list')
    for url in provenance['sources']:
        parsed=urlsplit(url)
        require(parsed.scheme=='https' and parsed.hostname and not parsed.username and not parsed.query and not parsed.fragment,'Use public canonical source URLs without query credentials')
    require(isinstance(provenance['rights_note'],str) and provenance['rights_note'].strip(),'Record original or licensed assets and code provenance')
    for name in ('source.html','stress.html'):
        for src in sources((bundle/name).read_text()):
            require(not urlsplit(src).scheme and not src.startswith(('/', '\\')), 'Bundle images must use relative local files')
            image=(bundle/src).resolve()
            require(image.is_relative_to(bundle.resolve()) and image.is_file(), 'Image must be inside the bundle')
    files=inventory(bundle)
    for name in files:
        p=bundle/name
        require(p.suffix.lower() in {'.html','.json','.png','.jpg','.jpeg','.webp','.gif','.svg','.txt'},'Unexpected bundle file type')
        data=p.read_bytes()
        require(not scan(name,data),'Private data or secret pattern in bundle; run release audit locally')
        if p.suffix.lower() in {'.png','.jpg','.jpeg','.webp'}:
            if p.suffix.lower()=='.webp':require(b'EXIF' not in data and b'XMP ' not in data, 'Remove photo metadata before public registration')
            require(not any(marker in data for marker in (b'Exif\x00\x00', b'eXIf', b'http://ns.adobe.com/xap/', b'Photoshop 3.0', b'XML:com.adobe.xmp')), 'Remove photo EXIF/IPTC/XMP metadata before public registration')
    if ready:
        require('待' not in d['summary'] and '待' not in provenance['rights_note'], 'Finish the candidate metadata before registration')
        require(sha(bundle/'source.html')!=sha(bundle/'stress.html'),'Stress example must exercise changed content')
        review=read(bundle/'review.json')
        require(review.get('hashes')==files,'Review is stale; rebuild and review the changed bundle')
        for group in GROUPS:
            r=review.get('checks',{}).get(group,{})
            require(r.get('status')=='passed' and isinstance(r.get('observations'),list) and r['observations'] and all(isinstance(x,str) and x.strip() for x in r['observations']),f'Review {group} with concrete observations')
        require(isinstance(review.get('reviewer'),str) and review['reviewer'].strip(),'Record reviewer role or public handle')
        require(review.get('wechat_verified') is False,'Target evidence is recorded separately; import never infers WeChat acceptance')
        for variant in ('default','stress'):
            folder=bundle/'builds'/variant
            render=read(folder/'article.report.json')
            source=bundle/('source.html' if variant=='default' else 'stress.html')
            require(render.get('input_sha256')==sha(source) and render.get('html_sha256')==sha(folder/'article.html'),'Rendered article does not match its source')
            structure=read(folder/'structure.json')
            require(structure.get('sha256')==sha(folder/'article.html'),'Structure evidence is stale')
            require(structure.get('isValid') is True,'Structure check did not pass')
            report=read(folder/'preview'/'preview-report.json')
            require(report.get('passed') is True and report.get('sha256')==sha(folder/'article.preview.html'),'Preview evidence failed or stale')
            require({v['width'] for v in report['views']}=={320,390,430},'Preview all three phone widths')
            for width in (320,390,430):require((folder/'preview'/f'article-{width}-full.png').is_file(),'Missing phone screenshot')
        require(not scan('review.json',(bundle/'review.json').read_bytes()),'Private data in review')
    return d

def build(bundle):
    check(bundle)
    if (bundle/'builds').exists():shutil.rmtree(bundle/'builds')
    (bundle/'review.json').unlink(missing_ok=True)
    for variant,source in [('default','source.html'),('stress','stress.html')]:
        folder=bundle/'builds'/variant
        args=[sys.executable,str(ROOT/'scripts/wechat.py')]
        for command in [
            ['render',str(bundle/source),'--engine','html','--out',str(folder/'article.html')],
            ['validate',str(folder/'article.html'),'--profile','wechat','--out',str(folder/'structure.json')],
            ['preview',str(folder/'article.preview.html'),'--out',str(folder/'preview'),'--widths','320,390,430','--strict']]:
            result=subprocess.run(args+command,capture_output=True,text=True)
            require(result.returncode==0,f'{variant}: {command[0]} failed; inspect its local report')
    write(bundle/'review.json',{'version':1,'hashes':inventory(bundle),'reviewer':'','checks':{g:{'status':'pending','observations':[]} for g in GROUPS},'wechat_verified':False})

def register(bundle,library):
    d=check(bundle,True);dest=library/d['id']
    require(not dest.exists(),'ID already registered; update and review the existing entry explicitly')
    library.mkdir(parents=True,exist_ok=True)
    stage=library/('.'+d['id']+'.tmp');require(not stage.exists(),'Resolve previous incomplete registration first')
    stage.mkdir()
    try:
        for name in [*inventory(bundle),'review.json']:
            p=stage/name;p.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(bundle/name,p)
        check(stage,True);stage.rename(dest)
    finally:
        if stage.exists():shutil.rmtree(stage)
    return dest

def main():
    p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest='command',required=True)
    init=sub.add_parser('init');init.add_argument('--id',required=True);init.add_argument('--out',type=Path,required=True)
    for command in ('build','check'):
        c=sub.add_parser(command);c.add_argument('bundle',type=Path)
        if command=='check':c.add_argument('--ready',action='store_true')
    reg=sub.add_parser('register');reg.add_argument('bundle',type=Path);reg.add_argument('--library',type=Path,default=Path('workspace/library'))
    a=p.parse_args()
    try:
        if a.command=='init':
            require(bool(re.fullmatch(r'[a-z][a-z0-9-]{0,63}',a.id)),'Invalid ID')
            a.out.mkdir(parents=True,exist_ok=False)
            write(a.out/'manifest.json',{'version':1,'id':a.id,'name':'待命名','kind':'style','summary':'待提炼阅读作用','tags':['待提炼'],'slots':['title','body'],'invariants':['待记录构图关系'],'adaptation':['待记录长标题与换图适配'],'provenance':{'method':'independent-reconstruction','sources':[],'license':'AGPL-3.0-or-later','rights_note':'待核对代码与素材来源'}})
            for name,title in [('source.html','示例标题'),('stress.html','用于验证自然换行和内容增长的一段较长示例标题')]:
                (a.out/name).write_text(f'<section style="padding:24px;color:#304B43;"><h1 style="font-size:24px;line-height:1.5">{title}</h1><p style="font-size:15px;line-height:1.8">替换为通用演示文字，并独立实现从参考提炼出的设计关系。</p></section>')
        elif a.command=='build':build(a.bundle)
        elif a.command=='check':check(a.bundle,a.ready)
        else:register(a.bundle,a.library)
        print('Contribution operation completed.')
    except Exception as e:p.exit(1,(str(e) if isinstance(e,ValueError) and not isinstance(e,json.JSONDecodeError) else 'Contribution operation failed; check the local bundle and reports.')+'\n')
if __name__=='__main__':main()
