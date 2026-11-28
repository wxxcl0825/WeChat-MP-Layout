#!/usr/bin/env python3
"""100 editable theme plans, 18 compositions. Content and color are independent inputs."""
import argparse
import copy
import html
import json
import re
from pathlib import Path
from theme_art import motif_svg
from theme_decor import heading as decorated_heading, divider, accent_card

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'references/aesthetics/themes.json'
SERIF='"Songti SC","STSong","Noto Serif CJK SC",serif'
SANS='-apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",sans-serif'

def text(value):return html.escape(str(value),quote=True).replace('\n','<br>')
def tag(name,body,style=''):return f'<{name} style="{html.escape(style,quote=True)}">{body}</{name}>'
def box(body,style=''):return tag('section',body,'box-sizing:border-box;min-width:0;'+style)
def para(value,style=''):return tag('p',text(value),'margin:0;overflow-wrap:anywhere;'+style) if value else ''
def gap(n):return box('',f'height:{n}px')
def line(c,style=''):return box('',f'border-top:1px solid {c};'+style)
def row(left,right,ratio=(1,1),g=16,align='center'):
    return box(box(left,f'flex:{ratio[0]} 1 0%;margin-right:{g}px')+box(right,f'flex:{ratio[1]} 1 0%'),f'display:flex;align-items:{align};')

def themes():return json.loads(DATA.read_text())['themes']

def validate_content(data):
    if not isinstance(data,dict):raise ValueError('Content must be a JSON object')
    allowed={'kicker','title','dek','sections','quote','endnote','hero_image'}
    if set(data)-allowed:raise ValueError('Unknown content keys: '+', '.join(sorted(set(data)-allowed)))
    if not isinstance(data.get('title'),str) or not data['title'].strip():raise ValueError('A nonempty title is required')
    if not isinstance(data.get('sections'),list) or not data['sections']:raise ValueError('At least one section is required')
    for key in allowed-{'sections','hero_image'}:
        if key in data and not isinstance(data[key],str):raise ValueError(key+' must be text')
    for s in data['sections']:
        if not isinstance(s,dict) or set(s)-{'title','body'} or not all(isinstance(s.get(k),str) for k in ('title','body')):raise ValueError('Every section needs title and body strings')
    im=data.get('hero_image')
    if im is not None:
        if not isinstance(im,dict) or set(im)-{'src','alt','caption'} or not all(isinstance(im.get(k),str) for k in ['src','alt']):raise ValueError('hero_image needs src and alt text')
        src=im['src'].strip()
        if not src or re.search(r'[\x00-\x1f]',src) or (re.match(r'^[a-zA-Z][\w+.-]*:',src) and not src.startswith('https://')) or src.startswith('//'):raise ValueError('Use a local image path or HTTPS URL')
        if 'caption' in im and not isinstance(im['caption'],str):raise ValueError('Image caption must be text')

