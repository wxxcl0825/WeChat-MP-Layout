# 配置排版规则

默认配置在 [default-rules.json](../assets/default-rules.json)：正文 15px、标题 21px、行高 1.8，配合现有中性颜色和审核项。风格案例保留各自的字级、比例与配色。

把需要改变的字段放进工作区 `rules.json`：

```json
{
  "version": 1,
  "tokens": {"bodyFontSize": 16, "lineHeight": 1.9},
  "review": {"content": ["核对正文与确认稿", "核对报名日期和参与方式"]}
}
```

```sh
python3 scripts/wechat.py render workspace/articles/example/source/article.md --rules workspace/rules.json --out workspace/articles/example/output/article.html
python3 scripts/wechat.py review workspace/articles/example/output/article.html --rules workspace/rules.json --out workspace/articles/example/output/review.json
```

数值规则通过 `--rules` 显式应用，账号与系列参数在其后合并；账号锁定参数继续生效。省略 `--rules` 时沿用当前引擎或风格的外观；基础样式使用同一份默认值。HTML 导入按正文、标题、图注等角色应用配置，特殊构图在预览中检查。

审核项按 `content`、`visual`、`technical`、`delivery` 分组；覆盖一组时提供该组完整清单，其余组沿用默认值。配置项类型与取值由工具校验，拼写错误会报错。

账号的图像、系列原则和认可案例放在[品牌档案](brand-profiles.md)。个人手册等原始资料放在工作区 `input/` 或 `brands/`；Agent 将实际要执行的参数提取到配置文件，并记录适用范围。
