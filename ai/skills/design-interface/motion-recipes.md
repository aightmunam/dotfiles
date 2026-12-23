# Motion Recipes

Read `../audit-interface/motion.md` first. It holds the general rules, curves and durations.
Then read `## Shared Code` and only the recipes that the UI needs.

- Use a recipe only when the brief or the interaction needs it. Do not add all of them to one page.
- The motion tokens of the project win over the values here.
- The code is plain CSS and JS. In React with Motion, use `## With Motion` and keep the rules.
- Recipes 4 and 13 animate `grid-template-rows`. Use that on one card or row at a time.
- Press uses `scale`, pull uses `translate`, and `flip` uses `transform`. Keep them apart so that they add up.

| Interaction | Recipe |
|---|---|
| A click or tap on a button | 1 |
| The active tab changes | 2 |
| A number changes | 3 |
| A card opens to show more | 4 |
| A hero button pulls to the pointer | 5 |
| A card glows below the pointer | 6 |
| An icon changes its meaning | 7 |
| A button opens into a small panel | 8 |
| Views go forward and back | 9 |
| A list changes its order | 10 |
| The user moves an item by hand | 11 |
| Any motion that a second click can hit | 12 |
| The user takes back a delete | 13 |

## Shared Code

```css
:root {
  --ease-out: cubic-bezier(0.23, 1, 0.32, 1);
  --ease-in-out: cubic-bezier(0.77, 0, 0.175, 1);
}
.sr-only { position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); white-space: nowrap; }
```

```js
const still = matchMedia('(prefers-reduced-motion: reduce)');
const EASE_OUT = 'cubic-bezier(0.23, 1, 0.32, 1)';

// Run change(), then move each element from its old screen position to its new one.
// The first measure includes a motion in progress, so a second call does not jump.
function flip(els, change, ms = 300) {
  const first = new Map(els.map(el => [el, el.getBoundingClientRect()]));
  const focused = document.activeElement;
  change();
  if (focused !== document.activeElement) focused?.focus({ preventScroll: true });
  for (const el of els) el.flip?.cancel();
  if (still.matches) return;
  const last = els.map(el => el.getBoundingClientRect());
  els.forEach((el, i) => {
    const dx = first.get(el).left - last[i].left;
    const dy = first.get(el).top - last[i].top;
    if (!el.isConnected || (!dx && !dy)) return;
    el.flip = el.animate(
      { transform: [`translate(${dx}px, ${dy}px)`, 'none'] },
      { duration: ms, easing: EASE_OUT },
    );
  });
}
```

## 1. Button Press

- Press in fast and release slower.
- Do not scale a large card or a full-width row. Make its background darker.
- Show no press on a disabled or busy button.

```css
.btn { transition: scale 200ms var(--ease-out), background-color 150ms; }
.btn:active:not(:disabled, [aria-busy="true"]) { scale: 0.97; transition-duration: 100ms; }
@media (prefers-reduced-motion: reduce) { .btn:active { scale: none !important; } }
```

## 2. Tab Indicator

- Use one indicator that moves. Do not fade a background on each tab.
- Clip a copy of the tab row in the active style. The text color then changes exactly at the edge.
- Place the indicator with no motion on first paint and on resize.
- Give the copy `aria-hidden="true"`. Use `span` elements in it, not buttons.

```css
.tabs { position: relative; display: flex; }
.tabs-active { position: absolute; inset: 0; display: flex; pointer-events: none; transition: clip-path 250ms var(--ease-in-out); }
@media (prefers-reduced-motion: reduce) { .tabs-active { transition: none; } }
```

```js
function moveIndicator(tabs, tab, jump = false) {
  const layer = tabs.querySelector('.tabs-active');
  const right = tabs.clientWidth - tab.offsetLeft - tab.offsetWidth;
  if (jump) layer.style.transition = 'none';
  layer.style.clipPath = `inset(0px ${right}px 0px ${tab.offsetLeft}px round 999px)`;
  if (jump) { layer.offsetWidth; layer.style.transition = ''; }
}
// new ResizeObserver(() => moveIndicator(tabs, activeTab(), true)).observe(tabs);
```

