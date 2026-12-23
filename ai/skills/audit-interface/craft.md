# Craft

Build to these rules, and audit against them. The detector does not check them. The decided design wins over each value here. `tells.md` holds the rules for sentence case, button labels and gray tints. `source-map.md` gives the sources.

## Text

- Left-align text of more than two lines. Center only short text.
- Set body text at weight 400. Do not use a weight under 400 for text smaller than 18 px.
- Give large headlines a line height of 1.0 to 1.2. Give body text about 1.5.
- Put more space above a heading than below it. The heading then belongs to the text that follows.
- Make the gap between a title and its small text equal to the height of the small text.
- Hang the opening quote mark outside the text edge. Use a negative `text-indent`. `hanging-punctuation` works only in Safari.
- Use slashed zeros in code and IDs with `font-variant-numeric: slashed-zero`. Check that the font has them.
- Right-align number columns and their headers. Use `tabular-nums`.

## Layout

- Use few alignment lines. Start most items on the same two or three vertical lines.
- Align text of different sizes on one row with `align-items: baseline`.
- Let the background of a hover, a selection or a highlight stick out past the text. Use padding and an equal negative margin. The text then stays on its line.
- Nothing scrolls sideways at 320 px. Only a wide table or a code block scrolls, inside its own box. Give that box `overflow-x: auto` and `position: relative`. Without `position`, a hidden `.sr-only` label in the box makes the page wider.
- Size a full screen with `min-height: 100svh`, not `100vh`. The mobile browser bar covers part of `100vh`.

## Buttons and Forms

- Make a button about twice as high as its line of text.
- Make the side padding of a button about twice its top padding.
- Keep a button label on one line with `white-space: nowrap`. Shorten a label that does not fit.
- Make the main button of a landing page larger than an app button, at least 48 px high.
- Keep Delete away from Save. Put it at the other end of the row or in a menu.
- Give each field a visible label. A placeholder is only an example of the input.
- Keep a visible focus ring. Do not write `outline: none` without a new ring.
- Give each empty state an action that can fill it ("Add an alert"). If it needs sign-in or setup, link to that step.

## Color

- Use the tokens of the design system. Do not write a raw value where a token exists.
- Give each color one hue. All its shades keep that hue and change only in lightness and chroma.
- Put tinted text on a colored surface. Use a light or dark shade of the surface hue, not gray. Keep the contrast at 4.5:1.
- Tint a shadow on a colored surface with the hue of that surface. Do not use plain black.
- Build a shadow from two or three layers: a small sharp one and a large soft one.
- Use lower chroma for colors in dark mode.
- Ease a gradient that fades to transparent. Add three or more stops on a curve, so that no hard edge shows.
- Fade overlapping items as a group. Put `opacity` on the parent, not on each item.
- Say urgency in words ("Leaves in 4 minutes"). Color only supports the words.

## Page Head

- Write all five tags on each public page: `title`, `description`, `og:title`, `og:description` and `og:image`.
- Use a preview image of 1200 by 630 px with an absolute URL. If no image exists, keep the `og:image` tag with a placeholder in brackets. List it under Placeholders.
