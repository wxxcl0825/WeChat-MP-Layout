"""Original, text-free decorative studies; never scientific or factual diagrams."""
import math
from html import escape


def motif_svg(kind, palette):
    i,a,p,s=[palette[k] for k in ('ink','accent','paper','secondary')]
    def path(d,c=i,w=1,fill='none',opacity=1):
        return f'<path d="{d}" stroke="{c}" stroke-width="{w}" fill="{fill}" opacity="{opacity}" stroke-linecap="round" stroke-linejoin="round"/>'
    def circle(x,y,r,c=a,op=1):return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}" opacity="{op}"/>'
    def ellipse(x,y,rx,ry,c=a,rotate=0,op=1):return f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="{c}" transform="rotate({rotate} {x} {y})" opacity="{op}"/>'
    def rect(x,y,w,h,c=a,op=1):return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}" opacity="{op}"/>'
    def group(body,x=0,y=0,scale=1,rotate=0):return f'<g transform="translate({x} {y}) scale({scale}) rotate({rotate})">{body}</g>'
    def leaf(x,y,rot=0,scale=1,c=a):
        b=path('M0 0C-42-34-38-82 0-106C39-68 29-25 0 0Z',c,.8,c,.75)+path('M0 3V-99M0-26L-19-48M0-43L20-62M0-63L-14-79',p,.9)
        return group(b,x,y,scale,rot)
    def blossom(x,y,scale=1,c=a):
        b=''.join(ellipse(0,-14,10,16,c,r) for r in range(0,360,72))+circle(0,0,5,s)+circle(0,0,1.8,i)
        return group(b,x,y,scale)
    def sprig(x=180,y=203,rot=0,c=a):
        b=path('M0 0C-5-61 16-127 8-180',i,1.2)
        for n in range(6):
            yy=-24-n*24;xx=5+n%2*3;b+=leaf(xx,yy,(-68 if n%2 else 62),.34,c)
        return group(b,x,y,1,rot)
    def snowflake(x,y,r=25):
        b=''.join(group(path('M0 0V-28M0-14L-6-20M0-14L6-20',a,1),0,0,1,rot) for rot in range(0,360,60))
        return group(b,x,y,r/28)
    def lines(n=6):return ''.join(path(f'M-8 {70+j*17}C72 {22+j*15} 175 {174+j*3} 368 {70+j*17}',a,.75,opacity=.35+j*.07) for j in range(n))
    if kind=='sprout':
        b=path('M178 205C177 151 188 124 187 80',i,1.4)+leaf(184,129,-45,.7)+leaf(185,99,37,.55,s)+path('M122 205H239',i,.6)+circle(104,47,18,s,.7)
    elif kind in ('leaf','dew'):
        b=leaf(205,219,-20,1.75)+path('M92 192C120 122 167 83 208 27',i,.65)
        if kind=='dew':b+=circle(156,108,12,p,.9)+circle(159,104,3,s)+circle(208,152,7,p)+path('M238 84H298M238 84V76',i,.55)
    elif kind=='bamboo':
        b=path('M115 228L140 8M125 151L134 152M131 98L141 99M137 44L147 45M255 220L240 54',i,2)
        b+=''.join(leaf(x,y,r,.55,a) for x,y,r in [(139,92,-70),(140,92,66),(131,145,-53),(244,116,58),(244,116,-80),(147,41,51)])
    elif kind=='grain':
        b=''
        for x,ang in [(140,-13),(205,10),(245,25)]:
            stalk=path('M0 24V-149',i,1)
            for n in range(7):
                yy=-n*16-25;stalk+=ellipse(-8,yy,5,12,a,-32)+ellipse(8,yy,5,12,s,32)+path(f'M-10 {yy-3}L-19 {yy-27}M10 {yy-3}L19 {yy-27}',i,.5)
            b+=group(stalk,x,203,.9,ang)
    elif kind in ('flower','plum'):
        b=path('M86 225C162 168 187 122 244 24M170 156L132 71M208 86L290 74M137 183L97 126',i,1.6)
        b+=''.join(blossom(x,y,z) for x,y,z in [(241,42,.9),(187,125,1.15),(137,85,.65),(281,76,.7),(112,162,.6)])
        b+=leaf(177,148,-65,.4,s)+leaf(226,75,68,.34,s)
        if kind=='flower':b+=blossom(250,154,1.4,s)
    elif kind=='ginkgo':
        b=path('M190 206L171 145M171 145C90 144 66 85 88 37C137 70 142 43 171 18C201 52 215 64 262 38C283 95 245 146 171 145Z',i,.9,a)
        b+=''.join(path(f'M171 145Q{130+j*8} 96 {88+j*11} {40+abs(8-j)*2}',p,.8) for j in range(17))
    elif kind=='reed':
        b=''
        for n in range(8):
            x=30+n*41;y=40+(n%3)*23;b+=path(f'M{x-18} 225Q{x} 118 {x+31} {y}',i,.7)+ellipse(x+27,y+19,5,31,a,25,.65)+path(f'M{x-11} 185Q{x-43} 151 {x-31} 125',i,.6)
    elif kind=='tea':
        b=path('M70 121Q180 164 290 121L264 174Q180 202 97 174Z',i,1.2,s)+ellipse(180,120,110,24,p)+ellipse(180,120,96,16,a,0,.35)+path('M63 185Q182 225 304 185M154 83Q139 56 157 33M185 79Q208 54 189 21',i,.7)+leaf(88,116,-65,.4)+leaf(283,86,35,.6)
    elif kind=='cup':
        b=path('M92 63H241V135Q235 177 171 180Q107 179 92 135Z',i,1.2,s)+path('M241 78C313 63 300 142 240 135',i,2)+ellipse(166,64,74,18,p)+ellipse(166,65,64,12,a,.0,.7)+ellipse(173,191,113,12,s)+path('M151 38Q140 20 158 3M186 35Q202 19 188 1',i,.7)
    elif kind=='lotus':
        b=ellipse(182,165,132,37,s)+path('M50 165H314M180 165L120 136M180 165L252 140M180 165L114 190M180 165L270 190',p,1)+path('M188 164L195 89',i,1)+path('M195 105C152 100 154 67 168 62L195 89L222 56C238 83 220 101 195 105Z',i,.7,a)+path('M195 94Q176 60 195 38Q212 67 195 94Z',i,.7,p)+path('M20 209H120M245 206H340',a,.8)
    elif kind=='watermelon':
        b=path('M35 51H325A145 145 0 0 1 35 51Z',i,1,s)+path('M49 54H311A131 131 0 0 1 49 54Z',p,7,a)
        b+=''.join(ellipse(x,y,2.5,6,i,ang) for x,y,ang in [(95,79,-40),(131,119,-25),(180,146,0),(228,119,25),(264,79,40),(177,83,0)])
    elif kind=='rain':
        b=''.join(path(f'M{x} {y}l-8 24',a,.8) for x,y in [(50,24),(91,56),(138,9),(184,72),(231,34),(285,8),(319,78)])+''.join(f'<ellipse cx="182" cy="178" rx="{r}" ry="{r/8}" fill="none" stroke="{i}" stroke-width=".6" opacity=".45"/>' for r in [33,71,116,161])+path('M181 119C160 146 165 155 181 155C197 155 202 146 181 119Z',a,.7,s)
    elif kind=='insect':
        b=path('M75 185Q177 152 292 193',i,.7)+ellipse(183,114,11,39,i)+circle(183,72,9,i)+path('M180 67L164 46M187 66L205 47',i,.9)
        b+=ellipse(153,90,34,18,s,-33)+ellipse(214,90,34,18,a,33)+ellipse(154,128,32,15,a,25)+ellipse(214,129,32,15,s,-25)+path('M183 100L134 76M183 102L232 76M183 124L132 135M185 124L236 137',i,.7)+circle(83,58,13,a,.5)
    elif kind=='balance':
        b=path('M180 28A83 83 0 0 0 180 194Z',i,.7,a)+path('M180 28A83 83 0 0 1 180 194Z',i,.7,s)+path('M180 11V210M53 112H307',i,.65)+circle(53,112,3,i)+circle(307,112,3,i)
    elif kind in ('mountain','snowfield'):
        b=circle(269,49,26,s)+path('M0 179L73 77L118 133L198 43L287 141L360 104V220H0Z',a,.2,s)+path('M0 191L66 137L117 173L183 106L273 183L360 147V220H0Z',a,.4,a,.45)+path('M0 220L61 181L112 202L218 163L319 207L360 192',i,.65)
        if kind=='snowfield':b=path('M0 171Q96 142 183 174T360 166V220H0Z',s,.4,s)+path('M0 198Q125 174 216 195T360 186',a,.65)+circle(275,49,20,p)+snowflake(88,65,20)
    elif kind in ('wave','ripple'):
        b=lines(8)+circle(286,49,25,s,.8)
        if kind=='ripple':b+=path('M33 205H327',i,.5)
    elif kind=='field':
        b=path('M0 92Q180 43 360 92V220H0Z',s,0,s)+''.join(path(f'M{j*40-90} 220Q{j*27+10} 148 {j*19+75} 66',a,.9) for j in range(11))+path('M0 123Q164 70 360 126M0 172Q170 102 360 176',p,7)
    elif kind=='sun':
        b=circle(246,100,91,a)+path('M0 171H360M32 187H323M74 202H281',i,.7)+rect(0,173,360,50,p,.9)+path('M0 173H360',i,.6)
    elif kind=='frost':
        b=leaf(200,213,-21,1.6,s)+''.join(snowflake(x,y,r) for x,y,r in [(84,76,23),(250,46,17),(229,161,12)])+path('M26 185H89M278 108H331',i,.5)
    elif kind=='snow':b=snowflake(151,104,63)+snowflake(254,51,27)+snowflake(275,159,23)+circle(72,154,25,s)+circle(279,105,3,a)+circle(76,55,3,a)
    elif kind=='bowl':
        b=ellipse(180,103,118,35,s)+path('M62 105Q76 191 180 193Q284 191 298 105',i,1.3)+ellipse(180,101,105,26,p)+''.join(circle(x,y,r,s) for x,y,r in [(117,98,19),(160,86,19),(205,103,21),(245,87,17),(166,116,19)])+path('M107 204H255M146 50Q133 27 151 8M202 52Q220 27 201 10',i,.7)
    elif kind=='seal':
        b=path('M107 35L253 28L259 177L112 184Z',a,2)+path('M118 44L241 39L247 166L123 172Z',a,1)+path('M139 62V151M156 63H220M167 67V99H218M160 114H223M180 113V151M198 113V151M148 151H230',a,6)+path('M279 54V174M286 70V141',i,.5)
    elif kind=='lantern':
        b=path('M180 0V38M160 39H200M160 156H200M180 156V197',i,1)+ellipse(180,97,62,59,a)+ellipse(180,97,39,59,s,0,.65)+path('M180 40V155M130 64H230M120 127H240',i,.7)+''.join(path(f'M{x} 194V215',a,2) for x in range(170,191,5))+circle(65,104,4,s)+circle(293,46,11,s)
    elif kind=='boat':
        b=path('M31 144Q175 185 330 127L290 181Q180 208 69 179Z',i,1,a)+path('M194 37V152L103 134Z',i,.7,s)+path('M200 41L259 132H201Z',i,.7,p)+path('M3 200Q61 184 120 202T245 201T363 204',i,.7)+leaf(47,92,-35,.62)
    elif kind in ('stars','firefly'):
        b=''.join(circle(x,y,r,s if n%3 else a) for n,(x,y,r) in enumerate([(21,156,1),(56,57,2),(93,187,2),(124,95,3),(155,36,1),(189,151,1),(229,77,3),(278,129,2),(318,30,2),(344,188,1),(230,193,1),(76,120,1)]))
        if kind=='stars':b+=path('M56 57L124 95L229 77L278 129',a,.55)+path('M272 29H286M279 22V36',a,.9)
        else:b+=sprig(191,240,10,s)+circle(87,90,21,a,.12)+circle(87,90,3,a)+circle(268,145,14,a,.12)
    elif kind=='moon':
        b=circle(224,99,76,a)+circle(245,80,67,p)+path('M43 182H318M72 195H280',i,.65)+circle(64,57,2,s)+circle(291,28,2,s)
    elif kind=='calendar':
        b=rect(80,38,199,156,s)+rect(91,45,178,142,p)+path('M90 77H269M127 29V56M230 29V56M121 105H167M121 130H240M121 153H214',i,1)+path('M230 187V152H269Z',i,.8,a)
    elif kind=='ribbon':
        b=''.join(path(f'M-15 {47+n*14}C85 {180-n*2} 216 {-12+n*14} 374 {109+n*14}',[a,s,i][n%3],9,opacity=.5 if n==4 else 1) for n in range(5))
    elif kind=='tools':
        b=path('M106 48L145 87L129 104L89 64L71 79L58 66L95 29L113 42Z',i,1,a)+path('M130 97L242 199L258 181L145 87',i,1,s)+path('M268 32A31 31 0 0 1 237 83L125 198L108 181L218 69A31 31 0 0 1 249 20L234 41L248 57Z',i,1,p)
    elif kind=='arrow':
        b=path('M31 162L190 62L153 40L235 24L266 105L224 89L75 194Z',i,1.2,a)+path('M104 204L297 80M278 78L298 78L299 100',i,1)+circle(51,52,17,s)
    elif kind=='pinwheel':
        b=path('M180 107V220',i,1.4)+path('M180 107L96 23L173 25Z',i,.7,a)+path('M180 107L264 23L263 101Z',i,.7,s)+path('M180 107L264 190L186 189Z',i,.7,a)+path('M180 107L96 190L97 111Z',i,.7,s)+circle(180,107,7,p)+circle(180,107,2,i)
    elif kind=='book':
        b=path('M178 52Q107 15 43 48V175Q102 151 178 190Q247 151 317 175V48Q247 15 178 52Z',i,1,s)+path('M178 52V190M53 167Q116 145 169 176M187 176Q251 146 307 166',p,2)+''.join(path(f'M67 {77+j*18}Q114 {65+j*18} 154 {84+j*18}M204 {84+j*18}Q249 {65+j*18} 291 {77+j*18}',i,.55) for j in range(4))
    elif kind=='frame':
        b=rect(64,29,231,170,s)+rect(77,42,205,142,p)+path('M93 169L152 103L196 146L236 85L269 169',a,1.1)+circle(132,78,18,s)+path('M34 55V15H75M284 207H325V166',i,.7)
    elif kind=='pine':
        b=''
        for x,y,ang,z in [(157,205,-23,1),(226,223,29,.85)]:
            st=path('M0 0V-190',i,1.1)
            for n in range(12):
                yy=-n*14-12;w=39-n*2;st+=path(f'M0 {yy}L{-w} {yy-26}M0 {yy}L{w} {yy-26}',a,1)
            b+=group(st,x,y,z,ang)
        b+=circle(107,97,11,s)+circle(248,115,9,s)+circle(166,158,8,s)
    elif kind=='pumpkin':
        b=path('M178 54Q163 25 193 19L203 28Q179 36 189 58',i,2,s)+ellipse(181,122,91,72,a)+ellipse(181,122,53,72,s,0,.4)+path('M127 108L146 84L161 111Z M203 111L218 84L237 108Z M128 143Q180 188 234 143L210 157L195 149L179 165L162 151Z',i,1,i)
    elif kind=='globe':
        b=circle(179,110,85,s)+path('M107 63L148 48L179 72L159 101L134 110L117 151L94 115Z M207 103L241 81L258 117L231 157L203 174L189 143Z',a,.7,a)+f'<ellipse cx="179" cy="110" rx="39" ry="85" fill="none" stroke="{i}" stroke-width=".55"/>'+path('M94 110H264M111 61Q179 94 248 61M111 162Q179 128 248 162',i,.55)
    elif kind=='tabs':
        b=rect(81,34,195,171,s)+rect(64,47,196,171,p)+path('M64 47H260V218H64Z',i,.7)+rect(259,64,27,31,a)+rect(259,105,22,31,s)+rect(259,146,18,31,a,.6)+path('M89 91H215M89 119H229M89 147H201M89 175H220',i,.65)
    elif kind=='ticket':
        b=path('M39 51H321V85A18 18 0 0 0 321 121V162H39V121A18 18 0 0 0 39 85Z',i,1,s)+path('M245 52V162',i,.7)+''.join(path(f'M{x} 85V130',i,1 if x%3 else 3) for x in range(265,302,4))+path('M66 78H159M66 100H215M66 141H137',i,1)+circle(202,133,9,a)
    elif kind=='note':
        b=path('M62 54L280 29L300 190L82 211Z',i,.65,s)+path('M82 65L279 44L291 179L94 197Z',p,.6,p)+group(rect(-25,-8,50,16,a,.65),170,47,1,-7)+path('M107 92L254 76M112 118L237 105M116 143L266 127M123 170L204 161',i,.75)
    elif kind=='track':
        b=''.join(f'<rect x="{34+n*14}" y="{15+n*14}" width="{292-n*28}" height="{188-n*28}" rx="{94-n*14}" fill="none" stroke="{a if n%2==0 else i}" stroke-width="{5 if n==0 else 1}"/>' for n in range(5))+path('M180 12V86M220 134V210',i,.8)
    elif kind=='orbit':
        b=circle(180,108,20,a)+''.join(f'<ellipse cx="180" cy="108" rx="133" ry="42" transform="rotate({ang} 180 108)" fill="none" stroke="{i}" stroke-width=".7"/>' for ang in [0,60,120])+circle(293,91,7,s)+circle(139,26,6,a)+path('M33 201H327M180 9V211',i,.4)
    elif kind=='sound':
        # Fixed SVG coordinates keep source bytes stable across platform math libraries.
        wave = [
            (92.0, 128.0),
            (89.68160065623658, 130.31839934376342),
            (83.05717034907941, 136.94282965092057),
            (73.07182137864663, 146.92817862135337),
            (61.150170760341325, 158.84982923965867),
            (48.99308907693614, 171.00691092306386),
            (38.33503603285476, 181.66496396714524),
            (30.696603823986052, 189.30339617601396),
            (27.167573140817566, 192.83242685918242),
            (28.25143336304029, 191.7485666369597),
            (33.79354936278145, 186.20645063721855),
            (43.00322341100349, 176.9967765889965),
            (54.56650459880347, 165.43349540119652),
            (66.83365117125535, 153.16634882874465),
            (78.05450038599474, 141.94549961400526),
            (86.6281655072727, 133.37183449272732),
            (91.33143548334655, 128.66856451665345),
            (91.49329135876577, 128.50670864123424),
            (87.0906410378161, 132.9093589621839),
            (78.75161385064582, 141.24838614935416),
            (67.66594488392332, 152.33405511607668),
            (55.41523460888716, 164.58476539111285),
            (43.747300789370044, 176.25269921062994),
            (34.3268160475407, 185.67318395245928),
            (28.497807807607828, 191.50219219239216),
            (27.09190492361769, 192.90809507638232),
            (30.309688584717236, 189.69031141528276),
            (37.69207525070544, 182.30792474929456),
            (48.185814435315635, 171.81418556468435),
            (60.29375672074926, 159.70624327925074),
            (72.28845315630646, 147.71154684369355),
            (82.4586116592279, 137.5413883407721),
            (89.35324830341258, 130.64675169658742),
            (91.98870025369952, 128.01129974630047),
            (89.98896565950011, 130.0110343404999),
            (83.63934811286926, 136.36065188713076),
            (73.84575217708444, 146.15424782291558),
            (62.00543732233679, 157.99456267766323),
            (49.80766989873097, 170.19233010126902),
        ]
        b=''.join(path(f'M{28+n*8} {low}V{high}',a if n%4 else s,3) for n,(low,high) in enumerate(wave))+path('M17 110H343',i,.6)
    elif kind=='awning':
        b=path('M47 64H313L331 106H29Z',i,.9,p)+''.join(path(f'M{47+n*44} 65L{29+n*50} 106H{54+n*50}L{69+n*44} 65Z',a,0,a) for n in range(6))+path('M49 108V199H310V108M75 195V136H158V195M187 131H285V171H187Z',i,1)+path('M29 106Q41 125 54 106Q66 125 79 106Q91 125 104 106Q116 125 129 106Q141 125 154 106Q166 125 179 106Q191 125 204 106Q216 125 229 106Q241 125 254 106Q266 125 279 106Q291 125 304 106Q316 125 331 106',i,.8)
    elif kind=='timeline':
        b=path('M33 151H326M77 151V61M179 151V96M283 151V31',i,.8)+''.join(circle(x,y,5,a) for x,y in [(77,61),(179,96),(283,31)])+''.join(rect(x-16,y+17,32,3,s) for x,y in [(77,61),(179,96),(283,31)])+path('M33 184H327',i,.4)
    elif kind=='beam':
        b=path('M28 186L172 13L328 186Z',a,0,s)+path('M60 186L172 13L273 186Z',a,0,a,.8)+path('M95 186L172 13L225 186Z',a,0,p,.5)+path('M0 186H360M172 0V218',i,.6)
    elif kind=='link':
        b=f'<rect x="72" y="61" width="139" height="69" rx="34" transform="rotate(-30 141 95)" stroke="{a}" stroke-width="18" fill="none"/><rect x="150" y="99" width="139" height="69" rx="34" transform="rotate(-30 219 133)" stroke="{s}" stroke-width="18" fill="none"/>'+path('M165 94L198 128',p,2)
    elif kind=='basket':
        b=path('M78 108H281L254 195H103Z',i,1,s)+path('M117 108Q180-15 242 108',i,2)+''.join(path(f'M{x} 114L{x+8} 189',i,.6) for x in range(100,261,20))+''.join(path(f'M94 {y}H266',i,.6) for y in range(128,190,16))+leaf(172,110,-35,.7)+blossom(239,96,.6)
    elif kind=='knit':
        b=path('M134 15L217 22L202 205L120 199Z',i,.8,s)+''.join(path(f'M{143+col*20} {38+row*22}l7 9l-9 8',a,2) for col in range(3) for row in range(7))+''.join(path(f'M{x} 201l-4 18',i,.9) for x in range(125,201,10))+snowflake(277,68,20)+circle(83,144,23,a,.35)
    elif kind=='envelope':
        b=path('M38 55H322V187H38Z',i,1,p)+path('M38 55L180 143L322 55M38 187L145 121M322 187L215 121',i,1)+rect(250,67,44,42,s)+path('M257 73H287V102H257Z',a,.7)+path('M70 88H122M70 98H101',i,.6)
    elif kind=='film':
        b=rect(13,27,334,171,i)+rect(31,47,141,131,s)+rect(184,47,145,131,a)+path('M31 167L84 84L172 167M184 163L231 121L260 142L301 77L329 164',p,1.2)+circle(128,77,18,p)
        b+=''.join(rect(x,y,12,7,p) for x in range(24,331,25) for y in [33,184])
    elif kind in ('arch','window'):
        b=''.join(path(f'M{70+j*12} 216V{89+j*4}A{110-j*12} {78-j*5} 0 0 1 {290-j*12} {89+j*4}V216',i,.8) for j in range(5 if kind=='arch' else 2))+rect(89,157,40,60,a,.7)+path('M39 216H323',i,.8)
        if kind=='window':b+=path('M180 22V216M83 114H278',i,1.2)+circle(239,76,25,s)+path('M93 192L131 156L160 183L200 148L273 195',a,.9)
    elif kind=='cutpaper':
        b=path('M28 77L76 34L157 56L175 197L64 219L24 172Z',a,0,s)+path('M150 78L225 20L332 69L316 204L187 214L145 151Z',a,0,a)+path('M217 44L300 83L291 179L207 190L177 146Z',p,1)+path('M46 186L120 75',i,.7)
    elif kind=='cloud':
        b=path('M52 145C4 142 21 84 66 90C70 35 143 35 158 79C207 52 242 86 224 124C265 130 246 167 210 164H66Z',s,0,s)+path('M203 78C181 77 183 45 210 45C219 12 257 16 267 43C292 32 319 47 312 69C339 77 330 96 304 96H222',a,.8,p)+path('M69 185H282M118 199H238',i,.5)
    elif kind=='gear':
        b=''
        for x,y,r,c in [(139,106,65,a),(242,162,39,s)]:
            pts=[]
            for n in range(48):
                rad=r*(1 if n%4 in (1,2) else .82);ang=n*math.pi/24;pts.append(f'{x+rad*math.cos(ang):.2f},{y+rad*math.sin(ang):.2f}')
            b+=f'<polygon points="{" ".join(pts)}" fill="{c}" stroke="{i}" stroke-width=".7"/>'+circle(x,y,r*.39,p)+path(f'M{x-r*.3} {y}H{x+r*.3}M{x} {y-r*.3}V{y+r*.3}',i,.65)
    else:raise ValueError('Unknown motif: '+kind)
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 360 230" aria-hidden="true" focusable="false" style="display:block;width:100%;height:auto">{b}</svg>'
