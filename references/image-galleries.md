# 可复制图片图集与通栏布局

用于照片横滑、不同比例图片等高，以及“本地正常、公众号变窄／留白不对称／无法滑动”的排查。纯矢量艺术与复杂 SVG 交互仍按各自用途选择技术，不因照片图集的失败一律栅格化。

## 先分清失败发生在哪一层

| 表现 | 优先检查 | 对应处理 |
| --- | --- | --- |
| 本地能滑动，编辑器把所有图片缩在一行 | 整条 SVG 或单个轨道是否超过视口宽度 | 改为独立 `img` 项，由同级项合计宽度产生滚动 |
| 本地图片完整，复制后丢图或无法转存 | 图片是 `img src` 还是 SVG `image href`，URL 是否可匿名读取 | 复制型照片图集优先普通 `img`，复用已托管原图 |
| 色块或照片右侧多出空白 | 带内边距的父级与负水平边距子级 | 正常流通栏外层，文字区域单独内缩 |
| 组件能滑动，但整篇也左右晃动 | 滚动容器是否被宽轨道撑开，滚动是否真正限制在组件内 | 约束视口宽度，修复实际溢出后再设置局部豁免 |

已有用户反馈确认一个普通 `img` 参考图集可以复制；之后适配到另一篇的图集仅完成浏览器几何、手势及结构检查。参考的成功不能继承为新稿的 `wechat_verified:true`。下面的通用示例也保持这一边界，不含原稿、真实账号、人物素材或私人路径。

## 普通图片图集

完整内联示例：[image-gallery.html](../assets/examples/image-gallery.html)。它使用三张原创几何演示 PNG，无外部资源或脚本依赖。图片的生成源在同级 `assets/gallery-demo.mjs`，配色与文案只是示例。

```sh
python3 scripts/wechat.py render assets/examples/image-gallery.html --engine html --out output/image-gallery/article.html
python3 scripts/wechat.py preview output/image-gallery/article.preview.html --out output/image-gallery/preview --widths 320,390,430 --strict
python3 scripts/wechat.py validate output/image-gallery/article.html --profile wechat --out output/image-gallery/wechat-validation.json
```

实际稿件放独立工作区。替换图片、图注和尺寸后再渲染；跨编辑器交付前按[图片托管](image-hosting.md)换成已验证的 HTTPS 直链。相同图片不必因更换图集结构重新上传。复制的是浏览器中的正文内容，而非 HTML 源码或整条图集的截图。

结构由两层组成：外层 `width:100%;overflow-x:auto;overflow-y:hidden;white-space:nowrap`；内层多个 `display:inline-block;vertical-align:top` 的图片项，每项宽度不超过视口。每张图保持 `display:block;width:100%;max-width:100%;height:auto`，填写准确的 `alt`、`data-w`（原宽）和 `data-ratio`（原高／原宽）。不要用一幅超宽 SVG 承载所有照片，也不要只把 `max-width:none` 加到超宽节点上；检查器的 `!important` 规则仍会覆盖它。

外层 `font-size:0;line-height:0` 可消除行内块之间的换行空隙，图注明确恢复字号和行高。可用 `scroll-snap-type:x mandatory` 和 `scroll-snap-align:start` 对齐各项；保留“左右滑动”的方向提示，并让初始画面露出下一张。这里使用浏览器原生滚动，无 JavaScript。标题、图注、操作提示保持可编辑。

### 等高且不裁切

设第 i 张原图比例为 `r_i = 原宽 / 原高`，最大比例为 `r_max`。让最宽的一项占容器的 `p%`（示例 `p=90`），则：

```text
第 i 项宽度百分比 = p × r_i / r_max
所有照片显示高度 = 容器可用宽度 × (p / 100) / r_max
```

示例原图为 300×400、800×600、600×600，对应项宽 50.625%、90%、67.5%。项宽直接相对滚动视口计算，不能再套一个超宽中间轨道。图片项不增加水平内边距或边框，间隙使用项的右边距，最后一项不留尾部间隙。图注不计入“照片等高”；多行图注可自然向下增长。

图片过于狭长时，这个公式可能把其他照片缩得太小。此时先按相近比例分组或单图展示，不以裁切人物、拉伸图片或隐藏内容换取齐整。

## 通栏色块与正文分层

```html
<section style="width:100%;margin:0;padding:0;box-sizing:border-box;background:#f4f1eb;">
  <section style="width:100%;margin:0;padding:18px 24px;box-sizing:border-box;background:#34445c;color:#fff;">
    <p style="margin:0;">可编辑的通栏标题</p>
  </section>
  <section style="margin:0;padding:20px 24px;box-sizing:border-box;">
    <p style="margin:0;">正文在内部收窄，色块保持通栏。</p>
  </section>
</section>
```

需要更宽的照片时，也将照片与带内边距的正文区域设为同级。已复现的风险是“带左右内边距的父级 + 负水平边距出血子级”被最大宽度截断，而不是所有负边距均被禁止。标题编号、装饰和其他重叠结构应分别检查。

## 验证与证据

先用 `wechat.py` 渲染最终正文并查看预览，再运行官方检查。出现宽度差异时，补充普通环境与以下约束环境的对比；规则来自锁定的 `verify-article-structure@0.2.30/dist/engine/layout.js`，不是对微信所有导入改写的模拟：

```css
#wechat-article * {
  max-width: 100% !important;
  box-sizing: border-box !important;
  -webkit-box-sizing: border-box !important;
  word-wrap: break-word !important;
}
```

覆盖手机宽度 320/390/430px 和检查器宽度 375/585/677px。回归示例见 [gallery.test.mjs](../tests/gallery.test.mjs)，执行 `node --test tests/gallery.test.mjs`。

逐项检查：

1. 图片全部加载，展示比例符合原图，照片高度一致；正文不发生横向溢出。
2. 图集 `scrollWidth > clientWidth`，每项可以完整进入视口，首张与末张均可达；仅有程序设置 `scrollLeft` 成功还不够，还需横滚及触摸滑动检查。
3. 通栏左右边界与外层重合，图集与正文的左右内边距对齐；叠加宽度约束后不产生新的缺口。
4. 截图前等惯性滚动与吸附结束，再 `scrollTo({left:0,behavior:'instant'})` 并确认位置稳定。触摸结束后立刻截图可能截到错误的中间状态；固定短延时不能作为归位证据。
5. `data-ignore-width` 仅标注滚动容器和必要的内部段落；不标整篇。它只影响检查器宽度规则，不会修复尺寸。
6. 实际复制到公众号后再检查图片转存、滑动、首尾图片与手机显示。保存所用导入路径和目标端结果；缺少这些证据时如实写明未验证，保持 `wechat_verified:false`。

结构检查通过，可能仍有局部不对称或复制失败；本地手势检查通过，也不代表微信客户端采用了相同 DOM。新模板、不同复制方式与不同图集均应保留各自的验证范围。
