# Contributing

A contribution is one Markdown file. The script and the other files stay as they are.

Three words decide which file you write. [GLOSSARY.md](GLOSSARY.md) has the full list.

| # | Word | What it is | Example |
|---|---|---|---|
| 1 | Style | The look: medium, lettering, shapes and colors | `sketchnote` |
| 2 | Layout | The drawing that holds the content of one type | `pyramid` |
| 3 | Type | The shape of the content | `levels` |

You need Python 3.9 or later and nothing else.

## Add a style

A style works with every layout of every type, so one file adds your look to every infographic the skill can make.

1. Copy the template: `cp templates/style.md skills/infographic/styles/<name>.md`
2. Set `name:` to the file name. Fill the five phrases, the `## Look` sentence and the `## Light` palette. The comments in the template show the sentence each phrase lands in. `## Dark` is optional.
3. Check it and update the catalog: `python3 scripts/check.py --write`
4. Read a prompt in your style: `python3 skills/infographic/scripts/build_prompt.py skills/infographic/examples/levels.json --style <name>`
5. Open a pull request. A picture made from the prompt helps the review and is not required.

## Add a layout

A layout belongs to one type and works with every style.

1. Copy the template: `cp templates/layout.md skills/infographic/layouts/<type>/<name>.md`
2. Set `name:` to the file name and `type:` to the folder name. Describe the drawing under `## Composition` and say where the first and the last point go.
3. Use `{fill}`, `{icon}` and `{line}` where the drawing has a shape, a small picture or a connector. The style fills them in. Name no colors and no fonts.
4. A layout of Versus also needs `positions:`, which says where each of the two groups sits.
5. Run `python3 scripts/check.py --write`, read one prompt, and open a pull request.

## Add a type

Add a type when no existing type can hold the content without saying something false about it. Steps and List were added this way. A pyramid would rank the last step of a how-to above the first, and would give a set of tips an order it does not have. Events with dates and charts of numbers are the next candidates.

1. Copy the template: `cp templates/type.md skills/infographic/types/<name>.md`
2. Fill `groups:`, `points:`, `## Use when`, `## Content` and the line that lists one point. In `## Use when`, say which nearby content belongs to another type.
3. Add at least one layout in `skills/infographic/layouts/<name>/` and name it in `default_layout:`.
4. Add `skills/infographic/examples/<name>.json`, a small real example.
5. Name the type in the `description:` line of `skills/infographic/SKILL.md`. An agent reads only that line when it decides whether to load the skill.
6. Run `python3 scripts/check.py --write`, read one prompt, and open a pull request.

## Rules the check enforces

| # | Rule | Why |
|---|---|---|
| 1 | The file name is lower-case words joined by hyphens, and `name:` equals it | One name for one thing |
| 2 | Every style has a `## Light` palette | Light is the default theme, so every style must work with no flag |
| 3 | A style phrase has no full stop, and `## Look`, `## Light` and `## Dark` end with one | The phrases land inside sentences and the sections are sentences |
| 4 | `lettering:` asks for no capitals | The prompt tells the image model to spell the title as written, so the content decides the letter case |
| 5 | Every placeholder is one the script knows | A typo would otherwise reach the image model as `{fil}` |
| 6 | No word from [scripts/blocked-words.txt](scripts/blocked-words.txt) | A style describes a look in plain words. It names no company, publication, studio, designer, product or typeface |
| 7 | Every type builds with every layout, style and theme | A new file must not break a combination it has never seen |
| 8 | `CATALOG.md` and the sample in `README.md` match the files | They are copies. `--write` refreshes them |
| 9 | Every `---` block at the top of a file is valid YAML: no colon followed by a space inside a value, and a ratio in double quotes | GitHub and skill installers read that block as YAML. One bad line hides the skill from an agent |

The same check runs on every pull request.

## Propose without writing a file

Open an issue with the "Propose a style" form and paste a prompt that gave you a good picture. Someone can turn it into a style file from there.
