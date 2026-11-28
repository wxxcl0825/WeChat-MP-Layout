"""Editable headline studies derived from documented reference title relationships.

Text remains in normal flow. Lines, seams and index marks attach to text rather
than occupying fixed-height title canvases. No template artwork is copied.
"""
import html
SERIF='"Songti SC","STSong",Georgia,serif'
def esc(x):return html.escape(str(x),quote=True)
def t(tag,inside,style='',extra=''):return f'<{tag} style="{esc(style)}" {extra}>{inside}</{tag}>'
def b(inside,style=''):return t('section',inside,'box-sizing:border-box;min-width:0;'+style)
def s(text,style=''):return t('span',esc(text).replace('\n','<br>'),style)
def rule(color,width='100%',extra=''):return b('',f'width:{width};border-top:1px solid {color};'+extra)
def flex(a,c,style=''):return b(a+c,'display:flex;align-items:center;'+style)
def title(text,style=''):return t('h1',esc(text).replace('\n','<br>'),'margin:0;overflow-wrap:anywhere;line-height:1.4;'+style)
def shadow(color):return ','.join(f'{x}px {y}px 0 {color}' for x,y in [(-.7,-.7),(.7,-.7),(-.7,.7),(.7,.7)])
def tiny_shape(kind,color):
    if kind=='wave':paths='<path d="M1 12Q13 1 25 12T49 12T73 12T97 12T121 12T145 12T169 12T193 12"/>';v='0 0 194 24'
    elif kind=='leaf':paths='<path d="M4 28Q17 14 34 3M12 20Q3 9 12 8Q21 10 17 15M22 11Q24 1 32 5Q34 10 22 11"/>';v='0 0 38 32'
    else:paths='<path d="M1 7H40 M33 1V13 M37 3V11"/>';v='0 0 42 14'
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{v}" aria-hidden="true" style="display:block;width:100%;height:auto"><g fill="none" stroke="{esc(color)}" stroke-width=".8" stroke-linecap="round">{paths}</g></svg>'

