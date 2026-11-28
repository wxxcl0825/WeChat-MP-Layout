# 可选品牌档案

Skill 不携带真实账号身份。需要品牌延续时，从当前文章目录或侧载知识库读取账号档案和系列档案。示例在 `assets/examples/profiles/`，其状态是 `example`，不是任何组织的规则。

实际账号档案放在工作区的 `brands/<account-id>/` 或外部知识库；本仓库的 `workspace/` 整目录被 Git 忽略。只在用户选定相应账号时加载，不把其中任何账号设为 Skill 默认。通用头图与尾图可在 `assets.header` / `assets.footer` 中记录，路径相对档案文件；没有对应图片时使用 `null`，并在 `principles` 中写明已确认的使用规则。

## 结构与继承

```json
{
  "id": "example-publisher",
  "kind": "publisher",
  "status": "approved",
  "revision": "1",
  "tokens": { "bodyFontSize": 15, "lineHeight": 1.8, "primaryColor": "#315D55" },
  "lockedTokens": ["bodyFontSize"],
  "principles": ["填写已确认的视觉语言和文案语气"],
  "assets": { "logo": "填写实际素材路径" },
  "approvedExamples": []
}
```

系列档案使用 `kind: "series"`，用 `publisher` 指向账号档案的 `id`。状态为 `draft`、`approved` 或 `example`。工具拒绝系列修改已锁定参数，也拒绝加载不属于当前账号的系列；它不会自行批准草案。

可识别参数：`bodyFontSize`、`headingFontSize`、`lineHeight`、`pagePadding`、`letterSpacing`，以及六位十六进制的 `primaryColor`、`textColor`、`mutedColor`、`surfaceColor`、`pageColor`。字号与边距单位为 CSS px。字段可省略，未指定项采用当前渲染器的设计默认值；默认值不代表账号规范。

```sh
python3 scripts/wechat.py brand --brand path/to/publisher.json --series path/to/series.json
python3 scripts/wechat.py render path/to/article.md --out output/article.html --brand path/to/publisher.json --series path/to/series.json
```

## Agent 要阅读的内容

`principles`、`assets`、`approvedExamples` 可记录 Logo 使用、图片处理、版式节奏、装饰语言、措辞风格、禁止事项及带注释的认可案例。程序只合并数值参数并实施已支持的样式角色，不自动理解这些文字原则，也不会自动把 Logo 插进文章；Agent 负责应用并看图审阅。

账号明确锁定的要求持续生效，系列在其允许范围内变化，单篇可有自己的视觉创作。出现冲突时说明具体冲突，不静默改写规则。已确认选择不必每篇重复询问。

首次系列可用少量代表模块确认方向；之后保存认可稿和原因。单次修改默认留在本篇，用户明确表示后续通用时才更新档案。品牌报告保存配置快照，便于追溯。

## 实现范围

Wenyan 在未明确指定上游主题/CSS时，以可选品牌参数生成简洁的基础样式；`layout` 将参数映射到构造库语义主题。HTML 导入只按已知正文、标题、强调、图注等角色应用参数，不执行全局换色。深度定制的子元素、图中文字和 SVG 仍需设计审阅，不能把参数合并成功当作全篇品牌检查通过。
