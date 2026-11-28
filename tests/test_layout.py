import hashlib
import json
import re
import subprocess
import sys
import tempfile
import unittest
from html.parser import HTMLParser
from pathlib import Path

PROJECT=Path(__file__).resolve().parents[1]
ROOT=PROJECT/'references/layout'
sys.path.insert(0,str(PROJECT/'scripts'))
from layout_render import render, SpecError
from ornaments import svg_ornament, MOTIFS
from style_studies import render_style

class Tags(HTMLParser):
    def __init__(self):super().__init__();self.tags=[];self.ids=[];self.begins=[];self.events=[]
    def handle_starttag(self,tag,attrs):
        self.tags.append(tag)
        for k,v in attrs:
            if k=='id':self.ids.append(v)
            if k=='begin':self.begins.append(v)
            if k.startswith('on'):self.events.append(k)

class LayoutTests(unittest.TestCase):
    def spec(self,body,**kw):return {'version':'1.0','namespace':'test','body':body,**kw}
    def test_all_recipes_generate_scriptless_html(self):
        recipes=json.loads((ROOT/'data/recipes.json').read_text())['recipes']
        for r in recipes:
            with self.subTest(recipe=r['id']):
                out,report=render(self.spec([{'use':r['id']}]))
                p=Tags();p.feed(out)
                self.assertTrue(out.startswith('<section'))
                self.assertNotIn('script',p.tags);self.assertFalse(p.events)
                self.assertNotIn('class=',out);self.assertFalse(report['wechat_verified'])
                self.assertNotIn('"$"',out)
    def test_text_is_content_not_markup(self):
        out,_=render(self.spec([{'type':'text','text':'<script>alert(1)</script><img onerror="x">'}]))
        p=Tags();p.feed(out)
        self.assertNotIn('script',p.tags);self.assertNotIn('img',p.tags)
        self.assertIn('&lt;script&gt;',out)
    def test_slot_replaces_default_content(self):
        out,_=render(self.spec([{'use':'card.outline','slots':{'body':[{'type':'text','text':'ONLY REPLACEMENT'}]}}]))
        self.assertIn('ONLY REPLACEMENT',out);self.assertNotIn('正文槽位',out)
    def test_table_preserves_row_and_cell_boundaries(self):
        out,report=render(self.spec([{'use':'layout.table'}]))
        p=Tags();p.feed(out)
        self.assertEqual(p.tags.count('tr'),3)
        self.assertEqual(p.tags.count('td'),6)
        self.assertIn('字段 A</td>',out)
        self.assertEqual(report['expanded_tree'][0]['rows'][0],['字段 A','字段 B'])
    def test_unknown_parameter_is_rejected(self):
        with self.assertRaises(SpecError):render(self.spec([{'use':'card.outline','params':{'typoPadding':9}}]))
    def test_unsafe_style_is_rejected(self):
        with self.assertRaises(SpecError):render(self.spec([{'type':'text','text':'a','style':{'color':'red;position:fixed'}}]))
    def test_missing_asset_is_rejected(self):
        with self.assertRaises(SpecError):render(self.spec([{'type':'image','asset':'missing'}]))
    def test_image_url_and_alt_are_bound(self):
        out,_=render(self.spec([{'type':'image','asset':'photo'}],assets={'photo':{'url':'https://example.org/photo.jpg','alt':'a & b'}}))
        self.assertIn('a &amp; b',out);self.assertIn('https://example.org/photo.jpg',out)
    def test_local_image_is_allowed_but_active_scheme_is_rejected(self):
        out,report=render(self.spec([{'type':'image','asset':'photo'}],assets={'photo':{'url':'assets/photo.png','alt':'本地图片'}}))
        self.assertIn('assets/photo.png',out)
        self.assertTrue(any(w['code']=='ASSET_LOCAL' for w in report['warnings']))
        with self.assertRaises(SpecError):
            render(self.spec([{'type':'image','asset':'photo'}],assets={'photo':{'url':'javascript:alert(1)'}}))
    def test_weight_mismatch_is_rejected(self):
        with self.assertRaises(SpecError):render(self.spec([{'type':'row','weights':[1,2],'children':[{'type':'text','text':'a'}]}]))
    def test_canvas_boundary_is_rejected(self):
        with self.assertRaises(SpecError):render(self.spec([{'type':'canvas','layers':[{'x':90,'y':0,'width':20,'height':20,'node':{'type':'text','text':'x'}}]}]))
    def test_repeated_svg_instances_have_unique_targets(self):
        out,_=render(self.spec([{'use':'motion.reveal'},{'use':'motion.reveal'},{'use':'motion.stagger'}]))
        p=Tags();p.feed(out);self.assertEqual(len(p.ids),len(set(p.ids)))
        for begin in p.begins:
            if '.click' in begin:self.assertIn(begin.split('.click')[0],p.ids)
    def test_unknown_svg_target_is_rejected(self):
        n={'type':'svg_scene','items':[{'id':'a','kind':'circle','attrs':{'r':20},'animations':[{'trigger':{'kind':'click','target':'missing'}}]}]}
        with self.assertRaises(SpecError):render(self.spec([n]))
    def test_native_capability_is_not_faked(self):
        with self.assertRaises(SpecError):render(self.spec([{'type':'native','provider':'wechat.video'}]))
    def test_strict_cli_does_not_write_placeholder_output(self):
        with tempfile.TemporaryDirectory() as temp:
            spec=Path(temp)/'input.json';out=Path(temp)/'out.html'
            spec.write_text(json.dumps(self.spec([{'use':'figure.pair'}])))
            result=subprocess.run([sys.executable,str(PROJECT/'scripts/layout_render.py'),str(spec),'--out',str(out),'--strict'],capture_output=True)
            self.assertEqual(result.returncode,2);self.assertFalse(out.exists())
    def test_ornaments_are_decorative_and_variation_is_reproducible(self):
        for motif in MOTIFS:
            out=svg_ornament(motif,seed=19)
            self.assertEqual(out,svg_ornament(motif,seed=19))
            p=Tags();p.feed(out)
            self.assertNotIn('text',p.tags);self.assertNotIn('image',p.tags)
            self.assertNotIn('script',p.tags);self.assertFalse(p.events)
            self.assertIn('aria-hidden="true"',out)
        self.assertNotEqual(svg_ornament('botanical',seed=1),svg_ornament('botanical',seed=2))
        self.assertNotEqual(svg_ornament('torn-edge',seed=1),svg_ornament('torn-edge',seed=2))

    def test_ornament_invalid_geometry_and_colors_are_rejected(self):
        for params in [{'density':float('nan')},{'density':3},{'stroke':float('inf')},{'seed':True},{'ink':'red;display:none'},{'namespace':'bad\"id'}]:
            with self.subTest(params=params),self.assertRaises(ValueError):svg_ornament('botanical',**params)
        with self.assertRaises(SpecError):render(self.spec([{'type':'ornament'}]))

    def test_composed_ornament_ids_and_references_remain_unique(self):
        out,_=render(self.spec([{'type':'ornament','motif':'orbit'}]*3))
        p=Tags();p.feed(out)
        self.assertEqual(len(p.ids),len(set(p.ids)))
        self.assertEqual(len(p.ids),3)
        for target in re.findall(r'url\(#([\w-]+)\)',out):self.assertIn(target,p.ids)

    def test_aesthetic_text_stays_editable_escaped_and_untruncated(self):
        title='长标题 <em> 必须保留并能自然换行 '*8
        body='完整正文 & 不能为了装饰删减。'*80
        out,_=render(self.spec([{'type':'editorial_heading','title':title,'label':'A&B'},
          {'type':'frame','variant':'perforated-paper','children':[{'type':'text','text':body}]}]))
        p=Tags();p.feed(out)
        self.assertNotIn('em',p.tags);self.assertNotIn('img',p.tags)
        self.assertIn('&lt;em&gt;',out);self.assertIn('A&amp;B',out)
        self.assertEqual(out.count('完整正文'),80)
        self.assertNotIn('overflow:hidden',out)

    def test_aesthetic_retrieval_and_evidence_integrity(self):
        result=subprocess.run([sys.executable,str(PROJECT/'scripts/layout_query.py'),'--aesthetic','自然观察'],capture_output=True,text=True,check=True)
        self.assertEqual(json.loads(result.stdout)['results'][0]['id'],'botanical-poetic')

    def test_all_style_studies_preserve_bound_content_without_active_markup(self):
        root=PROJECT/'references/aesthetics'
        styles=json.loads((root/'styles.json').read_text())['styles']
        self.assertEqual(len({s['id'] for s in styles}),len(styles))
        payload={'title':'一个远远超过十二个字的长标题，仍然需要完整保留 <em>','sections':[{'title':'第一节 <b>','body':'保真正文 A & B。'*30},{'title':'第二节','body':'末尾也不能遗失。'}]}
        for style in styles:
            with self.subTest(style=style['id']):
                self.assertEqual(render_style(style['id']), (root/style['source_html']).read_text())
                out=render_style(style['id'],payload);p=Tags();p.feed(out)
                self.assertNotIn('script',p.tags);self.assertFalse(p.events)
                self.assertNotIn('em',p.tags);self.assertNotIn('b',p.tags)
                self.assertIn('一个远远超过十二个字的长标题',out)
                self.assertEqual(out.count('保真正文'),30)
                self.assertIn('末尾也不能遗失。',out)
        with self.assertRaises(ValueError):render_style(styles[0]['id'],palette={'ink':'red;display:none'})

