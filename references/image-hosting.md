# 图床配置、上传与最终预览

供 Agent 在初次整理素材及成稿交付时使用。先检查 `workspace/config/image-host.json`；需要跨编辑器交付而尚未配置时，提醒用户选择图床并在本机设置凭据，同时继续初稿和本地预览。成稿进入上传阶段后，使用已选服务和已授权素材。配置缺失时将在线交付标为“待图床配置”，列出最小操作。

## 本地配置与缓存

```sh
python3 scripts/wechat.py images configure
```

默认创建 s.ee 配置：endpoint、multipart 字段 `smfile`、响应直链字段 `data.url`、凭据环境变量名 `WECHAT_IMAGE_API_KEY`。依据 [s.ee 上传文档](https://s.ee/docs/zh-CN/api/UploadFile/)，`smfile` 是 `file` 的兼容别名，Authorization 直接使用 API key。

提醒用户通过终端安全输入或系统凭据管理器设置环境变量，密钥无需发给 Agent。工具从进程环境读取，配置与日志只保存变量名。配置和缓存目录均由 Git 忽略，写入权限为仅本机用户读写。

兼容 multipart 服务可配置 `--endpoint`、`--field`、`--url-field`、`--key-env`、`--auth-prefix`；Bearer 型认证使用 `--auth-prefix 'Bearer '`。首次配置不覆盖已有文件；其他上传协议需要相应适配器。

`workspace/cache/image-host.json` 按服务配置摘要与原图 SHA-256 记录直链及状态；复用前再次匿名读取并比对哈希。缓存不保存完整响应、删除链接或凭据。

## 成稿上传与重建

先将最终正文的图片统一为显式 `img src`；SVG 装饰用 `flatten-decorations` 转成 PNG。CSS 图片、srcset、懒加载图片先规范化，工具会在上传前提示。支持 PNG/JPEG/WebP/GIF，单图上限 25 MiB。

```sh
python3 scripts/wechat.py images upload workspace/articles/example/output/article.html --manifest workspace/articles/example/output/hosted-images.json
python3 scripts/wechat.py images apply workspace/articles/example/output/article.html --manifest workspace/articles/example/output/hosted-images.json --out workspace/articles/example/source/article-hosted.html
python3 scripts/wechat.py render workspace/articles/example/source/article-hosted.html --engine html --out workspace/articles/example/output/final/article.html
python3 scripts/wechat.py preview workspace/articles/example/output/final/article.preview.html --out workspace/articles/example/output/final/preview --widths 320,390,430 --strict
python3 scripts/wechat.py validate workspace/articles/example/output/final/article.html --profile wechat --out workspace/articles/example/output/final/structure.json
python3 scripts/wechat.py review workspace/articles/example/output/final/article.html --out workspace/articles/example/output/final/review.json
```

上传只处理本篇实际引用的图片，包括头尾图。下载字节应与本地一致；服务压缩图片时先选择保留原图的方式。`apply` 校验正文版本和图片哈希，生成可重建的在线 HTML 源稿；原始 Markdown/JSON 保留，后续修改重新渲染并通过缓存上传，避免维护两套冲突正文。

每张图成功后立即缓存。超时或响应不确定时记录 `uncertain` 并停止，先在图床上传历史核对：找到直链后补入对应缓存项并改为 `uploaded`，再次运行会验证；确认没有上传后才删除该项重试。已上传但验证失败的项不会自动重传。任何失败都保持交付未完成。

最后查看**实际远程图片版本**的全图与分段图，再按[审核流程](review.md)填记录。实际导入后的图片转存、手机显示与交互另行验收。图床上传不授权建立公众号草稿或群发。
