#!/usr/bin/env python3
"""24 editable art-direction studies. Each composition is an independent starting point.

Use --id + --content JSON to bind real prose, or --all for the practice collection.
Generated inline HTML must still pass wechat.py render/preview before delivery.
"""
import argparse
import html
import json
import math
import random
import re
from pathlib import Path
from ornaments import svg_ornament
from heading_designs import hero_heading, section_heading

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'references/aesthetics/styles.json'
SERIF='"Songti SC","STSong",Georgia,serif'
SANS='-apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",sans-serif'
MONO='"SFMono-Regular",Consolas,monospace'
def e(s):return html.escape(str(s),quote=True).replace('\n','<br>')
def tag(name,body,style=''):return f'<{name} style="{html.escape(style,quote=True)}">{body}</{name}>'
def box(body,style=''):return tag('section',body,'box-sizing:border-box;'+style)
def p(text,style=''):return tag('p',e(text),'margin:0;overflow-wrap:anywhere;'+style)
def h(text,style=''):return tag('h1',e(text),'margin:0;font-size:36px;line-height:1.3;letter-spacing:-.7px;overflow-wrap:anywhere;'+style)
def label(text,style=''):return p(text,'font-size:10px;letter-spacing:1.5px;line-height:1.7;'+style)
def line(color,style=''):return box('',f'border-top:1px solid {color};'+style)
def gap(n):return box('',f'height:{n}px')
def row(items,weights=None,g=16,align='flex-start'):
    weights=weights or [1]*len(items)
    return box(''.join(box(x,f'min-width:0;flex:{weights[i]} 1 0%;margin-right:{g if i<len(items)-1 else 0}px') for i,x in enumerate(items)),f'display:flex;align-items:{align}')
