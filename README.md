# WeChat MP Layout

把正文和图片交给 Agent，得到一篇可编辑、可预览、可继续修改的微信公众号图文。

适合从图片与文字开始创作的作者，也适合需要延续账号风格的编辑。你可以从现有构图开始，组合标题、图集和卡片，再用手机预览逐步调整。

![版式概览](assets/style-studies/previews/overview.png)

## 先看看效果

打开[项目主页](https://wechat-mp-layout.vercel.app/)，浏览方案、切换手机宽度，并复制排版提示交给 Agent。

- [100 个主题方向](https://wechat-mp-layout.vercel.app/#themes)：按题材、色系与气质筛选。
- [24 组构图风格](https://wechat-mp-layout.vercel.app/#styles)：查看完整正文、源码与三种手机宽度。
- [28 种标题装饰](https://wechat-mp-layout.vercel.app/#decorations)：比较长短标题和章节标题。

克隆仓库后可直接打开画廊，也可运行 `python3 scripts/serve_gallery.py`，访问终端给出的地址。

## 开始使用

把下面这句话复制给你的 Agent，即可让它安装并验证：

> 请从 https://github.com/wxxcl0825/WeChat-MP-Layout 安装 wechat-mp-layout：先读 README 和 SKILL.md，按当前工具的技能目录约定递归克隆仓库，初始化子模块，准备 Python 3.10+、Node.js 24.x 和 Chromium，安装锁定依赖，运行示例渲染与严格手机预览，告诉我安装结果和怎样开始；已有安装时保留本地稿件与配置，检查改动后再更新。

只需安装这一个 Skill，就能使用创作交付与学习贡献两种模式。手动安装需要 Python 3.10+、Node.js 24.x，以及支持 Agent Skills 的工具。

```sh
git clone --recurse-submodules https://github.com/wxxcl0825/WeChat-MP-Layout.git wechat-mp-layout
cd wechat-mp-layout
npm ci --ignore-scripts
npx playwright install chromium
```

已有检出可运行 `git submodule update --init --recursive` 初始化第三方源码。

让 Agent 读取根目录的 [SKILL.md](SKILL.md)，然后把文章与图片放进 `workspace/articles/`。也可以将仓库安装到所用工具的技能目录，以 `wechat-mp-layout` 命名。

你可以这样提出任务：

> 使用 wechat-mp-layout，把这篇正文和图片排成公众号图文。保留确认过的文字，选择适合内容的风格，给我完整手机预览和清晰分段图。

> 延续这个系列的色彩与标题风格。调整第二节的图片排列，保持其余内容不变。

想先试一次渲染：

```sh
python3 scripts/wechat.py render assets/examples/article.md --out output/demo/article.html
python3 scripts/wechat.py preview output/demo/article.preview.html --out output/demo/preview --widths 320,390,430 --strict
```

输出包括正文 HTML、预览页面、图片包和检查报告。HTML 中的文字可以继续编辑，源稿可用于重新生成。

## 从图片和文字到最终交付

**图片＋文字 → 初稿 → 反馈迭代 → 成稿 → 图片上传图床 → 最终预览 → 审核 → 交付**

| 阶段 | 你提供或确认 | Agent 完成什么 |
| --- | --- | --- |
| 整理素材 | 正文、图片、面向谁、想表达什么 | 核对事实，组织信息与图片，给出初稿 |
| 预览与迭代 | 喜欢的方向、需要修改的段落或细节 | 展示全篇与清晰分段图，按反馈逐轮修改 |
| 成稿与图床 | 确认内容；首次选择图床并在本机配置凭据 | 提前提醒配置，设置与缓存留在本地；上传最终图片，相同图片复用直链 |
| 最终预览 | 查看实际在线图片版本 | 从可重建源稿生成 320/390/430px 预览，检查图片、长标题和窄屏 |
| 审核与交付 | 审阅这一次的最终版本 | 核对内容、视觉、技术与文件完整性；有问题则修订复查，交付 HTML、源稿、素材和预览 |

已有定稿可以直接排版。图床尚未配置时可以继续写作和本地预览，在线交付会明确列为待完成。密钥通过你自己的终端或系统凭据管理器设置，无需发在对话里；配置和上传缓存放在 Git 忽略的 `workspace/`。

导入公众号后再检查图片转存、交互与手机显示。详细步骤见[创作流程](references/workflow.md)、[图片托管](references/image-hosting.md)与[审核交付](references/review.md)。

## 从喜欢的文章中积累风格

提供公众号链接、保存的 HTML，或在浏览器中复制正文，再告诉 Agent：

> 使用 wechat-mp-layout 的学习贡献模式，分析这篇文章的标题、构图、色彩、留白和图文关系，重建通用示例，展示长短内容的手机预览，审核后存入我的本地风格库，方便下一篇继续使用。

工具支持读取剪贴板 HTML、自动分析正文结构，并将经过审核的方案注册到可检索的本地库。原文留在研究工作区；公开贡献使用通用内容和可分发素材。想分享时，按[贡献说明](CONTRIBUTING.md)准备方案包与 PR。

## 按自己的习惯配置

[排版规则](references/rules.md)提供正文、标题、间距和审核项的默认配置。账号与系列的色彩、图像和语气放在[品牌档案](references/brand-profiles.md)中。每篇文章还能按内容调整构图。

想把一次满意的排版变成下次可用的方案，按[方案沉淀与扩展](references/extending.md)保存内容槽、设计关系、源码和预览。新增方案与现有风格使用相同的检索与审核流程。

## 项目导航

| 位置 | 用途 |
| --- | --- |
| [SKILL.md](SKILL.md) | Agent 的工作入口 |
| [references/](references/index.md) | 设计、操作、审核与扩展说明 |
| `scripts/` | 渲染、检索、预览和检查工具 |
| `assets/` | 通用案例、源码与截图 |
| `vendor/` | 选用的上游文件与许可证 |
| `tests/` | 渲染、案例与主页回归检查 |
| `site/` | 项目主页与方案浏览界面 |
| `workspace/` | 本地稿件、品牌、原图与交付；由 Git 忽略 |
| `output/` | 临时开发输出；由 Git 忽略 |

[工作区约定](references/workspace.md)说明如何整理文章、原始资料和交付版本；[工具说明](references/tools.md)列出完整命令。

## 参与完善

从一篇参考文章开始，按 [CONTRIBUTING.md](CONTRIBUTING.md) 完成提炼、重建、审核与提交。

```sh
npm test
npm run test:layout
npm run test:catalog
npm run test:release
```

修改版式时同步源码、渲染结果和截图，并记录实际审核结果。提交前检查新增素材的来源、许可和通用性。发布打包与历史检查见[维护说明](references/maintenance.md)。

本项目原创代码与文档采用 [AGPL-3.0-or-later](LICENSE)。Wenyan、微信文章结构检查器及选用组件的版本、用途与许可证列在 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)；`vendor/gzh-design/` 保留 AGPL-3.0-or-later 许可。
