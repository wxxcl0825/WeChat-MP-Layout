# 维护与发布

## 发布检查

1. 按[扩展流程](extending.md)核对新增案例的来源、可编辑性和手机表现。
2. 运行 README 的四项检查；结构检查、图片哈希与实际源码对应。
3. 使用 `python3 scripts/release_audit.py --history` 检查 Git 中全部对象，包括不可达对象。使用 Gitleaks 补充扫描：`gitleaks git --redact --no-banner .`。
4. 核对 `LICENSE`、`THIRD_PARTY_NOTICES.md` 与 `vendor/` 原始许可证和哈希；npm 版本保持锁定。新增依赖逐项检查许可。
5. 提交已审核文件后，用 Git 的跟踪文件和固定版本子模块生成发布包：

```sh
python3 scripts/package_release.py --out output/wechat-mp-layout.zip
```

发布包包含可重建源码和对应案例。工作区、缓存、凭据和开发输出由 Git 忽略并排除；打包脚本从 Git 导出并递归加入子模块源码，可保持文件边界一致。

## 许可证

项目采用 AGPL-3.0-or-later，与保留的组件参考和可选校验器一致。发布或提供修改版网络服务时，按许可证提供对应源码与许可说明。Wenyan 等依赖保留各自的 Apache-2.0 / MIT 许可与 NOTICE；完整映射见第三方说明。

使用工具并不自动改变用户原创文章与照片的许可；复制许可覆盖的模板代码或第三方素材时，按对应许可处理。依据见 [AGPL 第 2、5、13 节](https://www.gnu.org/licenses/agpl-3.0.html)与 [GNU 输出说明](https://www.gnu.org/licenses/gpl-faq.html#GPLOutput)。

## 历史整理

更改 Git 历史前保存仓库外私有备份，核对远端最新提交。完成工作树和发布包检查后建立干净基线，清理旧引用、reflog 和不可达对象，再扫描全部对象。同步远端采用指定旧提交的 `--force-with-lease`；远端发生新提交时先重新审阅。

远端托管服务可能保留缓存或备份。若曾提交有效密钥，清理历史后仍应撤销或轮换，并按托管平台流程处理残留引用。

## 项目主页

在线站点：[WeChat MP Layout](https://wechat-mp-layout.vercel.app/)。

`site/` 保存页面、样式与浏览交互，`scripts/build_site.py` 从三个公开案例目录和目录元数据生成 `dist/`。构建沿用案例源码与截图，网页中的源码链接指向 GitHub。

```sh
npm run build:site
python3 -m http.server 4173 --bind 127.0.0.1 --directory dist
```

打开终端地址后，检查三个类别、关键词与色系筛选、预览宽度和源码链接。`npm test` 同时验证站点链接、浏览流程和 28 种装饰的手机宽度。新增案例时先更新对应目录和审核记录，再重建网站。

主页采用 Vercel 本地预构建发布，Node.js 固定为 24.x；Git push 不会自动更新网站。首次发布用 `vercel link` 选择自己的工作区与项目，之后执行：

```sh
vercel pull --yes --environment=production
vercel build --prod
# 检查 .vercel/output/static 的文件、链接和内容后发布。
vercel deploy --prebuilt --prod
```

`.vercel/`、`dist/` 和环境文件属于本地构建输出。发布完成后，以未登录浏览器检查实际生产域名的首页、筛选、完整预览及源码链接。

## 文档与贡献结构

仓库只提供一个可安装 Skill。根 `SKILL.md` 路由创作交付和学习贡献，`scripts/wechat.py` 提供统一命令，`references/` 按任务加载细节。新贡献包遵守 `references/contributing.md` 的字段与审核约定；修改底层构造时沿用已有案例回归检查。

| 文档 | 读者与职责 |
| --- | --- |
| `README.md` | 作者/编辑：价值、一次复制安装、创作闭环、常用请求 |
| `CONTRIBUTING.md`、PR 模板 | 贡献者/维护者：输入、交付包、检查和评审 |
| `SKILL.md`、`AGENTS.md` | Agent：模式选择、核心约束、任务入口 |
| `references/index.md` | Agent/进阶用户：按任务查找资料 |
| 工作流、图床、审核、工作区、规则、品牌、工具参考 | Agent：输入、操作、产物、失败回退和完成条件 |
| aesthetics/layout 指南与生成的目录 | Agent：设计关系、参数、适配、源码与证据入口 |
| `THIRD_PARTY_NOTICES.md`、上游选择、维护说明 | 贡献者/维护者：来源、许可、发布与可重建性 |
| `assets/examples/article.md` | 演示内容，非执行指令 |
| `vendor/` 中的 Markdown | 上游原文，保留其版本、许可与归属 |

修改文档时检查相对链接、实际 CLI 参数、输入输出顺序与审核状态；删去失效字段、空标题和依赖私有对话的表述。示例路径使用相对路径，真实品牌、原稿和账户配置留在工作区。
