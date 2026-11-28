#!/usr/bin/env python3
"""Dependency-free, declarative HTML/SVG renderer for agent-authored layouts.

Article output has inline CSS and no JavaScript. See references/layout/guide.md for the
difference between generated HTML, reference renderer DOM, and WeChat verification.
"""
from __future__ import annotations
import argparse
import copy
import html
import json
import math
import re
from pathlib import Path
from ornaments import svg_ornament

ROOT = Path(__file__).resolve().parents[1] / "references" / "layout"


class SpecError(ValueError):
    pass


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def esc(value):
    return html.escape(str(value), quote=True)


def number(value, name, minimum=0, maximum=10000):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise SpecError(f"{name}: finite number required")
    if not minimum <= value <= maximum:
        raise SpecError(f"{name}: expected {minimum}..{maximum}, got {value}")
    return value


def unit(value):
    return f"{value:g}px"


STYLE = {
    "color": "color", "background": "background-color", "fontSize": "font-size",
    "fontWeight": "font-weight", "lineHeight": "line-height", "letterSpacing": "letter-spacing",
    "align": "text-align", "radius": "border-radius", "padding": "padding", "margin": "margin",
    "borderWidth": "border-width", "borderColor": "border-color", "borderStyle": "border-style",
    "shadow": "box-shadow", "textShadow": "text-shadow", "opacity": "opacity",
    "maxWidth": "max-width", "writingMode": "writing-mode", "gradient": "background-image",
    "textDecoration": "text-decoration", "width": "width",
    "fontFamily": "font-family", "fontStyle": "font-style", "height": "height",
    "minHeight": "min-height", "overflow": "overflow", "transform": "transform",
    "borderLeftWidth": "border-left-width", "borderRightWidth": "border-right-width",
    "borderTopWidth": "border-top-width", "borderBottomWidth": "border-bottom-width",
}
PIXEL = {"fontSize", "letterSpacing", "radius", "borderWidth", "maxWidth", "width", "height", "minHeight", "borderLeftWidth", "borderRightWidth", "borderTopWidth", "borderBottomWidth"}


def css(style):
    out = []
    for key, value in style.items():
        if key not in STYLE:
            raise SpecError(f"Unknown style property: {key}")
        if key in {"padding", "margin"}:
            vals = value if isinstance(value, list) else [value]
            if not 1 <= len(vals) <= 4:
                raise SpecError(f"{key}: 1..4 spacing values required")
            value = " ".join(unit(number(v, key, -200 if key == "margin" else 0, 400)) for v in vals)
        elif key in PIXEL and isinstance(value, (float, int)):
            value = unit(number(value, key, -10 if key == "letterSpacing" else 0, 2000))
        else:
            value = str(value)
        if re.search(r"[;{}<>\\]|url\s*\(|expression\s*\(|javascript", value, re.I):
            raise SpecError(f"Unsafe CSS value for {key}")
        out.append(f"{STYLE[key]}:{value}")
    if style.get("borderWidth") and "borderStyle" not in style:
        out.append("border-style:solid")
    return ";".join(out)


def tag(name, inner="", style="", attrs=None):
    attrs = attrs or {}
    a = "".join(f' {k}="{esc(v)}"' for k, v in attrs.items())
    if style:
        a += f' style="{esc(style)}"'
    if name in {"img", "br"}:
        return f"<{name}{a}>"
    return f"<{name}{a}>{inner}</{name}>"


