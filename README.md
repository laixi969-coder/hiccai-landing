# hiccai-landing

一个 Skill 完成落地页策略、文案、设计、HTML 实现和浏览器验收。也能单独审一张首屏、校一组中文价格，或把定稿排成可编辑的 SVG。

Plan, write, build and audit landing pages. The same entry point supports focused OJO design reviews, Chinese typography, responsive grids, interaction states and editable text proofs.

## 直接用

将整个 `hiccai-landing` 文件夹放到 Codex 的 `~/.codex/skills/` 或 Claude Code 的 `~/.claude/skills/`。已安装同名版本时先备份，在原位置更新。Codex 用 `$hiccai-landing`，Claude Code 用 `/hiccai-landing`。无需 OJO 账号、LuminaFlow 或额外的子技能。

> $hiccai-landing 为春季乌龙茶做一个手机优先的新品落地页，主动作是预约试饮。保留瓶标和原价，先选一个视觉方向，再交可离线预览的 HTML。预约接口未接通，只做本地演示。

> $hiccai-landing 只审这两张首屏，目标是先看清品名，再看到价格。选一稿，只提一个改动，不改文件。

> $hiccai-landing 把「燕麦冰拿铁」「¥32」放进 328 CSS px 的菜单卡。左右各 16，价格留 64，间距 12。给字阶和断行，别改金额。

## 文案与品牌表达

新写或改写页面时会用到 [首屏、销售与分享文案](references/copy-patterns.md)。品牌表达看产品细节，转化文案看访客疑问与可验证的交付，分享文案看转给谁、为何值得转。示例与步骤均为落地页专用。

如已安装 [hiccai-wenan](https://github.com/laixi969-coder/hiccai-wenan)，可同时使用其对应模块。此处参考的是 [v4.1.0 的公开版本](https://github.com/laixi969-coder/hiccai-wenan/tree/8fcef7540b51017cbbdda13e7c30a49539b917e3)。原仓库标注 Private use，本包不附带该技能原文。单独安装 hiccai-landing 也可完成页面文案。

> $hiccai-landing 只改工具首页的主副标题和按钮。访客想知道能否在样片上试用，请用已知功能说明，不要写没有验证的提效比例。

## 按需使用

[主入口](SKILL.md) 保留页型、文案、标杆拆解、动效、design.md、构建与 SEO/GEO 规范。定方向用 04 审美和 05 品牌规范，定布局用 02 字阶和 03 网格，验收用 01 层级和 06 交互。07 单独交付排样，不会自动启动生图或发布。

[视觉与交互](references/ojo-design.md) · [可编辑文字层](references/type-proof.md) · [场景测试](test-prompts.json)

新页面先从产品和场景选底色，再确定配图和界面。用 [配色检查](references/ojo-design.md#palette) 对比候选方案、实测背景和文字对比度。已指定的品牌色按约束保留。示例里的颜色仅用于展示数据格式与排样。

需要离线核算和 SVG 时，使用 Python 3.9 或更新版的标准库。在技能目录运行以下命令。样例文案和金额均为虚构，SVG 输出路径需尚不存在。

```sh
python3 scripts/ojo.py row --width 328 --left 16 --right 16 --reserved 64 --gap 12 --text '燕麦冰拿铁' --size 18
python3 scripts/ojo.py grid --width 1080 --left 72 --right 72 --columns 6 --gap 24 --span 3
python3 scripts/ojo.py proof examples/menu.json examples/copy.json /tmp/hiccai-menu-preview.svg
python3 tests/test_ojo.py
```

前两项可复算品名可用宽 220、单列 136 和跨三列 456。第三项比对原文、框体与禁入区，输出 12 个可编辑文本节点。估宽与纯色背景对比度只供初筛，最终按目标字体和实际画面验收。

## 来源与许可

落地页部分基于 [laixi969-coder/hiccai-landing @ ed02f8f](https://github.com/laixi969-coder/hiccai-landing/tree/ed02f8f26fb66dbc0b9cfb933b6a12e481b24ad7)（上游 README 标注 MIT）。设计部分改编自本地 `ojo` 的 7 项 LuminaFlow 中文设计工作流和排样样例。原包的 72 项迁移矩阵是调研索引。本版不含 OJO 私有提示词或在线服务。

公开方法参考 [OJO Design Skills](https://github.com/touchine-ojo/OJO-Design-Skills/tree/3ef911afdc605395a9d74b39eacd0298b70960f9) 与 [Owl-Listener designer-skills](https://github.com/Owl-Listener/designer-skills/tree/42241ae6e1f74a536a731923b4ea3ec24a3a6a43)。保留 [OJO 许可](licenses/OJO-LICENSE.txt) 和 [Owl-Listener 许可](licenses/Owl-Listener-LICENSE.txt)。
