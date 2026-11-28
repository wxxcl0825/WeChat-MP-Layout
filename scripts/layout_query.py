#!/usr/bin/env python3
"""Search reusable recipes, styles and theme plans."""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "references" / "layout"


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("query", nargs="?", default="")
    p.add_argument("--aesthetic", action="store_true", help="Search content-to-art-direction relationships")
    p.add_argument("--styles", action="store_true", help="Search the 24 editable composition studies")
    p.add_argument("--decorations", action="store_true", help="Search 28 measured decoration relationships")
    p.add_argument("--themes", action="store_true", help="Search 100 topic and color design plans")
    p.add_argument("--category", help="Theme category: 节气/节日/事件/季节/物象/颜色")
    p.add_argument("--color", help="Required color family")
    p.add_argument("--mood", help="Required mood")
    p.add_argument("--composition", help="Required composition ID or Chinese name")
    p.add_argument("--all-terms", action="store_true", help="Require all theme query terms")
    p.add_argument("--offset", type=int, default=0)
    p.add_argument("--feature", action="append", default=[], help="Required feature; repeatable, AND semantics")
    p.add_argument("--limit", type=int, default=8)
    p.add_argument("--id", help="Return the complete object for one exact ID")
    p.add_argument("--contributions", action="store_true", help="Search reviewed community or personal bundles")
    p.add_argument("--library", type=Path, help="Library directory, default assets/contributions")
    args = p.parse_args()
    if args.library and not args.contributions:p.error("--library requires --contributions")
    if args.contributions:
        if any([args.aesthetic,args.styles,args.themes,args.decorations,args.category,args.color,args.mood,args.composition,args.all_terms,args.feature,args.offset]):p.error("Contribution search accepts query, --id, --library and --limit")
        library = args.library or ROOT.parents[1] / 'assets/contributions'
        from contribute import check
        rows=[]
        for manifest in sorted(library.glob('*/manifest.json')):
            entry=check(manifest.parent,True)
            if (not args.id or entry['id']==args.id) and all(t in json.dumps(entry,ensure_ascii=False).lower() for t in args.query.lower().split()):
                rows.append({**entry,'bundle':manifest.parent.relative_to(library).as_posix(),'source_html':entry['id']+'/source.html','preview':entry['id']+'/builds/default/preview/article-390-full.png'})
        if args.id and not rows:p.error("Unknown contribution ID")
        print(json.dumps({'matches':len(rows),'results':rows[:max(0,args.limit)]},ensure_ascii=False,indent=2));return
    if sum([args.aesthetic,args.styles,args.themes,args.decorations])>1:
        p.error("Choose one of --aesthetic, --styles, --themes or --decorations")
    if args.limit<0 or args.offset<0:p.error("--limit and --offset must be nonnegative")
    if not args.themes and any([args.category,args.color,args.mood,args.composition,args.all_terms,args.offset]):
        p.error("Theme facets and offsets require --themes")
    if args.themes:
        from theme_query import search_themes
        from theme_render import themes
        if args.feature:p.error("Use --color/--mood/--composition for theme facets")
        if args.id:
            result=next((r for r in themes() if r['id']==args.id),None)
            if result is None:p.error(f"Unknown theme ID {args.id}")
        else:
            result=search_themes(args.query,args.category,args.color,args.mood,args.composition,args.limit,args.offset,args.all_terms)
        print(json.dumps(result,ensure_ascii=False,indent=2))
        return
    if args.decorations:
        rows=json.loads((ROOT.parent/'aesthetics/decorations.json').read_text())['recipes']
        if args.id:
            result=next((r for r in rows if r['id']==args.id),None)
            if result is None:p.error(f"Unknown decoration ID {args.id}")
        else:
            hits=[r for r in rows if all(t in json.dumps(r,ensure_ascii=False).lower() for t in args.query.lower().split())]
            result={'matches':len(hits),'results':hits[:args.limit]}
        print(json.dumps(result,ensure_ascii=False,indent=2));return
    source_path = ROOT.parent / "aesthetics/styles.json" if args.styles else ROOT.parent / "aesthetics/families.json" if args.aesthetic else ROOT / "data/recipes.json"
    data = json.loads(source_path.read_text())
    rows = data["styles" if args.styles else "families" if args.aesthetic else "recipes"]
    if args.id:
        found = next((r for r in rows if r["id"] == args.id), None)
        if found is None:
            p.error(f"Unknown ID {args.id}")
        print(json.dumps(found, ensure_ascii=False, indent=2))
        return
    result = []
    for r in rows:
        features = r.get("features", r.get("source_features", []))
        haystack = json.dumps(r, ensure_ascii=False).lower()
        if args.query.lower() not in haystack or not set(args.feature).issubset(features):
            continue
        fields = ["id","name","fit","signature","invariants","headline_design","source_html","example","code"] if args.styles else ["id","intent","content_fit","avoid","relations","code_recipes"] if args.aesthetic else ["id","intent","compatibility","params","constraints"]
        result.append({k:r[k] for k in fields})
    print(json.dumps({"matches":len(result),"results":result[:max(0,args.limit)]},ensure_ascii=False,indent=2))


if __name__ == "__main__":
    main()