class Renderer:
    def __init__(self, spec):
        self.spec = copy.deepcopy(spec)
        self.registry = read_json(ROOT / "data/recipes.json")
        self.recipes = {r["id"]: r for r in self.registry["recipes"]}
        themes = read_json(ROOT / "data/themes.json")["themes"]
        requested = spec.get("theme", "editorial")
        if isinstance(requested, str):
            if requested not in themes:
                raise SpecError(f"Unknown theme: {requested}")
            self.theme = copy.deepcopy(themes[requested]["tokens"])
        elif isinstance(requested, dict):
            self.theme = {**themes["editorial"]["tokens"], **requested}
        else:
            raise SpecError("theme must be a name or token object")
        self.assets = spec.get("assets", {})
        self.warnings = []
        self.sequence = 0
        self.expanded = []

    def warn(self, code, message):
        if not any(w["code"] == code and w["message"] == message for w in self.warnings):
            self.warnings.append({"code": code, "message": message})

    def resolve(self, value, params, slots):
        if isinstance(value, dict):
            if set(value) == {"$"}:
                parts = value["$"].split(".")
                scope = {"params": params, "theme": self.theme}
                try:
                    for part in parts:
                        scope = scope[part]
                except (KeyError, TypeError) as error:
                    raise SpecError(f"Unresolved reference {value['$']}") from error
                return copy.deepcopy(scope)
            if set(value) == {"$slot"}:
                if value["$slot"] not in slots:
                    raise SpecError(f"Missing slot {value['$slot']}")
                return copy.deepcopy(slots[value["$slot"]])
            return {k: self.resolve(v, params, slots) for k, v in value.items()}
        if isinstance(value, list):
            output = []
            for v in value:
                resolved = self.resolve(v, params, slots)
                if isinstance(v, dict) and set(v) == {"$slot"} and isinstance(resolved, list):
                    output.extend(resolved)
                else:
                    output.append(resolved)
            return output
        return value

    def expand(self, node, depth=0):
        if depth > 30:
            raise SpecError("Maximum composition depth exceeded")
        if not isinstance(node, dict):
            raise SpecError("Each node must be an object")
        if "use" in node:
            rid = node["use"]
            if rid not in self.recipes:
                raise SpecError(f"Unknown recipe: {rid}")
            recipe = self.recipes[rid]
            supplied = node.get("params", {})
            unknown = set(supplied) - set(recipe["params"])
            if unknown:
                raise SpecError(f"{rid}: unknown parameters {sorted(unknown)}")
            params = {k: copy.deepcopy(v["default"]) for k, v in recipe["params"].items()}
            params.update(supplied)
            for k, contract in recipe["params"].items():
                v = params[k]
                if contract["type"] == "number":
                    number(v, f"{rid}.{k}", contract.get("minimum", 0), contract.get("maximum", 10000))
                elif not isinstance(v, str):
                    raise SpecError(f"{rid}.{k}: string required")
            unknown_slots = set(node.get("slots", {})) - set(recipe["slots"])
            if unknown_slots:
                raise SpecError(f"{rid}: unknown slots {unknown_slots}")
            defaults = self.resolve(recipe["slots"], params, {})
            slots = {**defaults, **node.get("slots", {})}
            expanded = self.resolve(recipe["tree"], params, slots)
            return self.expand(expanded, depth + 1)
        out = copy.deepcopy(node)
        if "children" in out:
            out["children"] = [self.expand(c, depth + 1) for c in out["children"]]
        return self.resolve(out, {}, {})

    def asset(self, identifier):
        if identifier not in self.assets:
            raise SpecError(f"Unresolved asset: {identifier}")
        asset = self.assets[identifier]
        url = asset.get("url", "")
        if re.match(r"^https?://[^\s<>\"']+$", url):
            self.warn("ASSET_REMOTE", "图片依赖外链；发布前必须确认已转存到可用素材地址。")
        elif url and not re.search(r"[\x00-\x1f<>\"']|^[a-zA-Z][a-zA-Z0-9+.-]*:|^//", url):
            self.warn("ASSET_LOCAL", "本地图片路径相对布局输入；统一入口会打包图片，发布前仍需转存。")
        else:
            raise SpecError(f"Asset {identifier} requires an HTTP(S) URL or local path")
        return asset

    def render_node(self, n, ancestors=()):
        self.sequence += 1
        kind = n.get("type")
        sty = "box-sizing:border-box;" + css(n.get("style", {}))
        if kind in {"row", "scroll", "canvas", "svg_scene"} and ancestors.count(kind) > 0:
            self.warn("NESTED_COMPLEX", f"嵌套 {kind} 需要检查触发、宽度和裁切。")
        child_html = lambda: [self.render_node(c, ancestors + (kind,)) for c in n.get("children", [])]
        if kind == "text":
            spans = n.get("runs")
            if spans is not None:
                content = "".join(tag("span", esc(r.get("text", "")).replace("\n", "<br>"), css(r.get("style", {}))) for r in spans)
            else:
                content = esc(n.get("text", "")).replace("\n", "<br>")
            return tag("p", content, "margin:0;overflow-wrap:break-word;" + sty)
        if kind == "box":
            return tag("section", "".join(child_html()), sty)
        if kind == "ornament":
            self.warn("DECORATIVE_SVG", "装饰 SVG 与正文分开；若导入通道不保留 SVG，栅格化该局部装饰并保留正文。")
            try:
                return svg_ornament(n.get("motif"), ink=n.get("ink",self.theme["primary"]), accent=n.get("accent",self.theme["line"]), paper=n.get("paper",self.theme["page"]), seed=n.get("seed",7), density=n.get("density",1), stroke=n.get("stroke",1), namespace=f"{self.namespace}-orn{self.sequence}", style=css(n.get("style",{})))
            except ValueError as error:
                raise SpecError(str(error)) from error
        if kind == "frame":
            variant=n.get("variant","open-corners")
            inset=number(n.get("inset",20),"frame.inset",8,64)
            ink=esc(self.theme["primary"]);line=esc(self.theme["line"])
            body=tag("section","".join(child_html()),f"padding:{unit(inset)};box-sizing:border-box")
            if variant=="open-corners":
                def corners(bottom=False):
                    edge="bottom" if bottom else "top"
                    a=tag("section","",f"width:30px;height:14px;border-left:1px solid {ink};border-{edge}:1px solid {ink}")
                    b=tag("section","",f"width:58px;height:14px;border-right:1px solid {line};border-{edge}:1px solid {line}")
                    return tag("section",a+b,"display:flex;justify-content:space-between")
                return tag("section",corners()+body+corners(True),sty)
            if variant=="perforated-paper":
                holes="".join(tag("span","",f"width:6px;height:7px;background:{esc(self.theme['page'])};display:inline-block") for _ in range(15))
                top=tag("section",holes,"display:flex;justify-content:space-between;padding:8px 12px 0")
                fold=tag("section",tag("span","",f"display:block;width:0;height:0;border-left:20px solid {line};border-bottom:20px solid {esc(self.theme['page'])}"),"display:flex;justify-content:flex-end")
                return tag("section",top+body+fold,f"background:{esc(self.theme['surface'])};"+sty)
            if variant=="grid-paper":
                return tag("section",body,"background-image:linear-gradient(rgba(110,130,110,.08) 1px,transparent 1px),linear-gradient(90deg,rgba(110,130,110,.08) 1px,transparent 1px);background-size:18px 18px;"+sty)
            if variant=="inset-rule":
                return tag("section",body,f"border-left:1px solid {line};border-bottom:1px solid {line};margin-left:7px;"+sty)
            raise SpecError(f"Unknown frame variant: {variant}")
        if kind == "editorial_heading":
            title=esc(n.get("title",""));label=esc(n.get("label",""));index=esc(n.get("number","01"))
            ink=esc(self.theme["primary"]);pale=esc(self.theme["line"]);txt=esc(self.theme["text"])
            variant=n.get("variant","folded-index")
            size=number(n.get("titleSize",18),"editorial_heading.titleSize",12,40)
            if len(n.get("number","01"))>6:self.warn("LONG_INDEX","编号超过 6 字；改用独立文本标题，避免挤压主体。")
            if variant=="folded-index":
                lead=tag("section","",f"width:14px;flex:0 0 14px;border-top:1px solid {pale};margin-top:10px")
                number_html=tag("section",index,f"background:{ink};color:{esc(self.theme['page'])};font-size:16px;font-weight:700;line-height:2.9;padding:0 8px;flex:0 0 auto")
                fold=tag("section","<br>",f"width:10px;height:10px;box-sizing:border-box;border-left:10px solid {pale};border-top:10px solid transparent;font-size:0;line-height:0",{"aria-hidden":"true","data-decoration":"fold"})
                line_html=tag("section",fold,f"height:10px;border-bottom:1px solid {pale}")
                title_html=tag("section",tag("span",title,f"font-size:{unit(size)};color:{txt};font-weight:700;line-height:1.5")+(tag("span",label,f"display:inline-block;max-width:calc(100% - 7px);box-sizing:border-box;overflow-wrap:anywhere;background:{pale};font-size:10px;color:{txt};padding:1px 5px;letter-spacing:.5px;margin-left:7px") if label else ""),"padding:4px 8px;overflow-wrap:break-word")
                return tag("section",lead+number_html+tag("section",line_html+title_html,"min-width:0;flex:1 1 0%"),"display:flex;align-items:flex-start;width:100%;box-sizing:border-box;"+sty)
            if variant=="margin-index":
                num=tag("section",index,f"flex:0 0 52px;font-size:42px;font-family:Georgia,serif;color:{pale};line-height:1")
                rest=tag("section",tag("p",label,f"margin:0 0 7px;font-size:10px;letter-spacing:1.8px;color:{ink}")+tag("p",title,f"margin:0;font-size:{unit(size)};line-height:1.5;color:{txt};font-weight:600"),f"border-top:1px solid {ink};padding-top:8px;flex:1;min-width:0;overflow-wrap:break-word")
                return tag("section",num+rest,"display:flex;align-items:flex-start;"+sty)
            raise SpecError(f"Unknown editorial heading variant: {variant}")
        if kind == "stack":
            gap = number(n.get("gap", 16), "stack.gap", 0, 160)
            return tag("section", "".join(tag("section", s, f"margin-top:{unit(gap if i else 0)};box-sizing:border-box") for i, s in enumerate(child_html())), sty)
        if kind == "row":
            children = child_html()
            if not children:
                raise SpecError("row requires children")
            gap = number(n.get("gap", 12), "row.gap", 0, 80)
            weights = n.get("weights", [1] * len(children))
            if len(weights) != len(children):
                raise SpecError("row.weights must match the number of children")
            if len(children) > 3:
                self.warn("DENSE_COLUMNS", "超过三列时应限制为短标签或图片，避免长文本。")
            align = n.get("align", "stretch")
            if align not in {"stretch", "center", "flex-start", "flex-end"}:
                raise SpecError("Invalid row alignment")
            parts = []
            for i, (s, weight) in enumerate(zip(children, weights)):
                number(weight, "row.weight", 0.01, 100)
                parts.append(tag("section", s, f"box-sizing:border-box;min-width:0;flex:{weight:g} 1 0%;margin-right:{unit(gap if i<len(children)-1 else 0)}"))
            return tag("section", "".join(parts), f"display:flex;flex-flow:row;align-items:{align};" + sty)
        if kind == "rule":
            width = number(n.get("thickness", 1), "rule.thickness", 0.5, 12)
            mode = n.get("pattern", "solid")
            if mode not in {"solid", "dashed", "dotted"}:
                raise SpecError("Invalid line pattern")
            return tag("section", "", f"height:0;border-top:{unit(width)} {mode} {esc(self.theme['line'])};" + sty)
        if kind == "spacer":
            return tag("section", "", f"height:{unit(number(n.get('height',16),'spacer.height',0,200))};line-height:0")
        if kind == "placeholder":
            self.warn("PLACEHOLDER", "存在素材占位节点；发布稿应替换为 image 或真实组件。")
            ratio = number(n.get("ratio", 1.5), "placeholder.ratio", 0.2, 5)
            return tag("section", tag("span", esc(n.get("label", "素材槽位")), f"color:{self.theme['muted']};font-size:12px"), f"display:flex;align-items:center;justify-content:center;aspect-ratio:{ratio};background:{self.theme['surface']};" + sty)
        if kind == "image":
            a = self.asset(n["asset"])
            imgstyle = "display:block;width:100%;max-width:100%;height:auto"
            if n.get("ratio"):
                ratio = number(n["ratio"], "image.ratio", 0.2, 5)
                fit = n.get("fit", "cover")
                if fit not in {"cover", "contain"}:
                    raise SpecError("image.fit must be cover or contain")
                imgstyle += f";aspect-ratio:{ratio};object-fit:{fit}"
                self.warn("IMAGE_CROP", "固定比例裁切使用 aspect-ratio/object-fit，需在微信预览确认。")
            return tag("section", tag("img", style=imgstyle, attrs={"src": a["url"], "alt": a.get("alt", "")}), "overflow:hidden;line-height:0;" + sty)
        if kind == "scroll":
            direction = n.get("direction", "x")
            if direction not in {"x", "y"}:
                raise SpecError("scroll.direction must be x or y")
            self.warn("SCROLL", "滚动容器需要手机手势验证；必须保留方向提示。")
            if direction == "y":
                height = number(n.get("height", 240), "scroll.height", 60, 800)
                return tag("section", "".join(child_html()), f"height:{unit(height)};overflow-y:auto;" + sty)
            width = number(n.get("itemWidth", 84), "scroll.itemWidth", 30, 100)
            gap = number(n.get("gap", 12), "scroll.gap", 0, 80)
            cells = "".join(tag("section", s, f"display:inline-block;vertical-align:top;white-space:normal;width:{width}%;margin-right:{unit(gap)};box-sizing:border-box") for s in child_html())
            return tag("section", cells, "overflow-x:auto;white-space:nowrap;" + sty)
        if kind == "table":
            rows = n.get("rows", [])
            if not rows or not rows[0] or any(len(r) != len(rows[0]) for r in rows):
                raise SpecError("table requires a rectangular rows array")
            output = []
            for i, row in enumerate(rows):
                cells = []
                for value in row:
                    cellstyle = f"padding:10px;border:1px solid {self.theme['line']};vertical-align:top;overflow-wrap:break-word"
                    if i == 0 and n.get("header", True):
                        cellstyle += f";background:{self.theme['surface']};font-weight:600"
                    cells.append(tag("td", esc(value), cellstyle))
                output.append(tag("tr", "".join(cells)))
            return tag("table", "".join(output), "border-collapse:collapse;table-layout:fixed;width:100%;" + sty)
        if kind == "overlap":
            children = child_html()
            offset = number(n.get("offset", 16), "overlap.offset", 0, 64)
            if len(children) != 2:
                raise SpecError("overlap requires exactly two layers")
            self.warn("OVERLAP", "负边距叠放会改变占位；长文本及底部裁切需要复查。")
            return tag("section", children[0] + tag("section", children[1], f"position:relative;margin:-{unit(offset)} {unit(offset)} 0"), sty)
        if kind == "canvas":
            ratio = number(n.get("ratio", 1), "canvas.ratio", 0.2, 5)
            layers = n.get("layers", [])
            output = []
            self.warn("CANVAS", "自由画布依赖绝对定位/固定比例，仅适合短标签与受控素材；必须真机验证。")
            for layer in layers:
                vals = {k: number(layer[k], f"canvas.{k}", 0, 100) for k in ("x", "y", "width", "height")}
                if vals["x"] + vals["width"] > 100 or vals["y"] + vals["height"] > 100:
                    raise SpecError("Canvas layer exceeds viewport")
                layerstyle = ";".join(f"{csskey}:{vals[k]}%" for k, csskey in [("x","left"),("y","top"),("width","width"),("height","height")])
                output.append(tag("section", self.render_node(layer["node"], ancestors + (kind,)), "position:absolute;" + layerstyle))
            return tag("section", "".join(output), f"position:relative;aspect-ratio:{ratio};overflow:hidden;" + sty)
        if kind == "svg_scene":
            return self.render_svg(n, sty)
        if kind == "native":
            raise SpecError("Native platform components require a provider adapter; copying a visual mockup does not create a functioning component")
        raise SpecError(f"Unknown node type: {kind}")

    def render_svg(self, n, sty):
        self.warn("SVG_TARGET", "SVG/SMIL 已生成，微信侧尚未验证；按模板要求使用同步或插件，保留静态替代方案。")
        width = number(n.get("width", 360), "svg.width", 1, 4096)
        height = number(n.get("height", 200), "svg.height", 1, 4096)
        prefix = f"{self.namespace}-s{self.sequence}-"
        items = n.get("items", [])
        names = [i.get("id") for i in items]
        if any(not isinstance(x, str) or not re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]*", x) for x in names) or len(names) != len(set(names)):
            raise SpecError("SVG items need unique local IDs")
        output = []
        allowed = {"rect": {"x","y","width","height","rx","fill","stroke","stroke-width","opacity"}, "circle": {"cx","cy","r","fill","stroke","opacity"}, "text": {"x","y","fill","font-size","font-weight","text-anchor","opacity"}, "image": {"x","y","width","height","preserveAspectRatio","opacity"}, "path": {"d","fill","stroke","stroke-width","opacity"}}
        for item in items:
            kind = item["kind"]
            if kind not in allowed:
                raise SpecError(f"Unsupported SVG shape: {kind}")
            attrs = item.get("attrs", {})
            if set(attrs) - allowed[kind]:
                raise SpecError(f"Unsupported SVG attributes for {kind}")
            attrs = {**attrs, "id": prefix + item["id"]}
            if kind == "text":
                attrs["pointer-events"] = "none"
            if kind == "image":
                attrs["href"] = self.asset(item["asset"])["url"]
            content = esc(item.get("text", ""))
            for ai, anim in enumerate(item.get("animations", [])):
                trigger = anim.get("trigger", {"kind": "auto", "delay": 0})
                delay = number(trigger.get("delay", 0), "svg.delay", 0, 600)
                if trigger["kind"] == "auto":
                    begin = f"{delay}s"
                elif trigger["kind"] == "click":
                    target = trigger.get("target", item["id"])
                    if target not in names:
                        raise SpecError(f"Unknown SVG trigger target {target}")
                    # A small explicit offset avoids losing a zero-delay SMIL
                    # event start in the tested embedded browser.
                    begin = prefix + target + f".click+{delay if delay else 0.001}s"
                else:
                    raise SpecError("SVG trigger supports auto and click; other gestures need a provider adapter")
                common = {"id": prefix + item["id"] + f"-a{ai}", "begin": begin, "dur": f"{number(anim.get('duration',.3),'svg.duration',.001,600)}s", "fill": anim.get("fill", "freeze"), "restart": anim.get("restart", "always")}
                if common["fill"] not in {"freeze","remove"} or common["restart"] not in {"always","never","whenNotActive"}:
                    raise SpecError("Invalid SVG fill or restart policy")
                repeat = anim.get("repeat", 1)
                common["repeatCount"] = repeat if repeat == "indefinite" else number(repeat, "svg.repeat", 1, 100)
                mode = anim.get("kind", "attribute")
                if mode == "motion":
                    path = anim.get("path", "")
                    if not re.fullmatch(r"[MmLlHhVvCcSsQqTtAaZz0-9., +eE-]+", path):
                        raise SpecError("Invalid SVG motion path")
                    content += tag("animateMotion", attrs={**common,"path":path})
                else:
                    attribute = anim.get("attribute", "opacity")
                    if attribute not in {"opacity","x","y","width","height","fill","transform"}:
                        raise SpecError("Unsupported animation attribute")
                    common["attributeName"] = attribute
                    if "values" in anim:
                        common["values"] = anim["values"]
                    else:
                        common.update({"from": anim.get("from",0), "to": anim.get("to",1)})
                    if anim.get("calcMode"):
                        if anim["calcMode"] not in {"linear","discrete","paced"}:
                            raise SpecError("Unsupported calcMode")
                        common["calcMode"] = anim["calcMode"]
                    if attribute == "transform":
                        transform = anim.get("transform", "translate")
                        if transform not in {"translate","scale","rotate"}:
                            raise SpecError("Unsupported transform")
                        common["type"] = transform
                    content += tag("animateTransform" if attribute == "transform" else "animate", attrs=common)
            output.append(tag(kind, content, attrs=attrs))
        return tag("svg", "".join(output), "display:block;width:100%;height:auto;" + sty, {"xmlns":"http://www.w3.org/2000/svg","viewBox":f"0 0 {width:g} {height:g}","role":"img","aria-label":n.get("label","交互图形")})

    def render(self):
        if self.spec.get("version") != "1.0":
            raise SpecError("version must be 1.0")
        self.namespace = self.spec.get("namespace", "article")
        if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]*", self.namespace):
            raise SpecError("namespace must start with a letter and contain letters, digits, _ or -")
        body = self.spec.get("body")
        if not isinstance(body, list) or not body:
            raise SpecError("body must be a nonempty array")
        self.expanded = [self.expand(node) for node in body]
        gap = number(self.spec.get("blockGap", 24), "blockGap", 0, 100)
        padding = number(self.spec.get("pagePadding", 16), "pagePadding", 0, 60)
        root = {"type":"stack","gap":gap,"children":self.expanded,"style":{"color":self.theme["text"],"background":self.theme["page"],"fontSize":self.theme["bodySize"],"lineHeight":self.theme["bodyLineHeight"],"padding":padding}}
        result = self.render_node(root)
        self.warn("WECHAT_UNVERIFIED", "本地 HTML 校验不等于微信发布验证；发布前检查后台转存结果和手机预览。")
        return result, {"schema_version":"1.0","generated_nodes":self.sequence,"warnings":self.warnings,"wechat_verified":False,"expanded_tree":self.expanded}


def render(spec):
    return Renderer(spec).render()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("spec", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--report", type=Path)
    parser.add_argument("--strict", action="store_true", help="Reject unresolved placeholder nodes")
    args = parser.parse_args()
    try:
        output, report = render(read_json(args.spec))
        if args.strict and any(w["code"] == "PLACEHOLDER" for w in report["warnings"]):
            raise SpecError("Strict rendering rejects placeholder nodes")
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(output, encoding="utf-8")
        report_path = args.report or args.out.with_suffix(".report.json")
        report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
        print(json.dumps({"html":str(args.out),"report":str(report_path),"warnings":len(report['warnings'])},ensure_ascii=False))
    except (SpecError, KeyError, TypeError) as error:
        parser.exit(2, f"Layout specification error: {error}\n")


if __name__ == "__main__":
    main()