def hero_heading(sid,text,c):
    ink,ac,paper,mut=[c[k] for k in ('ink','accent','paper','muted')]
    parts=text.split('\n',1)
    # A line break need not imply a subordinate phrase. The three directions
    # below intentionally read as one title across lines after user review.
    a,z=parts if len(parts)>1 else ('',text)
    def paired(sa,sb,wrap=''):
        return t('h1',(s(a,'display:block;'+sa) if a else '')+s(z,'display:block;'+sb),'margin:0;line-height:1.4;overflow-wrap:anywhere;'+wrap)
    if sid=='botanical-observation':
        return title(text,f'font-family:{SERIF};font-size:30px;font-weight:500;line-height:1.3;letter-spacing:-.7px')
    if sid=='kinetic-workshop':
        return b(paired(f'font-size:24px;font-weight:600;letter-spacing:2px;color:{ink};padding-left:12px',f'font-size:34px;font-weight:800;background:{ac};padding:4px 9px;margin:7px 0 0 10px;box-shadow:-10px 7px 0 {ink};')+'', 'padding:4px 8px 10px 0')
    if sid=='precision-research':
        return b(paired(f'font-size:25px;font-weight:500;letter-spacing:3px;padding-left:17px;border-left:2px solid {ac}',f'font-size:37px;font-weight:750;padding-top:12px;letter-spacing:1px')+flex(rule(ac,'52px'),b(tiny_shape('ticks',mut),'width:42px;margin-left:auto'),'margin-top:17px'))
    if sid=='swiss-signal':
        return b(paired(f'font-size:31px;font-weight:500;letter-spacing:2px;border-top:1px solid {ink};padding-top:13px',f'font-size:42px;font-weight:800;letter-spacing:-1px;text-align:right;border-bottom:5px solid {ac};padding:4px 0 11px')+b(s('—','font-size:15px;color:'+ac),'text-align:right;line-height:1;padding-top:7px'))
    if sid=='ink-landscape':
        return b(paired(f'font-size:23px;font-family:{SERIF};font-weight:400;letter-spacing:7px;color:{mut}',f'font-size:37px;font-family:{SERIF};font-weight:500;letter-spacing:5px;padding:14px 0 0 32px')+b('',f'width:11px;height:15px;border:1px solid {ac};margin:10px 9px 0 auto;transform:rotate(-4deg)'))
    if sid=='art-deco-invitation':
        diamond=b('',f'width:6px;height:6px;background:{ac};transform:rotate(45deg);margin:0 9px')
        return b(flex(rule(ac,'26px'),diamond+rule(ac,'26px'),'justify-content:center;margin-bottom:17px')+paired(f'font-family:{SERIF};font-weight:400;font-size:23px;letter-spacing:5px',f'font-family:{SERIF};font-weight:500;font-size:31px;letter-spacing:3px;padding:12px 0')+rule(ac,'40px','margin:8px auto 0'),'text-align:center')
    if sid=='neo-brutalist':
        return b(paired(f'font-size:36px;font-weight:900;color:{paper};text-shadow:{shadow(ink)};letter-spacing:2px;padding-left:7px',f'font-size:34px;font-weight:800;background:{ink};color:{ac};padding:3px 10px;margin-top:-3px;'),f'border:1px solid {ink};padding:8px 5px 5px;margin:0 6px 0 0;box-shadow:6px 6px 0 {ac}')
    if sid=='risograph-poster':
        return title(text,f'font-size:36px;font-weight:800;line-height:1.3;letter-spacing:-.7px;text-shadow:2px 2px 0 {ac}')
    if sid=='archive-folder':
        return b(paired(f'font-size:18px;font-family:{SERIF};font-weight:400;letter-spacing:2px;margin-bottom:14px;color:{mut}',f'font-size:30px;font-family:{SERIF};font-weight:600;border-bottom:1px solid {ink};padding-bottom:12px')+flex(b('',f'width:5px;height:5px;border:1px solid {ink};border-radius:50%'),rule(ac,'42px','margin-left:auto'))+'','padding-top:2px')
    if sid=='correspondence':
        return b(paired(f'font-size:23px;font-family:{SERIF};font-style:italic;font-weight:400;padding-bottom:10px;',f'font-size:31px;font-family:{SERIF};font-weight:500;padding:14px 0 15px 18px;border-top:1px solid {mut};border-left:1px solid {mut}')+rule(ac,'36px','margin-left:18px;margin-top:9px'))
    if sid=='film-contact-sheet':
        perforation=''.join(b('',f'width:4px;height:5px;background:{ac};margin-right:5px') for _ in range(7))
        return b(flex(b(perforation,'display:flex'),rule(mut,'100%'))+paired(f'font-size:22px;font-weight:400;letter-spacing:3px;padding-top:17px',f'font-size:34px;font-weight:650;letter-spacing:1px;padding:8px 0 17px')+rule(ac,'65%'))
    if sid=='museum-label':
        return b(paired(f'font-size:18px;font-family:{SERIF};font-weight:400;letter-spacing:2px;border-bottom:1px solid {mut};padding:0 0 14px;',f'font-size:35px;font-family:{SERIF};font-weight:400;padding:14px 0 0 24px')+rule(ac,'18px','margin:12px 0 0 24px'))
    if sid=='blueprint-field':
        return b(flex(b('',f'height:8px;border-left:1px solid {ac}'),rule(ac))+paired(f'font-size:22px;font-weight:500;letter-spacing:3px;padding:17px 0 8px',f'font-size:33px;font-weight:650;letter-spacing:1px;padding-left:16px;border-left:1px solid {ac}')+flex(rule(ac),b('',f'height:8px;border-right:1px solid {ac}'),'margin-top:17px'))
    if sid=='chromatic-ribbon':
        return b(paired(f'font-size:29px;font-weight:400;color:{paper};text-shadow:{shadow(ink)};letter-spacing:3px',f'font-size:35px;font-weight:650;padding:9px 0 10px 18px;')+b('',f'height:3px;background:linear-gradient(90deg,{ink},{ac},transparent);margin-left:18px;'))
    if sid=='pop-checkerboard':
        return b(paired(f'font-size:23px;font-weight:500;display:inline-block;border:1px solid {ink};border-radius:30px;padding:2px 13px;transform:rotate(-2deg)',f'font-size:35px;font-weight:850;padding:15px 0 4px 13px;letter-spacing:1px;text-shadow:2px 2px {ac}')+rule(ink,'60%','margin:11px 0 0 auto'))
    if sid=='coastal-atlas':
        return b(paired(f'font-size:21px;font-family:{SERIF};font-weight:400;letter-spacing:4px;padding-left:4px;',f'font-size:35px;font-family:{SERIF};font-weight:500;letter-spacing:3px;padding:12px 0 4px 21px')+b(tiny_shape('wave',ac),'width:42%;margin:12px 0 0 auto'))
    if sid=='earth-cut-paper':
        return b(paired(f'font-size:19px;font-family:{SERIF};font-weight:400;display:inline-block;background:{ac};color:{paper};padding:4px 13px;transform:rotate(-2deg)',f'font-size:34px;font-family:{SERIF};font-weight:600;padding:15px 0 8px;letter-spacing:2px')+rule(ac,'50%'))
    if sid=='monospaced-log':
        return b(paired(f'font-size:20px;font-weight:400;color:{ac};border-top:1px dashed {mut};padding:12px 0;letter-spacing:2px',f'font-size:32px;font-weight:600;border-left:2px solid {ac};padding-left:15px;letter-spacing:1px')+b('',f'width:8px;height:12px;background:{ac};margin:10px 0 0 auto'))
    if sid=='conversation-notes':
        return b(paired(f'font-size:25px;font-family:{SERIF};font-weight:400;padding-left:20px;border-left:1px solid {mut}',f'font-size:32px;font-family:{SERIF};font-weight:550;padding:10px 0 12px 34px')+flex(rule(mut,'40%'),s('···',f'font-size:16px;letter-spacing:5px;color:{mut};padding-left:12px')))
    if sid=='pleated-paper':
        return b(paired(f'font-size:21px;font-family:{SERIF};font-weight:400;letter-spacing:5px;padding-bottom:9px',f'font-size:29px;font-family:{SERIF};font-weight:500;letter-spacing:1px;border-top:1px solid {ac};padding:11px 0 0 7px'))
    if sid=='night-observatory':
        return b(paired(f'font-size:21px;font-family:{SERIF};font-weight:400;letter-spacing:5px;color:{mut};padding-bottom:14px',f'font-size:35px;font-family:{SERIF};font-weight:400;letter-spacing:3px;padding-left:21px;border-left:1px solid {ac}')+flex(rule(mut,'31%'),s('✦',f'font-size:11px;color:{ac};padding:0 8px'),'margin-top:17px;justify-content:flex-end'))
    if sid=='architectural-grid':
        return title(text,'font-size:32px;font-weight:700;line-height:1.3;letter-spacing:-.7px')
    if sid=='playful-mobile':
        return b(paired(f'font-size:22px;font-weight:450;letter-spacing:3px;border-bottom:1px solid {mut};padding-bottom:12px;margin:0 26px',f'font-size:30px;font-weight:650;padding-top:12px')+b('',f'width:6px;height:6px;border-radius:50%;background:{ac};margin:12px auto 0'),'text-align:center')
    return title(text,f'font-size:31px;font-family:{SERIF};font-weight:500')

