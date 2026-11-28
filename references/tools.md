# 运行与工具接口

在 Skill 根目录执行。需要 Python 3.10+、Node 24.x 和 Chromium。

```sh
npm ci --ignore-scripts
npx playwright install chromium
```

若环境已有兼容 Chromium，可设置 `WECHAT_BROWSER` 为浏览器可执行文件，或复用已存在的 Playwright 缓存。Python 入口使用 PATH 中的 Node 24.x；在 Codex 环境也会检查已提供的运行时。可用 `WECHAT_NODE` 显式指定，不依赖作者机器路径。

## 渲染

```sh
python3 scripts/wechat.py render assets/examples/article.md --out output/plain/article.html
python3 scripts/wechat.py render assets/examples/article.md --out output/branded/article.html --brand assets/examples/profiles/publisher.json --series assets/examples/profiles/series.json
python3 scripts/wechat.py render assets/examples/layout.json --engine layout --out output/layout/article.html
python3 scripts/wechat.py render assets/examples/gzh-component.html --engine html --out output/custom/article.html
```

- `wenyan`：默认 Markdown 路径；`--theme` 选上游主题，或 `--css` 读取自定义主题 CSS。
- `layout`：构造库 JSON；`--theme` 可覆盖输入中的主题，`--brand/--series` 应用角色参数。
- `html`：内联正文；完整 HTML 页面可用 `--selector` 定位正文。不要依赖页面外部 CSS。

每次生成 `article.html`（正文）、`article.preview.html`（同一正文的预览外壳）、`article.report.json`（输入与输出哈希、品牌快照、素材与警告）。本地 `<img>` / SVG `<image>` 资源按内容哈希打包到 `article.assets/`，路径相对输入文件。CSS 背景图、srcset 和外部字体不在自动打包范围，应提前处理并检查。

单独调用构造库不需要 Node：

```sh
python3 scripts/layout_query.py '分栏'
python3 scripts/layout_query.py --id card.outline
python3 scripts/layout_query.py --feature viewport.scroll --limit 3
python3 scripts/layout_render.py assets/examples/layout.json --out output/layout-fragment.html --strict
```

## 静态装饰的 PNG 版本

题材与颜色入口为 `python3 scripts/layout_query.py --themes`，装饰入口为 `--decorations`，完整用法见 [themes-guide.md](aesthetics/themes-guide.md)。原有构图研究的风格检索入口为 `python3 scripts/layout_query.py --styles '书信'`，结果中的 `example` 链接到正文和三种宽度截图；`--styles --id correspondence` 读取完整记录。`python3 scripts/build_gallery.py` 只更新导航，`npm run test:catalog` 检查导航是否与案例元数据一致。具体生成与内容绑定见 [practice.md](aesthetics/practice.md)。

`ornament` 生成原创 SVG 装饰。当实际导入方式更适合图片时，只转换明确标记为装饰、没有文字/交互/外部依赖的 SVG：

```sh
python3 scripts/wechat.py flatten-decorations output/design/article.html --out output/design/portable-source.html
python3 scripts/wechat.py render output/design/portable-source.html --engine html --out output/design/portable/article.html
```

工具保留 SVG 源文件，产生透明 PNG 和文本保真报告；不会转换正文、公式或互动图。第二步把 PNG 打包到最终稿旁。该路径减少内联 SVG 依赖，仍需实际图片转存和微信端预览。

## 图片预览

```sh
python3 scripts/wechat.py preview output/branded/article.preview.html --out output/branded/preview --widths 320,390,430 --strict
```

输出每个宽度的完整长图、带少量上下文重叠的分段图和 `preview-report.json`。默认主宽度 390 CSS px，像素比例为 2；`--selector` 默认 `#wechat-article`。预览等待字体与图片加载；`--strict` 在缺图、页面溢出、字体未就绪或页面错误时返回非零退出码，同时尽可能保留诊断图片。

预览使用实际输出 HTML。工具不会截图另一套专门美化的版式，也不会将截图当作公众号可编辑稿。

## 检查

```sh
python3 scripts/wechat.py validate output/branded/article.html
python3 scripts/wechat.py validate output/branded/article.html --profile wechat --out output/branded/wechat-validation.json
python3 scripts/wechat.py validate assets/examples/gzh-component.html --profile gzh
python3 scripts/wechat.py inventory
npm test
npm run test:layout
```

默认检查空正文、活动脚本/UI 元素和待处理样式；`gzh` 调用保留原样的上游校验器，只在采用相应组件规范时使用。其打印的“可直接粘贴”是上游提示，不代表本项目已经验证微信。

`wechat` 调用固定版本的微信官方开源结构检查器，复用 Playwright Chromium 做实际布局测量及暗色规则检查。报告记录版本、输入哈希和问题节点；并不模拟粘贴后的编辑器清理，也没有覆盖官方规范的所有条款。排查与覆盖边界见[微信兼容检查](wechat-compatibility.md)。

需要审阅原文保真、二维码目标、图片含义、构图与品牌调性时，Agent 根据原稿和预览判断；当前工具没有把这些包装成一个泛化的自动合格分数。

## 规则与审核

`render --rules FILE.json` 应用外部排版参数；`review INPUT.html --out REVIEW.json [--rules FILE.json]` 创建绑定正文哈希的待审核记录。用法见 [规则配置](rules.md)和[审核流程](review.md)。

## 从参考到方案

- `wechat.py clipboard --out FILE.html`：读取实际 HTML 剪贴板，输出须为新文件。
- `wechat.py study INPUT.html --out FILE.json [--selector CSS]`：不执行输入代码的结构分析。
- `wechat.py contribute init --id ID --out BUNDLE` → `build BUNDLE` → `check BUNDLE --ready` → `register BUNDLE [--library DIR]`：创建、审核和注册方案。
- `layout_query.py --contributions [--library DIR] '关键词'`：检索公共或个人贡献库。

详细字段与失败处理见[贡献流程](contributing.md)。图床命令 `images configure/upload/apply` 见[托管流程](image-hosting.md)。新子命令通过 Python 统一入口分派，直接运行 `wechat.mjs` 时只包含原有渲染命令。
