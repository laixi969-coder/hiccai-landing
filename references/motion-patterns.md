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
- No desktop 3D/parallax reproduced on mobile by default — replace with static composition or simple fade.
- Always support `prefers-reduced-motion`: animations collapse to opacity-only or none; demo loops show a static final frame.

## Implementation notes

- CSS transitions/animations first; JS (IntersectionObserver) for scroll reveals; GSAP + ScrollTrigger only when the page genuinely needs pinning/scrubbing (then consult the gsap-core / gsap-scrolltrigger skills; gsap-performance for jank).
- Taste layer: emil-design-eng for easing/duration/physicality judgment; apple-design for gesture-driven or spring-based interactions; animation-vocabulary to name an effect precisely before prompting for it.
- Test the built page for purpose, easing, interruptibility and accessibility. Check pending, failure and recovery with [OJO 06](ojo-design.md). Any specialist skills mentioned here are optional.
- Animate `transform` and `opacity` only; never `top/left/width/height`.
- Scroll reveals: threshold ~0.2, animate once, never re-trigger on scroll-up.