class ThemePlanTests(unittest.TestCase):
    def test_query_reaches_all_themes_and_combines_facets(self):
        from theme_query import search_themes
        from theme_render import themes
        expected=themes()
        all_rows=search_themes(limit=len(expected))['results']
        self.assertEqual({r['id'] for r in all_rows},{r['id'] for r in expected})
        self.assertEqual(len({r['category'] for r in all_rows[:8]}),6)
        blue=search_themes('冬天 温暖',color='蓝色',all_terms=True)['results']
        self.assertTrue(blue);self.assertEqual(blue[0]['id'],'winter-warm')
        self.assertTrue(all('蓝色' in r['colors'] and not r['unmatched'] for r in blue))
        self.assertEqual(search_themes(category='颜色',limit=len(expected))['matches'],sum(r['category']=='颜色' for r in expected))
        self.assertEqual(search_themes('不存在的星际菠萝主题')['matches'],0)
        first=search_themes(limit=7)['results'];second=search_themes(limit=7,offset=7)['results']
        self.assertFalse({r['id'] for r in first}&{r['id'] for r in second})

    def test_real_content_replaces_examples_and_survives_all_compositions(self):
        from theme_render import themes,render_theme
        payload={'title':'很长的同级完整标题，不应拆成虚实两层 <b>','sections':[{'title':'第一节 <script>','body':'原文 A & B 保留。'*25+'\n\n最后一段不能丢。'}]}
        for r in themes():
            out=render_theme(r['id'],payload);tags=Tags();tags.feed(out)
            self.assertNotIn('script',tags.tags);self.assertNotIn('b',tags.tags);self.assertFalse(tags.events)
            self.assertEqual(out.count('原文 A &amp; B 保留。'),25)
            self.assertIn('最后一段不能丢。',out);self.assertNotIn('通用示例文案',out)
            self.assertEqual(tags.tags.count('h1'),1);self.assertEqual(tags.tags.count('h2'),1)
        with self.assertRaises(ValueError):render_theme('xiaoxue',{'title':'缺正文'})
        with self.assertRaises(ValueError):render_theme('xiaoxue',payload,{'ink':'red;position:fixed'})
        with self.assertRaises(ValueError):render_theme('xiaoxue',dict(payload,hero_image={'src':'javascript:alert(1)','alt':'bad'}))

    def test_all_decoration_text_is_editable_and_unclipped_by_fixed_height(self):
        from theme_decor import TREATMENTS,heading
        from theme_render import themes
        palette=themes()[0]['palette']
        for treatment in TREATMENTS:
            out=heading(treatment,'完整同级标题 & 不截断 <img>',palette)
            tags=Tags();tags.feed(out)
            self.assertNotIn('img',tags.tags);self.assertNotIn('text',tags.tags)
            self.assertEqual(tags.tags.count('h1'),1)
            self.assertIn('完整同级标题 &amp; 不截断 &lt;img&gt;',out)
            h=re.search(r'<h1 style="([^"]*)"',out).group(1)
            self.assertNotIn('height:',h.replace('line-height:',''))

if __name__=='__main__':unittest.main()
