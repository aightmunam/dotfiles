# Tells

These tells need judgment. The detector does not find them. Each line gives the tell, then the fix. `source-map.md` gives the source of each line.

## Copy

- A subtitle under each heading, or a reassurance line ("No credit card required"). Remove it, unless it is a fact that the user acts on.
- An error or empty state that chats ("Oops!"). Write one or two plain sentences: what happened, and what to do.
- Notes about the design inside the UI ("updates in real time"). Remove them.
- Many status facts joined with a middle dot. Keep the one fact the user acts on.
- Vague link and button labels ("Learn more", "Get started", "Submit"), or an arrow added to the label. Use a verb and an object ("Start a Pro trial"). Use an arrow only for an external link.
- Title Case headings, or app headings of more than five words. Use sentence case. Keep app headings short.
- A chart title that names the chart type. Write the finding as the title.
- The same fact in two places on one screen. Keep it in one place.
- A success message for an action that is not wired. Show success only after the real request succeeds.
- Emoji as icons or as list bullets. Use one icon set, or no icon.

## Layout

- A row of equal cards with a big number each (the hero-metric template). Show the one number that matters, in context.
- A grid of cards with the same icon, heading and text. Change the sizes, or use a list with inline icons.
- The default page order: hero, three features, call to action, newsletter. Order the page by the questions of its reader.
- The same vertical gap between all sections. Group related sections closer. Put more space between unrelated ones.
- Text edges that do not line up with box edges. Fix the padding of the container, not one margin.
- No maximum width on wide screens. Cap the content width. Let only the side gutters grow.
- A modal for a task that does not need to stop the user. Use an inline panel.

## Decoration

- A badge or a status dot with no real state behind it. Keep it only if live data sets it.
- A monospace font used to look technical. Use the body font. Use mono only for code and data.
- Stock framework colors, pure black, pure white, or gray with no tint. Tint the neutrals toward the brand hue. If the brand has no hue, tint them blue.
- A decorative drawing or stock browser frame. Use a real screenshot or photograph. For a requested product illustration or scripted demo, follow `../design-interface/product-demos.md`.
- Font weight 800 or 900 on headings. Use 500 to 700.
- Glass blur used as decoration. Use a solid surface with a border or a shadow.

## Interaction

- Missing states. Build default, hover, focus, active, disabled, loading, empty and error.
- The same lift or scale on each card on hover, or images that zoom on hover. Use one quiet hover signal.
- A toast for a change that the user can already see. Show nothing.
- Disabled shown only with opacity. Also set the `disabled` attribute and the cursor.
- A focus ring made with `border`. Use `outline` with `:focus-visible`.
