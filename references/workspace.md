# 本地工作区

Skill 保存通用工具、方法和案例；`workspace/` 保存实际创作。也可在仓库之外使用相同结构。目录按需建立。

```text
workspace/
  articles/YYYY-MM-DD-topic/
    input/          原始资料、事实依据和确认稿
    assets/         原图与制作素材
    source/         可编辑正文、布局和构建脚本
    output/         当前渲染、手机预览与审核记录
    delivery/v1/    已确认的交付版本
    archive/        历次修订
    decisions.md    方向、反馈与认可范围
  brands/account-id/  账号、系列规则与品牌资产
  rules.json          自定义排版与审核规则
  config/image-host.json  图床设置，只记录凭据环境变量名
  cache/image-host.json   图片哈希、直链与上传状态
  library/<id>/       个人已审核方案
  research/<id>/      参考 HTML、分析、截图和候选方案
  archive/            历史工作与本地备份
```

在 Skill 根目录执行命令，输入输出使用工作区相对路径：

```sh
python3 scripts/wechat.py render workspace/articles/example/source/article.html --engine html --out workspace/articles/example/output/article.html
python3 scripts/wechat.py preview workspace/articles/example/output/article.preview.html --out workspace/articles/example/output/preview --widths 320,390,430 --strict
```

跨目录调用时在进程内解析路径；保存的配置、报告和资源清单使用相对路径。系统凭据或环境变量提供密钥。工作区整体被 Git 忽略，发布包从 Git 跟踪文件生成。

迁移已有文章时保留其交付文件和内部相对资源关系。先移动完整文章目录，再为旧入口建立相对符号链接；需要整理内部文件时先核对源稿、构建脚本及 HTML 引用。已经交付的版本保持独立，用新版本承接后续修改。

将经验纳入公共库时按[方案沉淀流程](extending.md)提取通用关系、替换内容并审核。原始手册、研究备份和真实账号素材继续留在工作区。