def render_theme(theme_id,content=None,palette=None):
    r=next((r for r in themes() if r['id']==theme_id),None)
    if r is None:raise ValueError('Unknown theme '+theme_id)
    # Real content replaces demo content completely; no accidental sample endnotes.
    d=copy.deepcopy(r['demo'] if content is None else content);validate_content(d)
    for k in ('kicker','dek','quote','endnote'):d.setdefault(k,'')
    c=dict(r['palette'])
    if palette:
        if set(palette)-set(c):raise ValueError('Palette roles: '+', '.join(c))
        c.update(palette)
    if any(not isinstance(v,str) or not re.fullmatch(r'#[0-9A-Fa-f]{6}',v) for v in c.values()):raise ValueError('Use six-digit hex colors')
    i,a,p,s,m=[c[k] for k in ('ink','accent','paper','secondary','muted')]
    mode=r['composition']; dark=r['dark_hero']; hi,hp=(p,i) if dark else (i,p)
    hc=dict(c,ink=hi,paper=hp)
    art=motif_svg(r['motif'],hc)
    if d.get('hero_image'):
        im=d['hero_image'];art=f'<img src="{html.escape(im["src"],quote=True)}" alt="{html.escape(im["alt"],quote=True)}" style="display:block;width:100%;height:auto">'+para(im.get('caption',''),f'color:{hi};font-size:11px;line-height:1.7;margin-top:8px')
    size=32 if len(d['title'].replace('\n',''))<=14 else 27
    serif=mode in {'side','center','quiet','specimen','window','margin','horizon','folio','gate','letter','contact'}
    family=SERIF if serif else SANS
    title=decorated_heading(r['decoration']['hero'],d['title'],hc,level=1,font_size=min(size,29),family=family,symbol=r['decoration'].get('hero_symbol'))
    kicker=para(d['kicker'],f'font-size:11px;line-height:1.8;letter-spacing:2px;color:{hi};')
    dek=para(d['dek'],f'font-size:13px;line-height:1.95;color:{hi};')
    pad='padding:28px 24px;'
    titleblock=title+gap(17)+dek
    if mode=='side':
        # Restrict a narrow column to a SHORT heading; preserve long sentence rhythm.
        if r.get('decoration') or len(d['title'].replace('\n',''))>8:lead=kicker+gap(24)+title+gap(15)+row(dek,art,(1.7,1),8)
        else:lead=kicker+gap(25)+row(titleblock,art,(1.4,1),4)
        hero=box(lead,pad+'padding-bottom:37px;')
    elif mode=='center':
        hero=box(kicker+box(art,'width:65%;margin:15px auto 22px')+title+gap(18)+dek,pad+'text-align:center;')
    elif mode=='split':
        hero=box(row(box(kicker,'border-left:3px solid '+a+';padding-left:11px'),box('',f'height:12px;background:{s}'),(3,1),20)+gap(30)+title+gap(18)+row(dek,art,(1,1),20),pad)
    elif mode=='diptych':
        hero=box(kicker+gap(23)+title+gap(24)+row(box(art,f'background:{s};padding:8px'),box(dek,'padding:10px 0 10px 12px;border-left:1px solid '+a),(1.2,1),16),pad)
    elif mode=='quiet':
        hero=box(kicker+gap(42)+title+gap(25)+dek+box(art,'margin-top:35px;'),pad+'padding-top:38px;padding-bottom:0;')
    elif mode=='specimen':
        hero=box(box(art,'width:86%;margin:0 auto 20px')+line(a)+gap(15)+kicker+gap(14)+title+gap(14)+dek,pad+'padding-top:13px;')
    elif mode=='window':
        hero=box(kicker+gap(21)+box(art,f'border:1px solid {a};padding:12px 10px;border-radius:110px 110px 0 0;margin:0 22px 25px')+titleblock,pad)
    elif mode=='margin':
        hero=box(row(box(kicker,'writing-mode:vertical-rl;letter-spacing:4px;font-size:11px;'),box(art,'max-width:200px;margin-left:auto;'),(.15,1),10)+gap(18)+titleblock,pad+'border-left:4px solid '+s)
    elif mode=='ledger':
        hero=box(kicker+gap(12)+line(a)+gap(28)+title+gap(24)+row(box(art,f'border-right:1px solid {a};padding-right:12px'),dek,(1,1),20)+gap(13)+line(s),pad)
    elif mode=='horizon':
        hero=box(kicker+box(art,'margin:23px -10px 28px')+titleblock,pad+'padding-top:32px;')
    elif mode=='folio':
        spine=box('',f'width:12px;height:40px;background:{a};margin-bottom:22px')
        hero=box(spine+kicker+gap(17)+title+gap(18)+dek+box(art,'width:81%;margin:10px auto 0'),pad+f'border-left:7px solid {s};')
    elif mode=='gate':
        inner=kicker+box(art,'width:63%;margin:7px auto 22px')+title+gap(22)+dek
        hero=box(box(inner,f'border-left:1px solid {a};border-right:1px solid {a};padding:17px 19px 25px'),pad+'text-align:center;padding-left:18px;padding-right:18px;')
    elif mode=='letter':
        hero=box(row(kicker,box(art,'width:100%'),(1.2,1),30)+gap(22)+title+gap(24)+dek+gap(26)+line(s),pad+'padding-top:33px;')
    elif mode=='banner':
        hero=box(box(kicker+gap(25)+title,'padding:28px 24px;')+box(art,'margin:-8px 0 7px')+box(dek,'padding:0 24px 27px;'),f'border-bottom:5px solid {a}')
    elif mode=='poster':
        hero=box(kicker+gap(24)+title+box(art,'margin:25px 0 23px')+line(hi,'border-top-width:2px')+gap(15)+dek,pad)
    elif mode=='play':
        hero=box(kicker+gap(16)+box(art,'margin:0 6px 19px')+title+gap(18)+dek,pad+f'border-top:9px solid {s};border-bottom:3px solid {a};')
    elif mode=='contact':
        hero=box(kicker+gap(25)+title+gap(24)+box(art,f'padding:11px;background:{s};border-bottom:1px solid {a}')+gap(20)+dek,pad)
    elif mode=='notice':
        hero=box(box(kicker,f'border-top:3px solid {hi};border-bottom:1px solid {hi};padding:6px 0')+gap(26)+title+gap(14)+row(dek,art,(1.2,1),12),pad+f'border-top:14px solid {a};')
    else:raise ValueError('Unknown composition '+mode)
    hero=box(hero,f'background:{hp};color:{hi};')
    body=''
    for n,section in enumerate(d['sections'],1):
        head=decorated_heading(r['decoration']['section'],section['title'],c,level=2,index=n,font_size=18,family=family,symbol=r['decoration'].get('section_symbol'))
        # Multiple paragraphs remain separately editable, including intentional empty lines.
        paragraphs=''.join(para(t.strip(),'font-size:15px;line-height:1.95;margin:0 0 15px;') for t in re.split(r'\n\s*\n',section['body']) if t.strip())
        body+=box(head+gap(17)+paragraphs,'margin-bottom:32px')
    if d['quote']:
        quote=para(d['quote'],f'font-size:19px;line-height:1.75;font-family:{SERIF};')
        body+=divider(r['decoration']['divider'],c,r['decoration'].get('divider_symbol'))+accent_card(quote,r['decoration']['accent_card'],c)
    body+=para(d['endnote'],f'font-size:10px;line-height:1.8;color:{m};margin-top:33px;letter-spacing:1px')
    body=box(body,'padding:30px 24px 34px;')
    return box(hero+body,f'width:100%;font-family:{SANS};background:{p};color:{i};overflow-wrap:anywhere;')+'\n'

