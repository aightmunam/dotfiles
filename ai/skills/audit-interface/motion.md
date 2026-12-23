# Motion

Read this file when the audit or the build covers motion. Each line gives one rule. `source-map.md` gives the source of each line.

- Do not animate an action that the user does 100 or more times a day. Do not animate an action that starts from the keyboard.
- Use ease-out for elements that enter or exit. Use ease-in-out for elements that move on the screen. Do not use ease-in on UI.
- Curves: `cubic-bezier(0.23, 1, 0.32, 1)` for ease-out, `cubic-bezier(0.77, 0, 0.175, 1)` for ease-in-out, `cubic-bezier(0.32, 0.72, 0, 1)` for drawers.
- Use 100 to 160 ms for a press, and 125 to 200 ms for a tooltip. Use 150 to 250 ms for a dropdown, and 200 to 500 ms for a modal. Keep most UI motion under 300 ms.
- Make the exit faster than the entry (for example 250 ms in, 200 ms out).
- Give press feedback with `transform: scale(0.97)` on `:active`.
- Do not start an entry from `scale(0)`. Start from `scale(0.95)` with `opacity: 0`.
- Grow a popover from its trigger with `transform-origin`. Keep a modal centered.
- Delay the first tooltip. Show the next tooltips at once while the pointer stays in the group.
- Use CSS transitions, not keyframes, for state changes, so a new state can interrupt the motion.
- Animate only `transform` and `opacity`. Do not use `transition: all`. A small element may also use `clip-path`, `filter` or `grid-template-rows` when a recipe needs it.
- Springs: bounce 0.1 to 0.3, and usually 0.
- Stagger a list by 30 to 80 ms. Do not block input during the stagger.
- With `prefers-reduced-motion: reduce`, remove movement but keep opacity and color fades.
- Put hover effects inside `@media (hover: hover) and (pointer: fine)`.

## Performance

- Record the motion in the DevTools Performance panel with the CPU slowed. Layout or paint work in each frame is a finding.
- Keep each motion at 24 frames per second or more, on a slow phone too. Aim for the full rate of the screen. Make the motion simpler if it falls under that.
- Set `will-change` only on an element with a measured problem. Take it off when the motion ends.
- On pointer moves, write the style to the element that moves. A CSS variable on a parent makes each child calculate its style again.
- Keep an animated `blur()` under 20 px.
- Load the data before `document.startViewTransition()`. Change the page with no motion when the browser does not have that function.
- Set `::view-transition { pointer-events: none }`, so that the page takes clicks during the transition.

## Attention

- Show the first page load in its final state. Motion is for changes that come after it.
- Do not reveal each section on scroll. Do not run a decorative loop.
- Give a pause control to content that moves by itself for more than 5 seconds.

To build one of the common interactions (tabs, counters, sorting, drag, undo), read `../design-interface/motion-recipes.md`.