def section_heading(sid,text,index,c):
    ink,ac,paper,mut=[c[k] for k in ('ink','accent','paper','muted')];num=f'{index:02}'
    core=t('h2',esc(text),'margin:0;font-size:17px;line-height:1.65;font-weight:650;overflow-wrap:anywhere;color:'+ink)
    mini=s(num,f'font:11px Georgia,serif;letter-spacing:1px;color:{ac}')
    if sid in ('botanical-observation','ink-landscape'):
        head=flex(b(core,'flex:1'),b(tiny_shape('leaf',ac),'width:29px;margin-left:8px'))
        return b(head+rule(mut+'66','84%','margin-top:7px'), 'margin-bottom:14px')
    if sid=='kinetic-workshop':
        return b(flex(b(s(num,f'font:11px Georgia,serif;color:{ink}'),f'padding:3px 7px;background:{ac};border:1px solid {ink};transform:rotate(-5deg);margin-right:12px;flex:0 0 auto'),b(core,'flex:1'))+rule(ink,'42%','margin-top:8px;margin-left:37px'),'margin-bottom:14px')
    if sid in ('swiss-signal','architectural-grid'):
        return b(flex(b(mini,'width:28px;flex:0 0 28px'),b(core,f'padding:3px 0 8px;flex:1;border-bottom:1px solid {ink};')),'margin-bottom:14px')
    if sid=='literary-vertical':
        return b(flex(b(core,'flex:1;font-family:'+SERIF),b(s(num,'font:12px Georgia,serif'),f'border:1px solid {ac};color:{ac};padding:0 4px;margin-left:12px'))+rule(mut+'88','37%','margin-top:9px'),'margin-bottom:14px')
    if sid=='art-deco-invitation':
        diamond=b('',f'width:6px;height:6px;border:1px solid {ac};transform:rotate(45deg);margin:0 9px;flex:0 0 6px')
        if len(text)>12:
            return b(b(core,'text-align:center;font-family:'+SERIF)+flex(rule(ac,'24px'),diamond+rule(ac,'24px'),'justify-content:center;margin-top:12px'),'margin:0 0 16px')
        return b(flex(rule(ac,'18%'),diamond+b(core,'flex:1;text-align:center;font-family:'+SERIF)+diamond+rule(ac,'18%')),'margin:0 0 16px')
    if sid=='neo-brutalist':
        return b(flex(b(s(num,f'color:{paper};font-size:12px'),f'background:{ink};padding:4px 7px;box-shadow:3px 3px 0 {ac};margin-right:13px'),b(core,f'flex:1;border-bottom:1px solid {ink};padding-bottom:7px')),'margin-bottom:15px')
    if sid=='risograph-poster':
        idx=s(num,f'font:30px Georgia,serif;color:{paper};text-shadow:{shadow(ac)}')
        return b(flex(b(idx,'width:43px;flex:0 0 43px'),b(core,'flex:1'))+rule(ac,'60%','margin:7px 0 0 auto'),'margin-bottom:14px')
    if sid in ('archive-folder','pleated-paper'):
        return b(flex(b(s(num,f'font:12px Georgia,serif;color:{paper}'),f'background:{ac};padding:5px 7px;margin-right:11px'),b(core,'flex:1'))+rule(mut,'100%','margin-top:8px'),'border-top:1px solid '+mut+';padding-top:7px;margin-bottom:14px')
    if sid=='correspondence':
        stamp=b(s(num,f'font:13px Georgia,serif;color:{ac}'),f'width:30px;height:30px;flex:0 0 30px;text-align:center;border:1px solid {ac};border-radius:50%;margin-right:11px;line-height:28px')
        return b(flex(stamp,b(core,'flex:1;font-family:'+SERIF))+rule(mut+'88','43%','margin:6px 0 0 auto'),'margin-bottom:13px')
    if sid=='film-contact-sheet':
        holes=b(''.join(b('',f'width:4px;height:4px;margin-right:3px;background:{ac}') for _ in range(3)),'display:flex')
        return b(flex(b(mini+holes,'width:30px;flex:0 0 30px'),b(core,f'flex:1;padding-left:10px;border-left:1px solid {mut}')),'margin-bottom:15px')
    if sid=='museum-label':
        return b(flex(b(mini,'width:32px;flex:0 0 32px'),b(core,f'flex:1;border-top:1px solid {mut};padding-top:10px;font-family:{SERIF}')),'margin-bottom:16px')
    if sid=='blueprint-field':
        return b(flex(b(s('+',f'font:20px Georgia,serif;color:{ac}'),'width:23px;flex:0 0 23px'),b(core,'flex:1'))+flex(rule(ac),b(mini,'padding-left:9px;flex:0 0 auto;white-space:nowrap')),'margin-bottom:14px')
    if sid=='chromatic-ribbon':
        return b(core+flex(b('',f'height:3px;flex:1;background:linear-gradient(90deg,{ink},{ac},transparent)'),b(mini,'padding-left:10px;flex:0 0 auto;white-space:nowrap')),'margin-bottom:14px')
    if sid=='pop-checkerboard':
        check=b(b('',f'width:7px;height:7px;background:{ink};')+b('',f'width:7px;height:7px;background:{ink};margin-left:7px'),'width:18px;flex:0 0 18px;margin-right:8px')
        return b(flex(check,b(core,'flex:1'))+rule(ac,'65%','margin:9px 0 0 auto'),'margin-bottom:15px')
    if sid=='coastal-atlas':
        return b(flex(b(mini,'width:30px;flex:0 0 30px'),b(core,'flex:1;font-family:'+SERIF))+b(tiny_shape('wave',mut),'width:80px;margin:7px 0 0 auto'),'margin-bottom:14px')
    if sid=='earth-cut-paper':
        return b(flex(b('',f'width:7px;height:25px;background:{ac};transform:rotate(-10deg);margin-right:11px'),b(core,'flex:1'))+rule(ac,'45%','margin:8px 0 0 18px'),'margin-bottom:15px')
    if sid=='monospaced-log':
        return b(flex(b(s('['+num+']',f'font:11px monospace;color:{ac}'),'width:40px;flex:0 0 40px'),b(core,'flex:1'))+rule(mut,'75%','margin:8px 0 0 40px'),'margin-bottom:14px')
    if sid=='conversation-notes':
        return b(flex(b(s('“',f'font:35px Georgia,serif;color:{mut}'),'width:26px;flex:0 0 26px;line-height:1'),b(core,'flex:1'))+rule(mut+'88','35%','margin:7px 0 0 26px'),'margin-bottom:14px')
    if sid=='night-observatory':
        return b(flex(b(s('✦',f'font-size:11px;color:{ac}'),'width:26px;flex:0 0 26px'),b(core,'flex:1;font-family:'+SERIF))+rule(mut+'66','66%','margin:9px 0 0 auto'),'margin-bottom:15px')
    if sid=='playful-mobile':
        dot=b('',f'width:8px;height:8px;background:{ac};border-radius:50%;margin-right:11px;flex:0 0 8px')
        return b(flex(dot,b(core,f'flex:1;border-bottom:1px solid {mut};padding-bottom:7px')),'margin-bottom:14px')
    return b(core,'margin-bottom:14px')
