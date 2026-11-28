"""Rank content/color themes with visible match reasons and composition diversity."""
import json
import re
from collections import Counter
from theme_render import DATA

SYNONYMS={'春日':'春天','夏日':'夏天','秋日':'秋天','冬日':'冬天','冬季':'冬天','春季':'春天','夏季':'夏天','秋季':'秋天','温馨':'温暖','清爽':'清透','科技感':'科技','怀旧':'复古','低饱和度':'低饱和','克制高级':'克制','节庆':'节日','色彩':'颜色','色系':'颜色'}
FIELDS={'name':10,'keywords':8,'colors':5,'moods':4,'category':3,'composition_name':3}

def norm(word):return SYNONYMS.get(word,word).lower()
def values(r,field):
    v=r.get(field,[]);return [norm(x) for x in ([v] if isinstance(v,str) else v)]
def tokenize(query,rows):
    # Longest phrase first avoids interpreting 春节 as an arbitrary 春 substring.
    vocab=set(SYNONYMS)
    for r in rows:
        for f in FIELDS:vocab.update(values(r,f))
        vocab.add(r['id'])
    vocab=sorted((x for x in vocab if x),key=lambda x:(-len(x),x))
    out=[]
    for part in re.split(r'[\s,，/、;；]+',query.strip().lower()):
        if not part:continue
        if part in vocab:out.append(norm(part));continue
        rest=part
        while rest:
            token=next((v for v in vocab if rest.startswith(v)),None)
            if token:out.append(norm(token));rest=rest[len(token):]
            else:
                # Retain unknown segments: do not silently discard user constraints.
                at=next((j for j in range(1,len(rest)) if any(rest[j:].startswith(v) for v in vocab)),len(rest))
                word=rest[:at]
                if word not in {'的','与','和','风格','主题','排版','适合','需要','一个','一种'}:out.append(word)
                rest=rest[at:]
    return list(dict.fromkeys(out))

def search_themes(query='',category=None,color=None,mood=None,composition=None,limit=8,offset=0,all_terms=False):
    rows=json.loads(DATA.read_text())['themes'];tokens=tokenize(query,rows)
    if query.strip() and not tokens:return {'total':100,'matches':0,'query_terms':[],'results':[],'hint':'请给出具体题材、色系或气质词。'}
    pool=[]
    for r in rows:
        if category and norm(category) not in values(r,'category'):continue
        if color and not any(norm(color) in x for x in values(r,'colors')):continue
        if mood and not any(norm(mood) in x for x in values(r,'moods')):continue
        if composition and composition not in {r['composition'],r['composition_name']}:continue
        hits=[];score=0
        for token in tokens:
            fields=[f for f in FIELDS if any(token==v or (len(token)>=2 and token in v) for v in values(r,f))]
            if token==r['id']:fields=['id']
            if fields:
                score+=max(FIELDS.get(f,30) for f in fields);hits.append({'term':token,'fields':fields})
        if tokens and (not hits or (all_terms and len(hits)!=len(tokens))):continue
        # Complete query coverage dominates marginal scoring differences.
        score+=len(hits)*12
        if norm(query)==norm(r['name']):score+=30
        pool.append((score,r,hits))
    ordered=[];counts=Counter();cats=Counter()
    # Deterministic diversity-aware order; penalties do not outweigh a full extra term.
    while pool:
        best=max(range(len(pool)),key=lambda n:(pool[n][0]-counts[pool[n][1]['composition']]*4-cats[pool[n][1]['category']]*2,-pool[n][1]['number']))
        score,r,hits=pool.pop(best);ordered.append((score,r,hits));counts[r['composition']]+=1;cats[r['category']]+=1
    compact=[]
    for score,r,hits in ordered[offset:offset+limit]:
        compact.append({k:r[k] for k in ['id','name','category','colors','moods','composition','composition_name','aesthetic_thesis','source_html','example']}|{'score':score,'matched':hits,'unmatched':[t for t in tokens if t not in {x['term'] for x in hits}],'detail_command':f'python3 scripts/layout_query.py --themes --id {r["id"]}'})
    return {'total':len(rows),'matches':len(ordered),'query_terms':tokens,'offset':offset,'limit':limit,'categories':dict(Counter(r['category'] for _,r,_ in ordered)),'facets':{'colors':dict(Counter(c for _,r,_ in ordered for c in r['colors'])),'moods':dict(Counter(m for _,r,_ in ordered for m in r['moods']))},'results':compact,'selection_note':'按匹配度与构图差异提供候选；未匹配词明确保留。先看预览再取代码；不得把候选排序当成审美认可。'}
