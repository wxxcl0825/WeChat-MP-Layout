# 100 个主题怎样按需取用

这是题材、色彩和装饰关系的可执行索引，供 Agent 选取和改造。各方案的结构、颜色和装饰可分别取用。24 组旧构图练习继续保留为另一层研究，不与这 100 个重复计数。

## 先检索关系，再看图

```sh
python3 scripts/layout_query.py --themes '冬天 温暖' --color 蓝色 --limit 6
python3 scripts/layout_query.py --themes --category 颜色 --limit 16
python3 scripts/layout_query.py --themes '学术 会议' --mood 理性
python3 scripts/layout_query.py --themes '纸张 复古' --limit 6
python3 scripts/layout_query.py --themes --id winter-warm
python3 scripts/layout_query.py --decorations '嵌接'
python3 scripts/layout_query.py --decorations --id split-rail
```

空查询提供跨类别、跨构图的入口；`--offset` 与 `--limit` 可遍历全部 100 个。查询结果包含命中字段与未命中词，按匹配度和构图差异排序。`--color`、`--category`、`--mood`、`--composition` 是硬过滤；普通查询词按相关度排序，需要全部命中时加 `--all-terms`。未知题材没有结果时，不默认返回最前面的三个。

方案中的命题包含替换真实素材后的改造方向；通用示例只演示标题、两节正文和引语，不伪造照片、流程或数据。先读候选的 `aesthetic_thesis`、`headline`、`decoration`、`adaptation` 和来源支持级别，再打开对应的 `example.screenshots`。最多先看 4–6 个合适方向，保留不同构图的备选。不能从“节气”直接推出必须小清新，也不能从“科技”直接推出必须蓝色。

## 绑定内容和配色

```sh
python3 scripts/theme_render.py --id winter-warm \
  --content workspace/articles/example/source/article.json \
  --out workspace/articles/example/source/article.html
python3 scripts/wechat.py flatten-decorations workspace/articles/example/source/article.html \
  --out workspace/articles/example/source/article-flat.html
python3 scripts/wechat.py render workspace/articles/example/source/article-flat.html --engine html \
  --out workspace/articles/example/output/article.html
python3 scripts/wechat.py preview workspace/articles/example/output/article.preview.html \
  --out workspace/articles/example/output/preview --widths 320,390,430 --strict
python3 scripts/wechat.py validate workspace/articles/example/output/article.html --profile wechat
```

内容 JSON 必须含 `title` 和非空 `sections`，每节包含 `title`、`body` 字符串。可选 `kicker`、`dek`、`quote`、`endnote`；真正内容不会继承示例落款。段落间用两个换行。可选 `hero_image: {"src":"../assets/photo.png","alt":"描述","caption":"图注"}`，本地路径相对内容 JSON，原图按比例显示。没有图片时使用原创静态意象，不生成虚构活动照片。

`--palette FILE.json` 覆盖 `ink`、`accent`、`paper`、`secondary`、`muted` 中需要改变的角色，值为六位十六进制颜色。配色要保留角色关系；见 [color-systems.md](color-systems.md)。先改颜色或先改构造都可以，改后重新检查整篇节奏。

## 把构造拆开用

- `theme_art.motif_svg(motif, palette)`：60 个无文字静态 SVG 意象。
- `theme_decor.heading(treatment, text, palette, level=1, index=1, font_size=29, family='inherit', symbol=None)`：28 种标题附着、叠层、断框及字影关系。`level=2`、`font_size=18` 可作为节题；不要直接等比例放大所有偏移和细线。
- `theme_decor.divider(kind, palette, symbol=None)`：`stitch/wave/petal/stars/film/diamond`。
- `theme_decor.accent_card(content_html, kind, palette)`：`grid-underlay/offset-paper/stitched-note/corner-paper/folded-note/plain`。`content_html` 仅接收已转义的本地构造结果。
- `theme_render.render_theme(id, content, palette)`：组合为 18 种整篇节奏。它是可修改的起点，必要时自行组合上面的部件。

标题构造不是同义词列表。先确定“图案附在哪条边、边线从哪到哪、哪一层压住哪一层、文字需要让出多少空间”，再选择实现。具体拆解见 [decoration-craft.md](decoration-craft.md)。不要把“装饰丰富”理解为把标题、框线、图形、阴影全部叠到一处。

## 维护与验收

`build_theme_cases.py --ids ID ... --jobs 3` 通过统一 CLI 生成源稿、正文、资源包和三个宽度截图；省略 `--ids` 重建全部。`build_gallery.py` 同时维护旧构图画廊和新主题画廊，`--check` 校验文件、哈希、检索路径和源码一致性。

文字长度、实际图片和字体环境都会改变最终美感。先看短题，再看长题和 320px 图；检查标题同级性、遮挡、细线收口、边距与装饰密度。浏览器截图不能代替微信编辑器导入与手机验收。所有主题 `wechat_verified` 保持 false。案例的浏览器检查、用户审阅和目标端验收分别记录，不能相互推定。