## 3. Number Counter

- Move only the digits that change. A rise moves up and a fall moves down.
- Show the real value on first paint. Do not count from zero.
- Announce the final value once. Hide the moving digits from screen readers.
- Do not animate a number that changes more than once each second.

```html
<span class="count"><span class="sr-only" role="status"></span><span class="digits" aria-hidden="true"></span></span>
```

```css
.digits { display: inline-flex; font-variant-numeric: tabular-nums; }
.digits > span { display: inline-grid; overflow: clip; }
.digits > span > span { grid-area: 1 / 1; }
```

```js
function setCount(el, next) {
  const [spoken, digits] = el.children;
  const firstPaint = el.dataset.value === undefined;
  const up = next > Number(el.dataset.value) ? 1 : -1;
  const text = next.toLocaleString();
  if (!firstPaint && Number(el.dataset.value) === next) return;
  el.dataset.value = next;
  spoken.textContent = text;
  while (digits.children.length > text.length) digits.firstChild.remove();
  while (digits.children.length < text.length) digits.prepend(document.createElement('span'));
  [...text].forEach((char, i) => {
    const slot = digits.children[i];
    if (slot.dataset.char === char) return;
    slot.dataset.char = char;
    const enter = document.createElement('span');
    enter.textContent = char;
    if (firstPaint || still.matches) return slot.replaceChildren(enter);
    const timing = { duration: 220, easing: EASE_OUT, fill: 'forwards' };
    // One keyframe only: each old digit leaves from where it is now.
    for (const old of slot.children) {
      old.animate({ translate: `0 ${-100 * up}%`, opacity: 0 }, timing).onfinish = () => old.remove();
    }
    slot.append(enter);
    enter.animate({ translate: [`0 ${100 * up}%`, '0 0'], opacity: [0, 1] }, { ...timing, fill: 'none' });
  });
}
```

## 4. Expanding Cards

- Grow the same card. Do not close it and open a different box.
- Fade the new content in after the growth starts. Fade it out before the card closes.
- Keep the title and the image in place while the card grows.
- Put `aria-expanded` on the button. Escape closes the card and returns the focus to the button.
- For a card that becomes a full page, use a view transition with one `view-transition-name` on both states.

```css
.card-more { display: grid; grid-template-rows: 0fr; transition: grid-template-rows 220ms var(--ease-out); }
.card-more > div { min-height: 0; overflow: hidden; opacity: 0; visibility: hidden; transition: opacity 100ms, visibility 0s 220ms; }
.card[data-open] .card-more { grid-template-rows: 1fr; transition-duration: 270ms; }
.card[data-open] .card-more > div { opacity: 1; visibility: visible; transition: opacity 180ms 80ms, visibility 0s; }
@media (prefers-reduced-motion: reduce) { .card .card-more { transition: none; } }
```

Put the padding on a child of the inner `div`. Padding on the `div` keeps the closed card open by that height.

## 5. Magnetic Buttons

- Use it for one rare action, such as a hero button. Do not use it in a tool, a form or a list.
- Move the face, not the button. The click area then stays still.
- Pull 8 px at most. Return the face when the pointer leaves.
- Put the background and the press `scale` on the face.

```css
.magnet { padding: 0; border: 0; background: none; }
.magnet > .face { display: block; transition: translate 250ms var(--ease-out), scale 200ms var(--ease-out); }
```

