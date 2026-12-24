# Motion Patterns

Motion must do one of four jobs: direct attention, explain a mechanism, show a state change, or build intentional emotional rhythm. Anything else is deleted.

## Recommended patterns

- Input → processing → output product demonstration (the strongest proof motion for tools)
- Scroll-driven product explanation (pin + scrub, one idea per pinned scene)
- Before/after comparison (drag slider or crossfade)
- Progressive reveal of a workflow (steps light up as they're explained)
- Hover state that exposes product depth (desktop only; must have tap equivalent)
- Cursor simulation only where it clarifies actual use
- Number/data transition only when the number itself matters
- Gallery, scene, or artwork transition for emotional pacing (museum/premium)

## 从案例判断该怎么动

参考[原站观察](hero-backgrounds.md#案例选择)。记录触发动作、变化的元素、保持不动的信息、结束状态和减少动态时的替代。停在一张截图只能判断构图。优先选能解释产品的一处变化。

- 从材质近景切到产品细节，保持纹理位置或轮廓连续。缩小到手机后，检查起点和终点都能认出关键部位。
- 点击不同工件换样时锁住角度和光向。手动拖动时只让角度跟手，结束后停在用户选定的位置。
- 产品演示里让选中项、帧号、主画面和背景同步。快速连续切换时用最后一次选择，避免排队播放旧状态。
- 套色、分层和前后对照应共用对齐点，切换说明与图层一起更新。减少动态时直接显示目标状态。

## Timing

| Interaction | Duration |
|---|---|
| Button press / hover feedback | 100–200ms |
| Card hover / menu | 200–350ms |
| Content reveal | 400–700ms |
| Scene transition | 700–1200ms |
| Product demo loop | 5–12s |

Easing: entrances ease-out, exits ease-in, movement ease-in-out. Default `cubic-bezier(0.22, 1, 0.36, 1)` for reveals.

## Prohibitions

- Do not animate everything into view — reserve entrance animation for the 2–3 moments that matter.
- No scroll-jacking that blocks reading; the user must always be able to scroll past.
- No continuous motion without purpose (floating orbs, endless particle fields).
- Text must never wait for an animation to become readable.
- Drop decorative parallax on mobile. When rotation or zoom is how visitors compare objects, preserve touch and keyboard control. Redraw on input, never require continuous motion, and provide a static comparison if rendering fails.
- Always support `prefers-reduced-motion`: animations collapse to opacity-only or none; demo loops show a static final frame.

## Implementation notes

- CSS transitions/animations first; JS (IntersectionObserver) for scroll reveals; GSAP + ScrollTrigger only when the page genuinely needs pinning/scrubbing (then consult the gsap-core / gsap-scrolltrigger skills; gsap-performance for jank).
- Taste layer: emil-design-eng for easing/duration/physicality judgment; apple-design for gesture-driven or spring-based interactions; animation-vocabulary to name an effect precisely before prompting for it.
- Test the built page for purpose, easing, interruptibility and accessibility. Check pending, failure and recovery with [OJO 06](ojo-design.md). Any specialist skills mentioned here are optional.
- Animate `transform` and `opacity` only; never `top/left/width/height`.
- Scroll reveals: threshold ~0.2, animate once, never re-trigger on scroll-up.
