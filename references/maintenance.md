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
