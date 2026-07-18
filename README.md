# hiccai-landing

**EN** | A Claude Code skill for planning, writing, designing, and building high-conversion landing pages — treating every page as a persuasion system, not a content container.

**中文** | 一个专做落地页的 Claude Code skill——把每个页面当作一套说服系统来规划、撰写、设计和实现，而不是一个内容容器。

---

## What it does / 它做什么

**EN** — Covers the full journey from brief to verified deliverable: strategy (proposition, user tension, proof path), narrative structure, layered copywriting, visual & motion direction, runnable single-file HTML implementation, and pre-delivery verification. Also handles audits and redesigns of existing pages. Every built page ships with SEO **and GEO** (Generative Engine Optimization) baked in: llms.txt, FAQPage JSON-LD, a quotable proposition in plain HTML, and AI-crawler access — so the page gets cited by ChatGPT/Perplexity/Claude, not just ranked by Google.

**中文** — 覆盖从需求到验证交付的全链路：策略（主张 / 用户张力 / 证明路径）、叙事结构、分层文案、视觉与动效方向、可直接打开的单文件 HTML 实现、交付前浏览器验证。同时支持对现有页面的审计和改版。产出的页面自带 SEO **与 GEO**（生成式引擎优化）：llms.txt、FAQ 结构化标注、纯 HTML 可引用主张、放行 AI 爬虫——不止被 Google 收录，还要被 ChatGPT/Perplexity/Claude 引用。

Page types / 适用页型：brand & product pages, AI tool / SaaS homepages, launch pages, campaign microsites, event & exhibition pages, lead-gen / B2B pages, premium real estate pages, app download pages.

## Core principles / 核心原则

| EN | 中文 |
|---|---|
| The first screen must answer: what is this, who is it for, what result, why believe it, what next. | 首屏必须回答五问：这是什么、为谁而做、带来什么结果、凭什么相信、下一步做什么。 |
| One page, one primary action. CTA = action + immediate outcome. | 一页只有一个主行动。CTA = 动作 + 即时结果。 |
| A claim without visible proof is an ad; with proof it becomes a decision. | 没有可见证明的主张只是广告；有证明的主张才构成决策。 |
| Never fabricate proof — no fake numbers, clients, testimonials, or tracking IDs. | 永不伪造证明——不编数据、不编客户、不编证言、不塞假埋点。 |
| Strategy before layout; skeleton checkpoint before full build; verify in a real browser before delivery. | 先策略后排版；整页构建前一屏骨架确认；交付前必须在真实浏览器中验证。 |
| Anti-generic: banned AI-aesthetic patterns (purple gradients, glass cards, clone sections) with an art-director screenshot pass before handoff. | 反 AI 俗套：明令禁止紫光渐变、玻璃卡片、克隆区块等套路，交付前有截图艺术总监自审环节。 |

## Structure / 目录结构

```text
hiccai-landing/
├── SKILL.md                        # Judgment + 8-step workflow / 判断与八步流程
├── test-prompts.json               # Evaluation prompts / 评测用测试 prompt
└── references/
    ├── page-types.md               # Per-page-type priorities / 各页型侧重
    ├── copy-patterns.md            # Copy formulas incl. Chinese rhythm / 文案公式与中文节奏
    ├── motion-patterns.md          # Motion jobs, timing, prohibitions / 动效职责、时长与禁令
    ├── benchmark-patterns.md       # Benchmark extraction method / 标杆拆解方法
    ├── design-md-template.md       # design.md template / 设计规格模板
    └── build-standards.md          # Build, SEO, perf, imagery, analytics / 实现与验收标准
```

## Install / 安装

```bash
git clone https://github.com/laixi969-coder/hiccai-landing.git ~/.claude/skills/hiccai-landing
```

Then trigger it in Claude Code by mentioning 落地页 / landing page, or run `/hiccai-landing`.
安装后在 Claude Code 中提到「落地页」或 landing page 即可触发，也可直接 `/hiccai-landing`。

## Works well with / 配套技能（可选）

- `gsap-*` skills (greensock/gsap-skills) — scroll-driven scenes, pinning, scrubbing / 滚动驱动动效
- `emilkowalski/skills` — motion taste review (easing, duration, physicality) / 动效品味审查
- `imagegen-frontend-web` — art direction for AI-generated section imagery / AI 配图艺术指导

The skill degrades gracefully without them. / 没有这些技能时会自动降级，不影响主流程。

## License

MIT
