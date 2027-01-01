---
name: infographic
description: Writes an image-model prompt for an infographic, and makes the image when the agent has an image tool. It draws four types, each with its own layouts. The types are Levels (points ranked lowest to highest), Steps (a how-to or process in order), List (points in no order) and Versus (two things side by side). Every type works in any named style, in a light or dark theme. Use when asked for an infographic, a how-to or step-by-step picture, tips or kinds of a thing as a picture, a pyramid of levels, an "X vs Y" picture, or a prompt for one.
license: MIT
---

# Infographic

Turn a topic or notes into one image-model prompt for an infographic. The prompt is always the output. The image is added when you hold an image tool.

Every prompt is built from three files and two switches.

| # | Word | What it is | Where it lives |
|---|---|---|---|
| 1 | Type | The shape of the content | `types/<type>.md` |
| 2 | Layout | The drawing that holds the content | `layouts/<type>/<layout>.md` |
| 3 | Style | The look: medium, lettering, colors | `styles/<style>.md` |
| 4 | Theme | `light` or `dark` | A section of the style file |
| 5 | Ratio | Width to height, such as `4:5` | Named by the style, or by the request |

[CATALOG.md](CATALOG.md) lists every type, layout and style with the defaults. Read it when the request names a look or a drawing, or asks what is available.

## Steps

Run every command from the folder that holds this file.

1. **Choose the type.** Read the "Use when" section of each file in `types/` and pick the one type whose section the content matches. When the content fits no type, tell the person which type is nearest and what in the content would have to change, then wait for their answer. Done when the content matches the "Use when" section of one type file, or the person has that reply.

2. **Write the content** as a JSON file with the fields of that type, in any folder. `examples/<type>.json` shows the shape.
   - The words in the content are the words drawn in the picture, in the letter case you write them. Keep them short: a title has at most 8 words, a point title or label at most 4 and a point text at most 14. Count them yourself, because the script checks only the number of points.
   - Take the facts from the person's notes. Name in your reply the title and every point you wrote yourself.
   - Leave `icon` and `visual` out when the notes name no drawing. The layout and the style then choose one.

   Done when the number of points in each group is inside the limits of the type, and every point is a label or has a title.

3. **Choose the layout, style, theme and ratio.** Words in the request decide. "As a staircase" is a layout and "sketchnote" is a style. "Dark" is a theme and "widescreen" is the ratio `16:9`. Pass a flag only for what the request names. Everything else keeps its default.

4. **Build the prompt.**

   ```bash
   python3 scripts/build_prompt.py content.json
   python3 scripts/build_prompt.py content.json --layout staircase --style sketchnote --theme dark --ratio 16:9
   ```

   Give the path of your content file in place of `content.json`. The script prints the prompt and exits with code 0. Exit code 2 prints the one thing to fix. Fix it and build again. Without Python, fill the lines under "Prompt order" in `CATALOG.md` by hand from the same three files. Done when the prompt holds the title, every group name and every point title or label exactly as written in the content.

5. **Deliver.** Show the prompt in a code block, under one line that names the type, layout, style, theme and ratio used.
   - With an image tool: generate the image from the prompt unchanged and show both. Then look at the image and compare the title, the number of points and every label with the content. On a difference, generate a second time, then report what still differs.
   - With no image tool: say the prompt is ready to paste into an image model.

## Changing the result

To change the words in the picture, change the content file and build again. To change the look, pass another style, layout, theme or ratio. A look that no style covers is a new style file: one Markdown file with five phrases and two palette sentences. The repository's [CONTRIBUTING.md](https://github.com/ivikash/infographic-skills/blob/main/CONTRIBUTING.md) shows how to add a style, a layout or a type.
