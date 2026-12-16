# DESIGN.md template

Write this file at the repo root when the project has no decided design. It follows the Google `DESIGN.md` format. Mark a value that you do not know as `[to be resolved during implementation]`.

```markdown
---
colors:
  <descriptive-name>: <oklch or hex>
typography:
  display: { family: <face>, weight: <n>, size: <rem> }
  body: { family: <face>, weight: <n>, size: <rem> }
  label: { family: <face>, weight: <n>, size: <rem> }
radius: { <level>: <px> }
spacing: { <step>: <px> }
---

# <Product> design

## Overview
<thesis, image stance, motion stance>

## Colors
<primary, secondary, neutral roles, and the color strategy>

## Typography
<roles: display, headline, title, body, label>

## Layout
<max width, grid, section spacing>

## Elevation & Depth
<border or shadow: pick one>

## Shapes
<radius for each nesting level>

## Components
<each component points to tokens, for example {colors.primary}>

## Do's and Don'ts
### Do:
- <exact value or pattern>
### Don't:
- <exact value or pattern>
```

Name colors by what they look like (`harbor-blue`), not by a scale step. Add each design correction from the user under `### Do:` or `### Don't:`.