def main():
    p=argparse.ArgumentParser(description=__doc__)
    g=p.add_mutually_exclusive_group(required=True);g.add_argument('--id');g.add_argument('--all',action='store_true')
    p.add_argument('--content',type=Path);p.add_argument('--palette',type=Path,help='JSON color role overrides');p.add_argument('--out',type=Path)
    args=p.parse_args()
    if args.all and (args.content or args.palette):p.error('--all is for checked-in demo sources only')
    d=json.loads(args.content.read_text()) if args.content else None
    if d and isinstance(d.get('hero_image'),dict):
        src=d['hero_image'].get('src','')
        if src and not re.match(r'^[a-zA-Z][\w+.-]*:',src):d['hero_image']['src']=str((args.content.parent/src).resolve())
    pal=json.loads(args.palette.read_text()) if args.palette else None
    if args.all:
        out=args.out or ROOT/'assets/theme-studies';out.mkdir(parents=True,exist_ok=True)
        for r in themes():(out/(r['id']+'.html')).write_text(render_theme(r['id']))
        print(f'Built {len(themes())} source studies in {out}')
    else:
        if not args.out:p.error('--out FILE.html is required')
        args.out.parent.mkdir(parents=True,exist_ok=True);args.out.write_text(render_theme(args.id,d,pal));print(args.out)
if __name__=='__main__':main()