def svg(body,w=360,he=220):return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {he}" aria-hidden="true" focusable="false" style="display:block;width:100%;height:auto">{body}</svg>'
def art(kind,c,seed=3):
    ink,accent,paper=c['ink'],c['accent'],c['paper'];rng=random.Random(seed)
    if kind=='mountains':
        shapes=''
        for i in range(6):
            y=45+i*25;points=' '.join(f'{x},{y+math.sin(x/65+i)*18+rng.uniform(-6,6):.1f}' for x in range(0,361,15))
            shapes+=f'<polygon points="0,220 {points} 360,220" fill="{ink}" opacity="{.045+i*.021:.3f}"/>'
        return svg(shapes+f'<circle cx="286" cy="41" r="18" fill="{accent}" opacity=".7"/>')
    if kind=='deco':
        lines=''.join(f'<path d="M180 172L{180+145*math.cos(i*math.pi/12):.1f} {172-145*math.sin(i*math.pi/12):.1f}" stroke="{accent}" stroke-width=".6"/>' for i in range(13))
        return svg(f'<path d="M26 175V85L88 25H272L334 85V175Z M40 162V90L94 39H266L320 90V162Z" fill="none" stroke="{accent}"/>'+lines+f'<circle cx="180" cy="172" r="22" fill="{paper}" stroke="{accent}"/>',360,190)
    if kind=='riso':
        dots=''.join(f'<circle cx="{x}" cy="{y}" r="1" fill="{ink}" opacity=".4"/>' for x in range(16,345,8) for y in range(15,205,8) if (x-220)**2+(y-100)**2<6000)
        return svg(f'<circle cx="136" cy="104" r="83" fill="{accent}"/><circle cx="146" cy="108" r="83" fill="none" stroke="{ink}" stroke-width="1.2"/><path d="M218 22L345 196H91Z" fill="{ink}" opacity=".72"/>'+dots)
    if kind=='coast':
        curves=''.join(f'<path d="M-10 {60+i*15}C70 {i*10-20} 154 {190-i*8} 370 {35+i*18}" fill="none" stroke="{ink}" stroke-width="{.6+i*.1}" opacity=".45"/>' for i in range(9))
        return svg(f'<circle cx="278" cy="63" r="40" fill="{accent}" opacity=".45"/>'+curves)
    if kind=='cut-paper':
        return svg(f'<path d="M10 200L26 52L109 31L161 86L129 211Z" fill="{accent}"/><path d="M139 220L133 103L213 37L318 56L348 220Z" fill="{ink}"/><circle cx="267" cy="80" r="43" fill="{paper}"/><path d="M30 205L275 11M39 215L284 21" fill="none" stroke="{paper}" stroke-width="2"/>')
    if kind=='blueprint':
        return svg(f'<path d="M60 173V75L154 25L297 76V174L203 213Z M60 75L203 121L297 76 M203 121V213 M154 25V121L60 173 M154 121L297 174 M22 75V173 M14 75H30 M14 173H30 M60 232H298" stroke="{ink}" fill="none" stroke-width=".8"/><circle cx="203" cy="121" r="47" fill="none" stroke="{accent}" stroke-width=".65"/><path d="M0 121H360 M203 0V248" stroke="{ink}" stroke-dasharray="3 6" stroke-width=".4"/>',360,250)
    if kind=='ribbon':
        return svg(''.join(f'<path d="M-20 {25+i*11}C110 {180-i*8} 164 {-30+i*8} 380 {100+i*12}" stroke="{accent if i%2 else ink}" stroke-width="8" opacity="{.18+i*.055}" fill="none"/>' for i in range(9)))
    if kind=='night':
        dots=''.join(f'<circle cx="{rng.randrange(10,350)}" cy="{rng.randrange(10,210)}" r="{rng.choice([.6,.8,1.2,1.8])}" fill="{ink}" opacity="{rng.uniform(.3,.9):.2f}"/>' for i in range(65))
        return svg(dots+f'<circle cx="252" cy="100" r="56" fill="{accent}"/><circle cx="272" cy="88" r="51" fill="{paper}"/><path d="M23 172L93 103L165 152L239 43" fill="none" stroke="{ink}" opacity=".25"/>')
    if kind=='architecture':
        paths=''.join(f'<path d="M{36+i*11} 210V100A{144-i*11} {85-i*5} 0 0 1 {324-i*11} 100V210" fill="none" stroke="{ink}" stroke-width=".7"/>' for i in range(8))
        return svg(paths+f'<rect x="21" y="155" width="44" height="64" fill="{accent}"/><path d="M0 218H360 M180 0V220" stroke="{ink}" opacity=".2" stroke-width=".5"/>')
    if kind=='mobile':
        return svg(f'<path d="M180 0V35M70 35H294M70 35V97M294 35V81M180 35V141" stroke="{ink}" fill="none"/><circle cx="70" cy="127" r="31" fill="{accent}"/><path d="M259 85H328L294 145Z" fill="{ink}"/><path d="M134 141H226V190H134Z" rx="3" fill="{accent}" opacity=".45"/><circle cx="180" cy="35" r="4" fill="{ink}"/>')
    if kind=='checker':
        return svg(''.join(f'<rect x="{x*30}" y="{y*30}" width="30" height="30" fill="{ink if (x+y)%2 else paper}"/>' for x in range(12) for y in range(2)),360,60)
    if kind=='film':
        holes=''.join(f'<rect x="{x}" y="4" width="9" height="6" fill="{paper}"/><rect x="{x}" y="210" width="9" height="6" fill="{paper}"/>' for x in range(9,350,20))
        panels=''
        for i in range(3):
            x=8+i*117;panels+=f'<rect x="{x}" y="20" width="110" height="180" fill="{accent}" opacity="{.9-i*.22}"/><circle cx="{x+60}" cy="83" r="31" fill="{paper}"/><path d="M{x} 193L{x+55} 101L{x+110} 193Z" fill="{ink}" opacity=".6"/>'
        return svg(f'<rect width="360" height="220" fill="{ink}"/>'+holes+panels)
    raise ValueError('Unknown art '+kind)

