# 24 种风格练习的调用与变形

入口是 `styles.json`。每个记录包含 `id/name/fit/signature/palette/source_cases/headline_design/source_html/invariants/adaptation/avoid/demo`。先检索，按需读取命中项；不需要将 24 种样稿全部装入上下文。

每项 `example` 还链接到仓库内的可编辑正文、预览 HTML 和三种宽度截图。直接浏览[案例画廊](../../assets/style-studies/index.html)或[案例索引](catalog.md)，无需依赖原研究任务的输出目录。图片是检查过的设计快照，重新生成时以代码和当前内容为准。

```sh
python3 scripts/layout_query.py --styles '书信'
python3 scripts/layout_query.py --styles --id correspondence
python3 scripts/style_studies.py --id correspondence --content assets/style-studies/content.example.json --out output/letter/source.html
python3 scripts/wechat.py render output/letter/source.html --engine html --out output/letter/svg/article.html
python3 scripts/wechat.py flatten-decorations output/letter/svg/article.html --out output/letter/png-source.html
python3 scripts/wechat.py render output/letter/png-source.html --engine html --out output/letter/article.html
python3 scripts/wechat.py preview output/letter/article.preview.html --out output/letter/preview --widths 320,390,430 --strict
```

内容 JSON 的字段为 `kicker/title/dek/sections/quote/endnote`；`sections` 为 `[{"title":"节标题","body":"正文"}]`。所有文字都会转义。省略字段时保留示例值，所以真实文章应完整填写这些字段，并检查没有遗留示例元信息。不要把 HTML 塞进文字槽。要保留复杂内联强调，可直接编辑输出内联 HTML，然后用统一入口继续生成。

`scripts/style_studies.py` 的 `render_style(id, content, palette)` 可由 Python 直接调用。`palette` 是 `ink/accent/paper/muted` 四个六位十六进制色值。不同方向的颜色角色不同；例如深色底邀请函的 `ink` 是浅色正文。不能只替换 accent 后假定可读性不变。

`assets/style-studies/*.html` 是每种风格真实可编辑的源码；`style_studies.py --all --out DIR` 可重新生成整组。`assets/aesthetic-examples/*.json` 另保留三个使用构造原语的组合例子。SVG 几何只承担装饰，主标题和正文仍然是文字。原始代码、透明 PNG 和正文导入版本分别保留。

主标题与节标题的细化代码在 `scripts/heading_designs.py`；`headline_design` 提供来源样本、迁移关系和长度适配。先读[标题细化规则](headlines.md)。长标题保留该风格并自然增高，无显式换行时使用主句造型；不要自动拆句或截字。

## 选择与改造

- 首先写出文章需要的语气和阅读方式，再对照 `fit`；题材只是一项线索。正式文字也可用暖色，轻松文字也可用严谨的网格。
- `signature` 用来识别构图差异；`invariants` 说明哪些关系共同形成当前方向。这些不是用户不可修改的品牌锁。
- 改造时选择一两项有理由的变化。例如保留书信的行文与落款，替换航空边；保留展签的图文比例，换成真实作品图；保留蓝图的尺度关系，换成有依据的实际示意。
- 混合方向时找共同的关系：档案与书信可共享纸面和小字；几何邀请与建筑线序可共享轴线。不要机械拼接两种全篇背景、两套字重和所有装饰。
- 文本变长时先扩展自然流、降低装饰频率。竖排主标题超过 12 字的代码起点会改为竖向标记加横排标题；仍需 Agent 判断实际断句。避免强行缩成极小字。
- 依赖图像的方向目前使用明确标注的原创抽象画面练习。实际影像报道、人物专访和作品展示必须绑定相应真实素材；这组几何不能代替摄影与精细插画能力。

## 这一组如何形成

24 种构图包含：植物观察、手绘共创、精密编排、瑞士式信号、竖排书页、水墨远山、几何金线、粗线行动、双色套印、档案索引、来信纸页、胶片叙事、展签留白、蓝图手册、色带光谱、棋盘波普、海岸图谱、大地剪纸、等宽日志、对话手记、折页纸面、夜间观测、建筑线序、悬挂几何。

这些练习支持内容绑定、配色调整和局部构图组合。新增 12 种局部 SVG 构图与既有 10 种小装饰相互独立；纸面、边线、字级和布局由 HTML/CSS 承载。

浏览器检查关注缺图、溢出、文字保留及窄屏表现；视觉审阅关注结构差异、可读性、比例、附着和装饰剂量。完成记录在 `validation.json`。这些检查不等于用户已认可风格，也不等于微信端已验收。
