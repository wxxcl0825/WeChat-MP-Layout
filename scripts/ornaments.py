"""Original, parameterized decorative SVGs; no reference artwork is copied.

Keep prose outside these ornaments. SVGs can be rasterized as local decorations
when the chosen WeChat import route does not preserve inline SVG.
"""
import html
import math
import random
import re

MOTIFS = {
    "botanical": (360, 280), "orbit": (360, 260), "doodle-arrow": (360, 100),
    "torn-edge": (360, 28), "wave-lines": (360, 100), "paperclip": (80, 110),
    "sunburst": (160, 160), "brush-underline": (360, 32),
    "registration-rule": (360, 34), "fold": (60, 60),
}


def color(value):
    if not isinstance(value, str) or not re.fullmatch(r"#[0-9a-fA-F]{3}(?:[0-9a-fA-F]{3})?|(?:rgb|rgba)\([0-9., %]+\)", value):
        raise ValueError("Ornament colors must be hex or rgb/rgba values")
    return value


def svg_ornament(motif, *, ink="#405945", accent="#C4AC74", paper="#F7F5EB", seed=7, density=1, stroke=1, namespace="orn", style=""):
    if motif not in MOTIFS:
        raise ValueError(f"Unknown ornament {motif}; choose from {', '.join(MOTIFS)}")
    if isinstance(seed, bool) or not isinstance(seed, int):
        raise ValueError("Ornament seed must be an integer")
    if isinstance(density, bool) or not isinstance(density, (int, float)) or not math.isfinite(density) or not .3 <= density <= 2:
        raise ValueError("Ornament density must be .3..2")
    if isinstance(stroke, bool) or not isinstance(stroke, (int, float)) or not math.isfinite(stroke) or not .4 <= stroke <= 4:
        raise ValueError("Ornament stroke must be .4..4")
    if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]*", namespace):
        raise ValueError("Invalid ornament namespace")
    ink, accent, paper = map(color, (ink, accent, paper))
    rng = random.Random(seed)
    width, height = MOTIFS[motif]
    shapes = []
    def path(d, fill="none", line=None, sw=1, opacity=1, extra=""):
        shapes.append(f'<path d="{d}" fill="{fill}" stroke="{line or ink}" stroke-width="{sw*stroke:.2f}" opacity="{opacity}" stroke-linecap="round" stroke-linejoin="round" {extra}/>')
    def circle(x,y,r,fill=ink,opacity=1,extra=""):
        shapes.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" opacity="{opacity}" {extra}/>')
    if motif == "botanical":
        circle(242,96,69,accent,.11)
        # Curved stems and independently shaped leaves create a botanical rhythm.
        stems=[(72,260,142,120,248,31),(115,264,161,160,280,95),(72,261,84,151,60,73)]
        for j,(x0,y0,cx,cy,x1,y1) in enumerate(stems):
            path(f'M{x0} {y0} Q{cx} {cy} {x1} {y1}',sw=1.15,opacity=.85)
            for i in range(1, int(7*density)+1):
                t=i/(int(7*density)+1)
                x=(1-t)**2*x0+2*t*(1-t)*cx+t*t*x1
                y=(1-t)**2*y0+2*t*(1-t)*cy+t*t*y1
                length=rng.uniform(20,37)*(1-.28*t)
                angle=(-65 if i%2 else 28)+j*19+rng.uniform(-12,12)
                d=f'M0 0 C{-length*.65:.1f} {-length*.4:.1f},{-length*.65:.1f} {-length:.1f},0 {-length:.1f} C{length*.48:.1f} {-length*.6:.1f},{length*.35:.1f} {-length*.1:.1f},0 0Z'
                path(d,fill=ink if i%3 else accent,sw=.4,opacity=.22 if j else .52,extra=f'transform="translate({x:.2f} {y:.2f}) rotate({angle:.2f})"')
                path(f'M0 0 L0 {-length:.1f}',line=paper,sw=.55,opacity=.65,extra=f'transform="translate({x:.2f} {y:.2f}) rotate({angle:.2f})"')
        for _ in range(int(24*density)):
            circle(round(rng.uniform(45,310),2),round(rng.uniform(25,255),2),round(rng.uniform(.4,1.1),2),accent,.35)
    elif motif == "orbit":
        gid=namespace+'-light'
        shapes.append(f'<defs><linearGradient id="{gid}" x1="0" y1="0" x2="1" y2="1"><stop stop-color="{accent}" stop-opacity=".18"/><stop offset="1" stop-color="{paper}" stop-opacity="0"/></linearGradient></defs>')
        circle(205,126,85,f'url(#{gid})')
        for angle,rx,ry in [(0,133,48),(-38,122,53),(43,114,42)]:
            shapes.append(f'<ellipse cx="180" cy="132" rx="{rx}" ry="{ry}" fill="none" stroke="{ink}" stroke-width="{stroke*.65}" transform="rotate({angle} 180 132)" opacity=".65"/>')
        for x,y in [(47,132),(287,75),(153,197),(222,58)]:
            circle(x,y,4.2,accent);circle(x,y,8.5,'none',1,extra=f'stroke="{accent}" stroke-width=".5"')
        for x,y in [(27,34),(322,218)]:
            path(f'M{x-7} {y}H{x+7} M{x} {y-7}V{y+7}',sw=.8)
        path('M28 219H310 M40 231H116',sw=.4,opacity=.35)
        for i in range(12):path(f'M{60+i*20} 215v{8 if i%3==0 else 4}',sw=.5,opacity=.5)
    elif motif == "doodle-arrow":
        path('M14 63 C60 28 96 91 145 48 S219 7 246 49 S310 103 335 20',sw=2.3)
        path('M320 28 L336 16 L343 35',sw=2.1)
        path('M25 26L29 13 M16 20L37 20',line=accent,sw=2.1)
        path('M180 78L185 66L190 78L202 82L190 86L185 98L181 86L169 82Z',line=accent,sw=1.4)
    elif motif == "torn-edge":
        points=['M0 0H360V11']
        for x in range(360,-1,-6):points.append(f'L{x} {rng.uniform(12,24):.1f}')
        path(' '.join(points)+' Z',fill=paper,line=paper,sw=.4)
    elif motif == "wave-lines":
        count=int(7*density)
        for i in range(count):
            y=15+i*65/max(1,count-1)
            path(f'M-10 {y} C75 {y-26} 110 {y+28} 185 {y+2} S285 {y-20} 370 {y+9}',line=ink if i%3 else accent,sw=.7,opacity=.2+.06*(i%5))
    elif motif == "paperclip":
        path('M55 30L31 86C20 112 1 96 11 74L36 16C46-7 72 4 61 31L35 92C29 105 19 97 24 84L45 34',sw=2.4)
    elif motif == "sunburst":
        points=[]
        for i in range(24):
            a=math.pi*i/12-math.pi/2;r=68 if i%2==0 else 43
            points.append(f'{80+r*math.cos(a):.1f},{80+r*math.sin(a):.1f}')
        shapes.append(f'<polygon points="{" ".join(points)}" fill="{accent}" stroke="{ink}" stroke-width="{stroke}"/>')
        circle(80,80,26,'none',1,extra=f'stroke="{ink}" stroke-width=".75"')
    elif motif == "brush-underline":
        path('M8 18Q128 5 348 14',line=accent,sw=7,opacity=.55)
        path('M17 23Q169 16 340 19',line=ink,sw=.85,opacity=.8)
    elif motif == "registration-rule":
        path('M0 17H360',sw=.65,opacity=.6)
        for x in [10,350]:path(f'M{x} 4V30 M{x-4} 9V25 M{x+4} 9V25',line=accent,sw=.7)
    elif motif == "fold":
        path('M0 0H60V60Z',fill=accent,line=accent,sw=.4)
        path('M0 0V60H60Z',fill=paper,line=paper,sw=.4)
        path('M0 0L60 60',line=ink,sw=.5,opacity=.25)
    styles='display:block;width:100%;height:auto;overflow:hidden;'+style
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" aria-hidden="true" focusable="false" style="{html.escape(styles,quote=True)}">'+''.join(shapes)+'</svg>'
