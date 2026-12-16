# Audit a Design System

Use this file when the audit target is the design system itself. Examples are its tokens, its `DESIGN.md`, and its specimen page.

The design system is now the target, not the decided design. Its rules do not allow tells.

1. Run the detector with `--no-design-system`.
2. For tokens alone, serve a specimen page. Scan each system and each theme by URL.
3. Sort each finding and each tell into one of two groups.
4. **Measured failure:** contrast under 4.5:1, UI text under 11px, a line over 80 characters, a missing state. Fix it in the tokens.
5. **Taste rule:** a font, a palette, a gradient, a label style, a glow, a layout habit. Do not change it. Write it under Proposed, with the change.
6. Update each `DESIGN.md` line that gives a value that you changed.
7. Tell the user that apps that copy the tokens must copy them again.