```js
function magnet(button, pull = 0.25, max = 8) {
  const face = button.querySelector('.face');
  const limit = v => Math.max(-max, Math.min(max, v * pull));
  button.addEventListener('pointermove', e => {
    if (e.pointerType !== 'mouse' || still.matches) return;
    const r = button.getBoundingClientRect();
    face.style.translate =
      `${limit(e.clientX - r.left - r.width / 2)}px ${limit(e.clientY - r.top - r.height / 2)}px`;
  });
  button.addEventListener('pointerleave', () => { face.style.translate = '0px 0px'; });
}
```

## 6. Mouse Spotlight

- Use it as decoration on a few cards. Do not put it on tables, forms or long text.
- Move one glow element. Do not write the position to a CSS variable on a parent.
- Keep the text contrast correct with the glow on and off.
- Show no glow on touch or with reduced motion. The card must be complete without it.

```css
.spot { position: relative; isolation: isolate; overflow: hidden; }
.glow { position: absolute; z-index: -1; left: -200px; top: -200px; width: 400px; height: 400px; pointer-events: none;
  background: radial-gradient(closest-side, rgb(255 255 255 / 0.12), transparent); opacity: 0; transition: opacity 200ms; }
@media (hover: hover) and (pointer: fine) and (prefers-reduced-motion: no-preference) { .spot:hover > .glow { opacity: 1; } }
```

```js
function spotlight(card) {
  const glow = card.querySelector('.glow');
  card.addEventListener('pointermove', e => {
    if (e.pointerType !== 'mouse' || still.matches) return;
    const r = card.getBoundingClientRect();
    glow.style.translate = `${e.clientX - r.left}px ${e.clientY - r.top}px`;
  });
}
```

## 7. Icon Morphing

- Put both icons in one slot. The button must not change its size.
- Use icons of one family with the same stroke width.
- Change the icon at the click. Do not wait for the server.
- For a toggle, keep one label and set `aria-pressed`. For a new action, change the label.
- Morph the path `d` only when both paths have the same commands. Safari needs a library for this.

```css
.swap { display: inline-grid; }
.swap > svg { grid-area: 1 / 1; transition: opacity 200ms, scale 250ms var(--ease-out), filter 200ms; }
.swap:not([data-on]) > .on, .swap[data-on] > .off { opacity: 0; scale: 0.5; filter: blur(4px); }
@media (prefers-reduced-motion: reduce) { .swap > svg { scale: none !important; filter: none !important; } }
```

## 8. Expanding Buttons

- The button becomes the panel. Both share one corner, one background and one radius.
- Clip the full panel to the button size. A scale changes the shape of the text and the corners.
- Open in 350 ms and close in 250 ms.
- Move the focus into the panel on open. Return it to the button on close.
- Escape and a click outside close the panel.
- Put a shadow on the parent as `filter: drop-shadow()`. The clip hides a `box-shadow`.

```css
.grow { position: relative; }
.grow-panel { position: absolute; top: 0; left: 0; visibility: hidden; pointer-events: none;
  clip-path: inset(0px calc(100% - var(--w)) calc(100% - var(--h)) 0px round 10px);
  transition: clip-path 250ms var(--ease-out), visibility 0s 250ms; }
.grow[data-open] .grow-panel { visibility: visible; pointer-events: auto; clip-path: inset(0px 0px 0px 0px round 10px);
  transition: clip-path 350ms var(--ease-out), visibility 0s; }
@media (prefers-reduced-motion: reduce) { .grow .grow-panel { transition: none; } }
```

```js
function growButton(root) {
  const button = root.querySelector('.grow-button');
  const panel = root.querySelector('.grow-panel');
  const set = (open, refocus = true) => {
    if (open === root.hasAttribute('data-open')) return;
    panel.style.setProperty('--w', `${button.offsetWidth}px`);
    panel.style.setProperty('--h', `${button.offsetHeight}px`);
    root.toggleAttribute('data-open', open);
    button.setAttribute('aria-expanded', open);
    if (open) panel.querySelector('input, button, a, [tabindex]')?.focus({ preventScroll: true });
    else if (refocus) button.focus({ preventScroll: true });
  };
  button.addEventListener('click', () => set(true));
  root.addEventListener('keydown', e => { if (e.key === 'Escape') set(false); });
  document.addEventListener('pointerdown', e => { if (!root.contains(e.target)) set(false, false); });
  return set;
}
```

