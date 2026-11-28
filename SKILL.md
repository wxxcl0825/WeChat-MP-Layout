---
name: wechat-mp-layout
description: 将成稿或活动资料制作成可编辑的微信公众号图文，选择和组合风格、处理图片、生成手机预览、审稿并迭代；也用于提炼可复用版式和扩展案例库。
---

# WeChat MP Layout

交付可编辑正文 HTML、配套图片、重建源稿与清晰手机预览。先理解文章要让读者获得什么，再选择版式。账号、系列与单篇要求从用户的工作区读取。

## 工作流程

1. **理解任务。** 读取正文、原始资料、参考图和已确认选择。确定读者、文章目的、必须保留的事实与本次修改范围。已有定稿直接排版；资料尚未成稿时先组织信息架构和素稿。技术内容先解释概念与作用，再展开方法；事实和成果以材料为依据。
2. **建立工作区。** 使用 `workspace/` 或用户指定目录，按[工作区约定](references/workspace.md)保存源稿、素材与结果。路径写成相对路径；凭据通过环境变量或系统凭据读取。品牌见[档案说明](references/brand-profiles.md)，排版规则见[规则配置](references/rules.md)。既有选择持续生效。
3. **设计阅读体验。** 从内容密度、语气和素材决定重心、节奏与对齐关系。给出一个适合本篇的方向；仅在实质分歧时提供候选。需要定制风格时读[审美构造指南](references/aesthetics/guide.md)，检索后先看对应案例图，再取代码。参考中的比例、明度、附着和留白关系应落实到输出。
4. **制作图文。** 先确定图片的信息作用，再处理比例、裁切与图注。优先复用提供的原图；新增图片应带来新的信息。文字保留可编辑。按下表选引擎，统一用 `scripts/wechat.py` 渲染和预览。图集读[图片指南](references/image-galleries.md)；独立 `img` 便于图片转存，不同比例照片按等高布局。
5. **审核并修订。** 按[审核流程](references/review.md)检查内容、视觉、技术和交付。实际查看全篇与细节截图；检查长标题、对比度、重复装饰、裁切、页面宽度和首尾图片。修复后重建对应预览。局部反馈只修改相关层：装饰被否定时，保留标题、编号与事实结构，除非用户明确要求调整。
6. **交付。** 提供 HTML、图片包、源稿、全篇图和清晰分段图，简述修改与验证状态。需要在线素材时按[图片托管](references/image-hosting.md)处理最终稿引用的全部图片。导入后的图片转存、交互与手机显示单独记录；`wechat_verified` 仅凭实际目标端证据更新。

## 按任务取用

| 当前任务 | 入口 |
| --- | --- |
| Markdown 长文、表格、代码、公式 | `wechat.py render`，默认 Wenyan |
| 标题、图组、卡片、分栏、叠放 | `layout_query.py '分栏'` → [构造语法](references/layout/guide.md) → `--engine layout` |
| 自由定制或已有 HTML | 内联正文 → `--engine html` |
| 题材、色系与气质 | `layout_query.py --themes '冬天 温暖' --color 蓝色` → [主题指南](references/aesthetics/themes-guide.md) |
| 构图风格 | `layout_query.py --styles '书信'` → [24 组案例](references/aesthetics/catalog.md)与[内容绑定](references/aesthetics/practice.md) |
| 标题与装饰 | `layout_query.py --decorations '嵌接'` → [装饰构造](references/aesthetics/decoration-craft.md)与[标题规则](references/aesthetics/headlines.md) |
| 普通活动发布 | [活动案例](references/general-event-announcement.md) |
| 累积排版经验、增加方案 | [方案沉淀与扩展](references/extending.md) |
| 微信导入差异 | [兼容检查](references/wechat-compatibility.md) |

风格、配色、图形和内容槽可以分别组合。引擎表达不足时编写独立内联 HTML，再走统一检查。只读取当前任务需要的配方和参考。

## 命令示例

在 Skill 根目录执行；实际文章将示例输入替换为工作区文件。

```sh
python3 scripts/wechat.py render assets/examples/article.md --out output/demo/article.html
python3 scripts/wechat.py preview output/demo/article.preview.html --out output/demo/preview --widths 320,390,430 --strict
python3 scripts/wechat.py validate output/demo/article.html --profile wechat --out output/demo/structure.json
python3 scripts/wechat.py review output/demo/article.html --out output/demo/review.json
```

完整参数见[工具说明](references/tools.md)。`review` 创建与正文哈希绑定的审核记录；Agent 填写实际观察，用户确认和目标端验收分别记录。

## 文案与迭代

面向读者直接讲事实、方法和参与方式。专业度由内容体现，删除自我辩护、空泛评价、重复交代文章来历及无作用的装饰标签。标题应准确表达文章价值；同级完整句子的换行保持语义连贯。

调整前对照原稿确认对象，调整后比较文字与画面。用户认可记录到实际审阅的范围；单篇意见保存在本篇，明确要求通用时再升级为规则。新增通用方案须经过脱敏、来源许可、内容替换和多宽度审核，过程见扩展指南。
