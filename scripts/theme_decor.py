"""Editable decoration relationships: attachment, overlap, interruption and material.

Each treatment is tied to measured reference specimens in decorations.json. Exact
assets are original. Text is never rasterized, clipped, outlined-only or duplicated.
"""
import html

TREATMENTS=('leaf-seam','snow-corner','inset-paper','folded-strip','offset-stroke','capsule-index','split-rail','hollow-index','diamond-index','bracket-dots','wave-baseline','book-fold','spine-notch','seal-label','gradient-tab','taped-note','perforated-ticket','cut-corners','overline-window','ribbon-tail','checker-edge','arch-tab','shadow-type','outline-type','chromatic-type','orbital-axis','quote-frame','hairline-poem')
SYMBOLS=('leaf','snow','star','book','wave','ribbon','arc','sun','dew','cloud','moon','firefly','flower','plum','grain','pine','lotus','ginkgo','bamboo')

def esc(v):return html.escape(str(v),quote=True)
def el(tag,body,style=''):return f'<{tag} style="{esc(style)}">{body}</{tag}>'
def box(body='',style=''):return el('section',body,'box-sizing:border-box;min-width:0;'+style)
def row(parts,style=''):return box(''.join(parts),'display:flex;align-items:center;'+style)
def line(c,style=''):return box('',f'border-top:1px solid {c};'+style)
def blend(a,b,t):return '#'+''.join(f'{round(int(a[n:n+2],16)*(1-t)+int(b[n:n+2],16)*t):02x}' for n in [1,3,5])
def mark(kind,c,w=38):
    if kind not in SYMBOLS:raise ValueError('Unknown decoration symbol '+kind)
    i,a,p,s=[c[k] for k in ('ink','accent','paper','secondary')]
    if kind=='leaf':b=f'<path d="M2 31Q22 25 35 4M16 23Q2 9 13 8Q26 7 21 18M25 15Q24 0 37 3Q42 14 25 15" fill="none" stroke="{a}" stroke-width="1.1"/>'
    elif kind=='snow':
        b=''.join(f'<path transform="rotate({n} 23 20)" d="M23 20V3M23 11L18 6M23 11L28 6" stroke="{a}" fill="none" stroke-width="1.3"/>' for n in range(0,360,60))
    elif kind=='star':b=f'<path d="M24 1L27 16L44 20L27 23L24 39L21 23L4 20L21 16Z" fill="{s}"/><path d="M24 9V31M12 20H36" stroke="{a}" stroke-width=".5"/>'
    elif kind=='book':b=f'<path d="M2 11Q14 5 23 16Q33 5 46 11M2 15Q14 9 23 20Q33 9 46 15M2 19Q14 13 23 24Q33 13 46 19" stroke="{a}" fill="none" stroke-width="1"/>'
    elif kind=='wave':b=f'<path d="M0 19Q6 9 12 19T24 19T36 19T48 19M0 25Q6 15 12 25T24 25T36 25T48 25" stroke="{a}" fill="none" stroke-width="1"/>'
    elif kind=='ribbon':b=f'<path d="M10 34Q29 13 21 5Q12 0 11 10Q11 24 40 32M22 6Q37 5 27 21L13 36" stroke="{a}" fill="none" stroke-width="4"/>'
    elif kind=='sun':
        b=f'<circle cx="24" cy="20" r="8" fill="none" stroke="{a}"/>'+''.join(f'<path transform="rotate({n} 24 20)" d="M24 3V8" stroke="{a}"/>' for n in range(0,360,45))
    elif kind=='dew':b=f'<path d="M24 3C20 11 12 18 12 25A12 12 0 0 0 36 25C36 18 28 11 24 3Z" fill="none" stroke="{a}"/><path d="M17 25Q17 31 23 32" fill="none" stroke="{s}" stroke-width="2"/>'
    elif kind=='cloud':b=f'<path d="M11 29C-1 29 1 14 12 15C12 3 30 1 34 15C48 9 52 29 38 29Z" fill="none" stroke="{a}"/><path d="M17 34H33" stroke="{s}"/>'
    elif kind=='moon':b=f'<path d="M29 3A17 17 0 1 0 40 29A17 17 0 0 1 29 3Z" fill="{s}"/><circle cx="38" cy="8" r="1.4" fill="{a}"/>'
    elif kind=='firefly':b=f'<circle cx="24" cy="23" r="11" fill="{s}" opacity=".22"/><ellipse cx="24" cy="24" rx="3" ry="6" fill="{a}"/><path d="M22 21C5 22 12 5 22 18M26 21C43 22 36 5 26 18" fill="none" stroke="{a}"/><circle cx="24" cy="16" r="2" fill="{a}"/>'
    elif kind in {'flower','plum'}:
        petals=''.join(f'<ellipse cx="25" cy="12" rx="3.5" ry="5.5" transform="rotate({n} 25 18)" fill="{s}" stroke="{a}" stroke-width=".65"/>' for n in range(0,360,72))
        b=f'<path d="M3 36Q20 29 29 9M15 29L8 19M24 20L40 15" stroke="{a}" fill="none"/>'+petals+f'<circle cx="25" cy="18" r="2" fill="{a}"/>'
    elif kind=='grain':
        b=f'<path d="M10 38Q23 25 32 3" stroke="{a}" fill="none"/>'+''.join(f'<ellipse cx="{x}" cy="{y}" rx="2.4" ry="5.5" transform="rotate({r} {x} {y})" fill="{s}" stroke="{a}" stroke-width=".6"/>' for x,y,r in [(19,26,-30),(27,26,45),(23,17,-30),(32,17,45),(28,8,-20),(36,9,40)])
    elif kind=='pine':b=f'<path d="M9 37L31 3M14 29L6 14M14 29L31 27M19 21L12 7M19 21L38 17M25 12L23 1M25 12L40 7" fill="none" stroke="{a}" stroke-width=".9"/>'
    elif kind=='lotus':b=f'<path d="M24 31Q7 23 10 11Q21 15 24 31Q37 23 38 11Q27 14 24 31M24 31Q15 17 24 3Q33 17 24 31M8 34H40" fill="none" stroke="{a}" stroke-width=".9"/>'
    elif kind=='ginkgo':b=f'<path d="M24 30L7 14Q12 2 23 10Q36 0 43 14Z" fill="{s}" stroke="{a}" stroke-width=".8"/><path d="M24 38V30M24 30L12 12M24 30L20 12M24 30L29 11M24 30L37 12" stroke="{a}" stroke-width=".6"/>'
    elif kind=='bamboo':b=f'<path d="M18 39L24 2M17 27H23M20 14H26M23 15Q32 5 42 9Q30 15 23 15M20 25Q7 15 5 23Q14 27 20 25" fill="none" stroke="{a}"/>'
    else:b=f'<circle cx="24" cy="20" r="13" fill="none" stroke="{a}"/><path d="M4 20H44M24 0V40" stroke="{a}" stroke-width=".5"/>'
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 40" aria-hidden="true" style="display:block;width:{w}px;max-width:100%;height:auto">{b}</svg>'