## 9. Slide Direction

- Forward enters from the end side. Back enters from the start side.
- Get the direction from the order of the views, not from the last click.
- Move the old view and the new view at the same time.
- Turn the direction around for right-to-left text.
- In a small panel, move 8 to 24 px with a fade. Use the full width only for full pages.

```css
.views { display: grid; overflow: clip; --from: 24px; }
.views:dir(rtl) { --from: -24px; }
.views > * { grid-area: 1 / 1; transition: translate 250ms var(--ease-out), opacity 200ms, visibility 0s; }
.views > [data-side="-1"] { translate: calc(-1 * var(--from)) 0; }
.views > [data-side="1"] { translate: var(--from) 0; }
.views > :not([data-side="0"]) { opacity: 0; visibility: hidden; transition-delay: 0s, 0s, 200ms; }
@media (prefers-reduced-motion: reduce) { .views > * { translate: none !important; } }
```

```js
function showView(views, index) {
  [...views.children].forEach((view, i) => {
    view.dataset.side = Math.sign(i - index);
    view.inert = i !== index;
  });
}
```

## 10. Animated Sorting

- Change the data and the DOM order at once. Then move the rows with `flip`.
- Move all rows at the same time. A stagger makes the new order hard to follow.
- With more than about 50 visible rows, change the order with no motion.
- Keep the focus on the same item. Announce the new order in a status region.

```js
function sortRows(list, compare) {
  const rows = [...list.children];
  flip(rows, () => list.append(...rows.toSorted(compare)));
}
```

## 11. Drag and Drop

- The item follows the pointer 1 to 1, from the point where the user took it. Use no transition on it.
- Start after 3 px of movement, so that a click stays a click.
- The other items make room during the drag. The gap shows where the item will go.
- On release, move the item from its current position to its slot. Escape returns it to the start.
- Give each item "Move up" and "Move down" buttons, or a menu with the same actions. WCAG 2.5.7 requires a way with single clicks. Arrow keys alone do not pass.
- Announce the new position in a status region.
- In a long list, scroll when the pointer is near an edge.

```css
.sortable { position: relative; }
.handle { touch-action: none; cursor: grab; }
[data-drag] { position: relative; z-index: 1; box-shadow: 0 8px 24px rgb(0 0 0 / 0.16); }
[data-drag] .handle { cursor: grabbing; }
```

```js
function sortable(list, onDrop) {
  let drag = null;
  const middle = el => el.offsetTop + el.offsetHeight / 2;

  list.addEventListener('pointerdown', e => {
    const row = e.target.closest('.handle')?.closest('.sortable > *');
    if (!row || drag || e.button !== 0) return;
    drag = { row, id: e.pointerId, startY: e.clientY, moved: false,
      grab: e.clientY - row.getBoundingClientRect().top, order: [...list.children] };
    list.setPointerCapture(e.pointerId);
  });

  list.addEventListener('pointermove', e => {
    if (!drag || e.pointerId !== drag.id) return;
    const { row } = drag;
    if (!drag.moved && Math.abs(e.clientY - drag.startY) < 3) return;
    if (!drag.moved) { drag.moved = true; row.flip?.cancel(); row.dataset.drag = ''; }
    const top = e.clientY - drag.grab - list.getBoundingClientRect().top - list.clientTop;
    const others = [...list.children].filter(el => el !== row);
    const above = others.filter(el => middle(el) < top + row.offsetHeight / 2);
    if (above.length !== [...list.children].indexOf(row)) {
      // Move the others, not the row. A touch drag stops when its own node moves in the DOM.
      flip(others, () => { row.before(...above); row.after(...others.slice(above.length)); }, 200);
    }
    row.style.translate = `0px ${top - row.offsetTop}px`;
  });

  const end = keep => {
    if (!drag) return;
    const { row, order, moved } = drag;
    drag = null;
    if (!moved) return;
    flip([...list.children], () => {
      row.style.translate = '';
      if (!keep) list.append(...order);
    }, 250);
    const settle = row.flip;
    const done = () => { if (drag?.row !== row) delete row.dataset.drag; };
    settle?.playState === 'running' ? settle.finished.then(done, done) : done();
    if (keep) onDrop?.([...list.children]);
  };
  list.addEventListener('pointerup', e => { if (e.pointerId === drag?.id) end(true); });
  list.addEventListener('pointercancel', e => { if (e.pointerId === drag?.id) end(false); });
  addEventListener('keydown', e => { if (e.key === 'Escape') end(false); });
}

// "Move up" uses step -1. "Move down" uses step 1.
function moveRow(row, step) {
  const other = step < 0 ? row.previousElementSibling : row.nextElementSibling;
  if (other) flip([row, other], () => (step < 0 ? row.after(other) : row.before(other)));
}
```