def render_style(style_id,content=None,palette=None):
    records=json.loads(DATA.read_text())['styles'];r=next((x for x in records if x['id']==style_id),None)
    if r is None:raise ValueError('Unknown style '+style_id)
    d=dict(r['demo']);d.update(content or {});c=dict(r['palette']);c.update(palette or {})
    for key in ('ink','accent','paper','muted'):
        if not re.fullmatch(r'#[0-9a-fA-F]{6}',c[key]):raise ValueError('Palette values must be six-digit hex colors')
    for key in ('kicker','title','dek','quote','endnote'):
        if not isinstance(d[key],str):raise ValueError(key+' must be text')
    if not isinstance(d['sections'],list) or not d['sections']:raise ValueError('sections must be a nonempty list')
    for section in d['sections']:
        if not isinstance(section,dict) or not all(isinstance(section.get(k),str) for k in ['title','body']):raise ValueError('Every section needs title and body strings')
    ink,ac,paper,mut=[c[k] for k in ('ink','accent','paper','muted')]
    kicker=label(d['kicker'],f'color:{mut}');title=hero_heading(style_id,d['title'],c);dek=p(d['dek'],'font-size:14px;line-height:1.9');quote=p(d['quote'],f'font-size:21px;line-height:1.65;font-family:{SERIF}')
    def sections(mode='plain'):
        out=''
        for i,s in enumerate(d['sections']):
            heading=section_heading(style_id,s['title'],i+1,c)
            text=p(s['body'],'font-size:14px;line-height:2;')
            out+=box(heading+text,'margin-top:30px')
        return out
    base=f'font-family:{SANS};font-size:14px;line-height:1.8;color:{ink};background:{paper};padding:24px 22px;overflow-wrap:anywhere;'
    if style_id=='botanical-observation':
        branch=svg_ornament('botanical',ink=ink,accent=ac,paper=paper,namespace='stylebot')
        if len(d['title'].replace('\n',''))>14:
            lead=title+gap(18)+row([dek,branch],[2.5,1],12)
        else:
            lead=row([title+gap(15)+dek,branch],[1.45,1],0)
        out=kicker+gap(34)+lead+sections('margin')+gap(28)+box(quote,f'border-top:1px solid {ac};border-bottom:1px solid {ac};padding:23px 9px')
    elif style_id=='kinetic-workshop':
        out=row([kicker,box(label('一起动手'),f'background:{ac};padding:3px 8px;transform:rotate(-3deg)')],[3,1],8)+gap(24)+title+gap(22)+row([svg_ornament('sunburst',ink=ink,accent=ac,paper=paper),dek],[1,3])+box(sections('index'),f'background-image:linear-gradient({mut}22 1px,transparent 1px),linear-gradient(90deg,{mut}22 1px,transparent 1px);background-size:18px 18px;padding:0 14px 18px')+gap(25)+box(quote,f'background:{ac};padding:20px;border-bottom:3px solid {ink}')
    elif style_id=='precision-research':
        out=kicker+gap(32)+title+gap(22)+dek+gap(20)+svg_ornament('orbit',ink=mut,accent=ac,paper=paper,namespace='styleresearch')
        for i,s in enumerate(d['sections']):
            number=box(p(f'{i+1:02}','font-size:16px;font-weight:700;text-align:center'),f'background:{ac};color:{paper};padding:10px 8px;flex:0 0 auto')
            fold=tag('section','<br>',f'width:10px;height:10px;box-sizing:border-box;border-left:10px solid {mut};border-top:10px solid transparent;font-size:0;line-height:0')
            rest=box(box(fold,f'height:10px;border-bottom:1px solid {mut}')+box(tag('h2',e(s['title']),'font-size:18px;line-height:1.6;margin:0'),'padding:4px 8px'), 'min-width:0;flex:1')
            head=box(box('',f'width:14px;flex:0 0 14px;border-top:1px solid {mut};margin-top:10px')+number+rest,'display:flex;align-items:flex-start')
            out+=gap(25)+head+gap(15)+p(s['body'],'line-height:2')
        out+=gap(28)+box(quote,f'border-left:1px solid {mut};padding-left:16px;color:{ac}')
    elif style_id=='swiss-signal':
        out=row([label('01',f'font-size:68px;font-weight:800;line-height:1;color:{ac}'),kicker],[1,1.6],20)+gap(35)+hero_heading(style_id,d['title'],c)+gap(25)+box(dek,f'border-left:7px solid {ac};padding-left:16px')+sections('rule')+gap(26)+row([box('',f'height:45px;background:{ac}'),quote],[1,5])
    elif style_id=='literary-vertical':
        short=len(d['title'].replace('\n',''))<=12
        vertical=p(d['title'].replace('\n','') if short else '书页',f'writing-mode:vertical-rl;font-family:{SERIF};font-size:30px;line-height:1.65;letter-spacing:3px;border-top:1px solid {ac};border-bottom:1px solid {mut};padding:12px 0;')
        if not short:dek=hero_heading(style_id,d['title'],c)+gap(18)+dek
        out=kicker+gap(32)+row([box(vertical,'display:flex;justify-content:center'),box(dek+gap(18)+box(label('札\n记','letter-spacing:2px;font-size:12px;line-height:1.4'),f'color:{ac};border:1px solid {ac};padding:5px;width:30px'),f'border-left:1px solid {mut};padding-left:19px')],[1,1.5] if short else [1,5.5],22 if short else 16)+gap(20)+sections('plain')+gap(30)+box(quote,f'font-family:{SERIF};padding-left:30px;border-left:2px solid {ac}')
    elif style_id=='ink-landscape':
        out=kicker+gap(30)+hero_heading(style_id,d['title'],c)+gap(20)+dek+art('mountains',c)+sections('margin')+gap(32)+box(quote,f'text-align:center;font-family:{SERIF};padding:10px 15px')
    elif style_id=='art-deco-invitation':
        out=box(kicker+gap(18)+art('deco',c)+gap(22)+hero_heading(style_id,d['title'],c)+gap(22)+dek,f'border:1px solid {ac};padding:16px;text-align:center')+sections('rule')+gap(30)+box(quote,'text-align:center;padding:18px')
    elif style_id=='neo-brutalist':
        out=box(kicker,f'background:{ink};color:{paper};padding:6px 10px')+gap(25)+hero_heading(style_id,d['title'],c)+gap(24)+box(dek,f'background:{ac};border:2px solid {ink};box-shadow:6px 6px 0 {ink};padding:18px')+sections('index')+gap(28)+row([p('↗','font-size:65px;line-height:1'),box(quote,f'border:2px solid {ink};padding:16px')],[1,4])
    elif style_id=='risograph-poster':
        out=row([kicker,label('● / ●',f'color:{ac};text-align:right')],[3,1])+gap(28)+hero_heading(style_id,d['title'],c)+art('riso',c)+dek+sections('margin')+gap(28)+box(quote,f'border-bottom:5px solid {ac};padding-bottom:20px')
    elif style_id=='archive-folder':
        out=box(label('FIELD / ARCHIVE',f'color:{paper}'),f'background:{ink};width:64%;padding:7px 12px;border-radius:9px 12px 0 0')+box(kicker+gap(25)+hero_heading(style_id,d['title'],c)+gap(20)+dek,f'border:1px solid {ink};padding:22px 18px;background:#FBF8EE')+gap(18)+row([label('索引\nⅠ — Ⅱ',f'color:{ac}'),label('观察 / 线索 / 记录',f'color:{mut}')],[1,3])+sections('rule')+gap(25)+box(quote,f'border:1px dashed {ac};padding:20px;transform:rotate(-1deg)')
    elif style_id=='correspondence':
        stripe=f'repeating-linear-gradient(135deg,{ac} 0px,{ac} 8px,{paper} 8px,{paper} 16px,{ink} 16px,{ink} 24px,{paper} 24px,{paper} 32px)'
        out=box('',f'height:6px;background-image:{stripe}')+gap(25)+row([kicker,box(label('来\n信','text-align:center;letter-spacing:3px'),f'border:1px dashed {ac};padding:8px')],[4,1])+gap(22)+hero_heading(style_id,d['title'],c)+gap(22)+dek+sections('plain')+gap(30)+box(quote,f'font-family:{SERIF};text-align:right;border-top:1px solid {mut};padding-top:18px')
    elif style_id=='film-contact-sheet':
        out=row([kicker,label('◉ REC',f'color:{ac};text-align:right')],[3,1])+gap(30)+title+gap(20)+dek+gap(25)+art('film',{'ink':ac,'accent':mut,'paper':paper})+label('FRAME / 01 — 03 · 抽象画面练习',f'color:{mut};margin-top:8px')+sections('rule')+gap(28)+box(quote,f'border-left:3px solid {ac};padding-left:20px')
    elif style_id=='museum-label':
        out=kicker+gap(32)+art('cut-paper',c)+row([label('Ⅰ\n形态研究',f'color:{mut}'),box(label('独立绘制的抽象构图'),f'padding:10px 0 10px 15px;border-left:1px solid {mut}')],[1,3],10)+gap(34)+hero_heading(style_id,d['title'],c)+gap(20)+dek+sections('margin')+gap(30)+box(quote,'padding-left:44px')
    elif style_id=='blueprint-field':
        base+='background-image:linear-gradient(#FFFFFF0D 1px,transparent 1px),linear-gradient(90deg,#FFFFFF0D 1px,transparent 1px);background-size:20px 20px;'
        out=row([kicker,label('＋',f'text-align:right;color:{ac}')],[4,1])+gap(25)+title+gap(15)+dek+art('blueprint',c)+label('CONCEPT DRAWING / 非实测图纸',f'color:{mut}')+sections('rule')+gap(25)+box(quote,f'border:1px dashed {ac};padding:15px')
    elif style_id=='chromatic-ribbon':
        out=kicker+gap(30)+hero_heading(style_id,d['title'],c)+gap(22)+dek+art('ribbon',c)+sections('index')+gap(25)+box(quote,f'border-left:4px solid {ac};padding:14px;background-image:linear-gradient(110deg,{ac}18,{paper})')
    elif style_id=='pop-checkerboard':
        out=art('checker',c)+gap(25)+box(kicker,f'display:inline-block;border:1px solid {ink};padding:4px 10px;transform:rotate(-2deg)')+gap(20)+hero_heading(style_id,d['title'],c)+gap(24)+row([dek,svg_ornament('sunburst',ink=ink,accent=ac,paper=paper)],[3,1],10)+sections('rule')+gap(25)+box(quote,f'background:{ac};padding:20px;border:2px solid {ink};border-radius:26px 3px 26px 3px')
    elif style_id=='coastal-atlas':
        out=kicker+gap(26)+hero_heading(style_id,d['title'],c)+gap(15)+dek+art('coast',c)+sections('margin')+gap(30)+box(quote,f'border-top:1px solid {mut};padding-top:20px;text-align:right')
    elif style_id=='earth-cut-paper':
        out=kicker+gap(26)+row([hero_heading(style_id,d['title'],c),box(label('形态\n与温度'),f'border-left:1px solid {ac};padding-left:10px')],[4,1],12)+art('cut-paper',c)+dek+sections('plain')+gap(26)+box(quote,f'background:{ac};color:{paper};padding:26px 18px;border-radius:0 55px 0 0')
    elif style_id=='monospaced-log':
        base+=f'font-family:{MONO},{SANS};'
        out=row([label('● ● ●',f'color:{ac};letter-spacing:4px'),kicker],[1,3],10)+gap(28)+label('> OPEN NOTE',f'color:{ac}')+gap(12)+hero_heading(style_id,d['title'],c)+gap(22)+box(dek,f'border-left:2px solid {ac};padding-left:16px')+sections('index')+gap(30)+box(p('> '+d['quote'],f'color:{ac};font-size:19px;line-height:1.8'),f'border-top:1px dashed {mut};padding-top:18px')
    elif style_id=='conversation-notes':
        out=kicker+gap(28)+hero_heading(style_id,d['title'],c)+gap(20)+dek
        for i,s in enumerate(d['sections']):
            out+=gap(24)+box(label('提问' if i%2==0 else '回应',f'color:{mut}')+gap(8)+section_heading(style_id,s['title'],i+1,c)+p(s['body'],'line-height:2'),f'background:{ac if i%2==0 else "#FFFFFF"};padding:20px;margin-{ "right" if i%2==0 else "left"}:22px;border-radius:{"0 22px 22px 22px" if i%2==0 else "22px 0 22px 22px"};border:1px solid {mut}55')
        out+=gap(28)+box(quote,'padding:12px 22px;text-align:center')
    elif style_id=='pleated-paper':
        out=kicker+gap(25)+row([box(p('一','font-size:44px;line-height:1'),f'background:{ac};color:{paper};padding:35px 8px;text-align:center'),box(hero_heading(style_id,d['title'],c)+gap(16)+dek,f'background:#FFFFFF;padding:24px 14px;box-shadow:inset 5px 0 10px {mut}22')],[1,5],0)+sections('rule')+gap(30)+box(quote,f'background:linear-gradient(90deg,{paper} 0%,#FFFFFF 48%,{mut}22 50%,#FFFFFF 53%,{paper} 100%);border-top:1px solid {mut};border-bottom:1px solid {mut};padding:25px 14px')
    elif style_id=='night-observatory':
        out=kicker+gap(32)+hero_heading(style_id,d['title'],c)+art('night',c)+dek+sections('margin')+gap(30)+box(quote,f'border-top:1px solid {mut};padding-top:24px;color:{ac}')
    elif style_id=='architectural-grid':
        out=row([kicker,box('',f'background:{ac};height:28px;max-width:28px;margin-left:auto')],[6,1],12)+gap(25)+hero_heading(style_id,d['title'],c)+gap(15)+dek+art('architecture',c)+sections('rule')+gap(28)+row([label('＋',f'color:{ac};font-size:27px'),quote],[1,5],14)
    elif style_id=='playful-mobile':
        out=kicker+art('mobile',c)+hero_heading(style_id,d['title'],c)+gap(18)+box(dek,'text-align:center;padding:0 14px')+sections('margin')+gap(30)+box(quote,f'background:{ac}66;border-radius:70px 70px 15px 15px;padding:24px 22px;text-align:center')
    else:raise ValueError('Missing composition '+style_id)
    out+=gap(35)+line(mut+'55')+gap(12)+label(d['endnote'],f'color:{mut};font-size:10px;letter-spacing:.4px')
    return box(out,base)

def main():
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('--id');a.add_argument('--all',action='store_true');a.add_argument('--content',type=Path);a.add_argument('--out',type=Path);a.add_argument('--list',action='store_true');args=a.parse_args()
    records=json.loads(DATA.read_text())['styles']
    if args.list:print(json.dumps([{k:r[k] for k in ['id','name','fit','signature']} for r in records],ensure_ascii=False,indent=2));return
    if not args.out or (bool(args.id)==bool(args.all)):a.error('Use --id ID or --all, and --out FILE.html or DIR')
    content=json.loads(args.content.read_text()) if args.content else None
    if args.all:
        args.out.mkdir(parents=True,exist_ok=True)
        for r in records:(args.out/(r['id']+'.html')).write_text(render_style(r['id'],content))
        print(f'Wrote {len(records)} editable study sources to {args.out}')
    else:
        args.out.parent.mkdir(parents=True,exist_ok=True);args.out.write_text(render_style(args.id,content));print(args.out)
if __name__=='__main__':main()