def gradient_art(start,end,width,height,fade=False):
    # A text-free image keeps the intended glow while avoiding WeChat CSS-gradient rewriting.
    bands=[]
    vertical=height>width
    for n in range(40):
        t=n/39;color=start if fade else blend(start,end,t)
        x=0 if vertical else width*n/40;y=height*n/40 if vertical else 0
        w=width if vertical else width/40+.1;h=height/40+.1 if vertical else height
        bands.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{color}" opacity="{1-t if fade else 1}"/>')
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" aria-hidden="true" style="display:block;width:100%;height:auto">{"".join(bands)}</svg>'


def heading(kind,value,c,level=1,index=1,font_size=None,family='inherit',symbol=None):
    if kind not in TREATMENTS:raise ValueError('Unknown decoration '+kind)
    i,a,p,s,m=[c[k] for k in ('ink','accent','paper','secondary','muted')]
    tint=blend(p,a,.12);edge=blend(p,a,.48);soft=blend(p,a,.30)
    size=font_size or (29 if level==1 else 18);unit=size/18
    ix=f'{index:02d}' if level>1 else '序'
    core=lambda extra='':el('h'+str(level),esc(value).replace('\n','<br>'),f'margin:0;color:{i};font-family:{family};font-size:{size}px;line-height:1.48;font-weight:{600 if level==1 else 650};letter-spacing:{.3 if level==1 else 1}px;overflow-wrap:anywhere;'+extra)
    idx=lambda st='':el('span',ix,f'display:block;font:italic {14*unit:.1f}px/1.3 Georgia,serif;color:{i};'+st)
    reserve='padding:6px 6px 9px 0;'
    if kind=='leaf-seam':
        # The branch occupies the frame seam, rather than floating beside the heading.
        twig=box(mark(symbol or 'leaf',c,42*unit),f'flex:0 0 {30*unit}px;margin-right:{-13*unit}px;z-index:1;')
        plate=box(core(),f'flex:1;border:1px solid {edge};border-left:0;background:{tint};padding:10px 12px 10px {22*unit}px;border-radius:0 5px 5px 0;box-shadow:4px 4px 0 {soft},4px 4px 0 {p} inset;')
        return box(row([twig,plate], 'align-items:center;'),reserve)
    if kind=='snow-corner':
        main=row([box(core(),'flex:1;padding:4px 0 9px;'),box(mark(symbol or 'snow',c,40*unit),f'flex:0 0 {38*unit}px;margin-left:8px;align-self:flex-end;margin-bottom:-10px;z-index:1;')])
        return main+line(edge,'width:86%;')+box('',f'width:24%;height:4px;background:{soft};margin-top:5px;margin-left:12px')
    if kind=='inset-paper':
        return box(box(core(),f'border:1px solid {edge};background:{tint};box-shadow:5px 5px 0 {tint},5px 5px 0 {p} inset;padding:15px 17px;'),reserve)
    if kind=='folded-strip':
        fold=box('',f'width:0;height:0;border-top:14px solid {p};border-left:14px solid {soft};margin-left:auto;margin-bottom:-14px;z-index:1;')
        plate=box(fold+box(core(),'padding:10px 22px 12px 14px;'),f'flex:1;background:{tint};border-bottom:3px solid {soft};')
        return row([box('',f'flex:0 0 1px;align-self:stretch;background:{a};margin-right:5px;'),plate,box('',f'flex:0 0 1px;align-self:stretch;background:{edge};margin-left:5px;')])
    if kind=='offset-stroke':
        # Shared edges differ by 4px; the text remains on one coherent plane.
        return box(box(core(),f'border:1px solid {a};padding:12px 14px;background:{p};margin:-5px 5px 5px -5px;'),f'border:1px solid {soft};margin:6px 0 0 5px;')
    if kind=='capsule-index':
        disk=box(idx(),f'flex:0 0 {31*unit}px;min-height:{31*unit}px;border-radius:50%;padding:7px 0;text-align:center;background:{soft};align-self:flex-start;z-index:1;')
        plate=box(core(),f'flex:1;border-top-left-radius:{24*unit}px;background:{tint};margin-left:{-15*unit}px;margin-top:6px;padding:9px 11px 10px {24*unit}px;')
        return row([disk,plate], 'align-items:flex-start;')
    if kind=='split-rail':
        dots=row([box('',f'width:4px;height:4px;background:{a};border-radius:50%;margin-right:3px;') for _ in range(3)],'margin:0 0 5px -3px')
        socket=box(dots+idx(),f'flex:0 0 {39*unit}px;border-top:1px solid {edge};border-right:1px solid {edge};border-top-right-radius:10px;padding:6px 9px 7px 0;align-self:stretch;')
        plate=box(core(),f'flex:1;border-left:1px solid {edge};border-bottom:1px solid {edge};border-bottom-left-radius:10px;margin:13px 0 0 -1px;padding:0 10px 10px 13px;')
        return row([socket,plate],'align-items:flex-start')
    if kind=='hollow-index':
        # Outline is only a redundant chapter number. The necessary title stays solid.
        sh=','.join(f'{x}px {y}px 0 {a}' for x,y in [(1,0),(-1,0),(0,1),(0,-1),(1,1),(-1,-1)])
        number=idx(f'font-size:{35*unit}px;color:{p};text-shadow:{sh};font-style:normal;')
        return row([box(number,f'flex:0 0 {52*unit}px;align-self:flex-end;'),box(core()+line(edge,'margin-top:9px'),'flex:1;padding:0 0 4px 3px')], 'align-items:flex-end')
    if kind=='diamond-index':
        n=box(idx('transform:rotate(-45deg);font-style:normal;'),f'flex:0 0 {27*unit}px;width:{27*unit}px;padding:6px 0;text-align:center;background:{tint};border:1px solid {edge};transform:rotate(45deg);margin:9px {18*unit}px 9px 7px;')
        return row([n,box(core(),'flex:1;border-bottom:1px solid '+edge+';padding:7px 0;')])
    if kind=='bracket-dots':
        dots=lambda rev:row([box('',f'width:{d}px;height:{d}px;border-radius:50%;background:{color};margin:0 2px') for d,color in ([(4,a),(6,s),(8,a)] if not rev else [(8,a),(6,s),(4,a)])])
        return box(row([box(dots(False),'flex:0 0 auto;align-self:flex-start;padding-top:3px;margin-right:10px'),box(core(),'flex:1;text-align:center'),box(dots(True),'flex:0 0 auto;align-self:flex-start;padding-top:3px;margin-left:10px')])+box('',f'width:52%;height:7px;border-radius:8px;background:{soft};margin:9px auto 0'), 'padding:5px 0')
    if kind=='wave-baseline':
        return box(core()+row([line(edge,'flex:1;'),box(mark('wave',c,79),'flex:0 0 79px;margin-top:-6px;'),line(edge,'flex:0 0 16%;')],'margin-top:5px'))
    if kind=='book-fold':
        return box(core()+row([line(i,'flex:1;'),box(mark('book',c,68),'flex:0 0 68px;'),line(i,'flex:1;')],'margin-top:4px'),'text-align:center')
    if kind=='spine-notch':
        return row([box(idx(),f'flex:0 0 29px;padding-right:7px;border-right:1px solid {a};align-self:stretch;'),box(core()+box('',f'width:8px;height:8px;border-left:1px solid {a};border-bottom:1px solid {a};transform:rotate(-45deg);margin:8px 0 -6px -17px;'), 'flex:1;padding-left:12px')])
    if kind=='seal-label':
        return row([box(core(),'flex:1;font-weight:500'),box(idx('font-size:12px;font-style:normal;'),f'flex:0 0 24px;text-align:center;border:1px solid {a};box-shadow:2px 2px 0 {tint};padding:6px 2px;margin:0 3px 0 13px;align-self:flex-end;')])+line(edge,'margin-top:10px;width:85%')
    if kind=='gradient-tab':
        # Gradient lives on an empty rail; necessary text has a solid background.
        rail=box(gradient_art(a,s,330,5),'margin:0 0 -3px 30px;')
        tab=box(idx('font-size:11px;font-style:normal;'),f'background:{tint};border:1px solid {edge};padding:3px 10px;margin-bottom:-6px;align-self:flex-start;z-index:1;')
        return box(row([tab,box('', 'flex:1')])+rail+box(core(),f'padding:14px 13px 11px;border-left:1px solid {a};border-bottom:1px solid {edge};'))
    if kind=='taped-note':
        tape=row([box('',f'width:45px;height:12px;background:{soft};transform:rotate(-7deg);margin-left:13px;'),box('',f'width:29px;height:10px;background:{tint};transform:rotate(8deg);margin-left:auto;margin-right:21px')],'margin-bottom:-6px;z-index:1')
        return tape+box(core(),f'border:1px solid {edge};background:{tint};padding:14px 15px 12px;box-shadow:3px 4px 0 {soft};')
    if kind=='perforated-ticket':
        holes=row([box('',f'width:4px;height:4px;border:1px solid {edge};border-radius:50%;margin-right:7px') for _ in range(7)],'margin-bottom:8px')
        return box(row([box(idx(),'flex:0 0 28px;border-right:1px dashed '+edge+';padding-right:7px'),box(holes+core(),'flex:1;padding-left:14px')]),f'border-top:1px solid {a};border-bottom:1px solid {a};padding:10px 0;')
    if kind=='cut-corners':
        corners=lambda:row([box('',f'width:11px;height:11px;border-right:1px solid {edge};border-bottom:1px solid {edge}'),box('',f'flex:1;border-top:1px solid {edge};align-self:flex-start;margin:0 -1px'),box('',f'width:11px;height:11px;border-left:1px solid {edge};border-bottom:1px solid {edge}')])
        return corners()+box(core(),f'border-left:1px solid {edge};border-right:1px solid {edge};padding:8px 17px;margin:-1px 10px;')+box(corners(),'transform:rotate(180deg)')
    if kind=='overline-window':
        return row([line(edge,'width:24px;margin-right:9px'),box(mark('star',c,22),'width:22px'),line(edge,'flex:1;margin-left:9px')])+box(core(),f'padding:13px 8px 15px;border-left:1px solid {edge};border-right:1px solid {edge};')+line(edge,'width:54%;margin-left:auto;')
    if kind=='ribbon-tail':
        tail=box('',f'width:0;height:0;border-top:9px solid {edge};border-left:9px solid transparent;margin-left:0;')
        return box(box(core(),f'background:{tint};padding:12px 14px;border-bottom:3px solid {soft};margin-left:-8px;')+tail,'padding-left:8px')
    if kind=='checker-edge':
        checks=row([box('',f'width:7px;height:7px;background:{a if n%2==0 else p}') for n in range(12)])
        return box(checks+box(core(),'padding:10px 0 7px')+line(edge,'width:72%;'), 'padding-top:2px')
    if kind=='arch-tab':
        small=box(mark('arc',c,32),f'flex:0 0 32px;border:1px solid {edge};border-radius:24px 24px 0 0;padding-top:5px;margin-right:10px;')
        return row([small,box(core(),'flex:1;')])+line(edge,'margin-top:7px;margin-left:42px;width:70%;')
    if kind in {'shadow-type','outline-type','chromatic-type'}:
        # A solid readable face survives all optional shadow/stroke removal.
        if kind=='shadow-type':extra=f'text-shadow:0 1px 0 {p},1px 2px 0 {soft},2px 3px 0 {soft};'
        elif kind=='outline-type':extra=f'text-shadow:1px 0 0 {p},-1px 0 0 {p},0 1px 0 {p},0 -1px 0 {p},2px 2px 0 {a};'
        else:extra=f'text-shadow:1.5px 1.5px 0 {a};'
        return box(core('font-weight:750;'+extra)+row([line(a,'width:36px;'),box('',f'width:5px;height:5px;background:{s};margin-left:6px;')],'margin-top:12px'), 'padding:5px 3px 3px 0')
    if kind=='orbital-axis':
        return row([box(mark('arc',c,36),'flex:0 0 36px;margin-right:12px;'),box(core(),'flex:1;')])+row([line(edge,'flex:1;'),box('',f'width:6px;height:6px;border:1px solid {a};border-radius:50%;margin-left:7px')],'margin-top:10px')
    if kind=='quote-frame':
        quote=el('span','“',f'font:42px/1 Georgia,serif;color:{a};')
        return row([box(quote,'flex:0 0 28px;align-self:flex-start;margin-top:-3px'),box(core(),f'flex:1;border-top:1px solid {edge};padding:11px 8px 7px;')])+line(edge,'width:38%;margin-left:auto')
    # hairline-poem: a narrow fading plane intersects a single coherent title.
    stripe=box(gradient_art(soft,p,19,40,True),'width:19px;height:40px;margin:0 0 -28px 20px;')
    return box(stripe+box(core('font-weight:500;'),'padding:7px 0;')+line(edge,'width:28px;margin-top:7px'), 'padding-top:4px')