## 12. Interruptible Animations

- Change the state at the click. The motion shows the state and never holds it.
- Start each new motion from the value on the screen. A CSS transition does this. A keyframe animation starts again from its first frame.
- With WAAPI, read the position before you cancel. Or give one keyframe, so that the start is the current value.
- Do not use an `isAnimating` flag or a queue. Do not disable a button during motion.
- Do not put a state change in `transitionend` or `setTimeout`. Use them only to take a node out of the DOM. Check the state again first.
- Give a closing overlay `pointer-events: none` at once.
- After a throw or a drag, use a spring that takes the current speed.
- A view transition cannot turn around. Do not use it for a control that users click fast.

Test each one: click at 30% and at 70% of the motion. Then click five times in one second. The last click must win, with no jump.

## 13. Animated Undo

- Delete at once. Do not ask "Are you sure?" when Undo can bring the item back.
- Keep the row in the DOM and close it. Undo then opens it from its current height, in the same place.
- Show a real "Undo" button with the name of the item. A shake or a shortcut is only an extra.
- Leave the row out of counts, sorting and drag while it has `data-gone`.
- If the Undo message has a time limit, stop the timer on hover and on focus.
- Move the focus to "Undo" after a delete. Move it back to the row after an undo.
- Take the row out of the DOM when the message closes. Check first that the row still has `data-gone`.

```css
.row { display: grid; grid-template-rows: 1fr; transition: grid-template-rows 200ms var(--ease-out), opacity 150ms, visibility 0s; }
.row > div { min-height: 0; overflow: hidden; }
.row[data-gone] { grid-template-rows: 0fr; opacity: 0; visibility: hidden; transition-delay: 60ms, 0s, 260ms; }
@media (prefers-reduced-motion: reduce) { .row { transition: opacity 150ms; } }
```

```js
const remove = row => { row.dataset.gone = ''; row.inert = true; };
const undo = row => { delete row.dataset.gone; row.inert = false; };
```

Put the padding and the border on a child of the inner `div`. Put no `gap` on the list.

## With Motion

Use this section only when the project already has `motion/react`.

- Tab indicator: `layoutId` on one element in the active tab.
- Sorting and expanding: `layout` on each row or card. Put `layout` on the text too, or it stretches.
- Slide direction: pass `custom={direction}` to `AnimatePresence` and to the child. The view that leaves reads the first one.
- Exit with no wait: `mode="popLayout"`. `mode="wait"` makes the user wait for the exit.
- First paint: `initial={false}` on `AnimatePresence`.
- Pointer values: `useMotionValue` with `useSpring`. React state renders again on each move.
- Reduced motion: `<MotionConfig reducedMotion="user">` at the root.