def divider(kind,c,symbol=None):
    a,p=c['accent'],c['paper'];edge=blend(p,a,.35)
    if kind=='stitch':return box('',f'border-top:1px dashed {edge};width:73%;margin:24px auto')
    if kind=='wave':return box(mark('wave',c,68),'width:68px;margin:23px auto')
    if kind=='petal':return row([line(edge,'flex:1'),box(mark(symbol or 'leaf',c,28),'flex:0 0 28px;margin:0 12px'),line(edge,'flex:1')],'margin:23px 25px')
    if kind=='stars':return row([line(edge,'flex:1'),box(mark('star',c,23),'flex:0 0 23px;margin:0 12px'),line(edge,'flex:1')],'margin:23px 28px')
    if kind=='film':return row([box('',f'width:5px;height:5px;background:{a};margin-right:5px') for _ in range(6)]+[line(edge,'flex:1;margin-left:8px')],'margin:24px 0')
    return row([line(edge,'flex:1'),box('',f'width:6px;height:6px;transform:rotate(45deg);border:1px solid {a};margin:0 10px'),line(edge,'flex:1')],'margin:25px 35px')


def accent_card(content,kind,c):
    i,a,p=c['ink'],c['accent'],c['paper'];edge=blend(p,a,.4);tint=blend(p,a,.10)
    if kind=='grid-underlay':
        pattern=f'background-image:linear-gradient({edge} 1px,transparent 1px),linear-gradient(90deg,{edge} 1px,transparent 1px);background-size:14px 14px;'
        # Empty edge strips carry the grid; no gradient ancestor contains text.
        side=lambda:box('',pattern+'flex:0 0 11px;align-self:stretch;')
        center=box(content,f'flex:1;background:{p};border:1px solid {a};padding:17px 15px;')
        return box(box('',pattern+'height:11px;')+row([side(),center,side()],'align-items:stretch')+box('',pattern+'height:11px;'))
    if kind=='offset-paper':return box(box(content,f'border:1px solid {edge};background:{p};padding:18px;box-shadow:5px 5px 0 {tint};'),'padding:0 6px 6px 0;')
    if kind=='stitched-note':return box(box(content,f'border:1px dashed {edge};padding:16px;'),f'background:{tint};padding:6px;')
    if kind=='corner-paper':return box(box('',f'height:10px;width:23px;border-top:2px solid {a};border-left:2px solid {a};margin-bottom:8px;')+content+box('',f'height:10px;width:23px;border-bottom:2px solid {a};border-right:2px solid {a};margin:8px 0 0 auto;'),f'background:{tint};padding:13px 16px;')
    if kind=='folded-note':return box(box('',f'width:0;height:0;border-top:14px solid {p};border-left:14px solid {edge};margin:-16px -16px 7px auto;')+content,f'background:{tint};border-left:3px solid {a};padding:16px;')
    return box(content,f'border-top:1px solid {edge};border-bottom:1px solid {edge};padding:19px 5px;')
