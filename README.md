# Infographic Skills

An [Agent Skill](https://agentskills.io) that turns a topic into a prompt for an image model, and into the picture when your agent has an image tool. You give the points. The skill picks the drawing and the look, and writes a prompt that spells every label the way you wrote it.

The skill draws four types of infographic.

| # | Type | For | Layouts |
|---|---|---|---|
| 1 | Levels | Points ranked from lowest to highest | `pyramid`, `pyramid-table`, `staircase`, `winding-path` |
| 2 | Steps | A how-to or a process, in order | `flow`, `timeline`, `winding-path`, `cycle` |
| 3 | List | Points of equal weight, in no order | `grid`, `hub`, `rows` |
| 4 | Versus | Two things side by side | `side-by-side`, `iceberg`, `before-after`, `diagonal` |

Every layout works with every style. The default style is `clean-editorial` in the light theme. The others are optional and picked by name: `sketchnote`, `whiteboard-sketch`, `glass-3d`, `consulting-slide`, `academic-editorial`, `developer-schematic`, `blueprint`, `flat-vector`, `swiss-poster`, `isometric` and `tech-gradient`. Each has a light and a dark theme. The full list with one line per entry is in [CATALOG.md](skills/infographic/CATALOG.md).

## Example

The content is one small JSON file. The example below is [examples/levels.json](skills/infographic/examples/levels.json), cut to two of its five points:

```json
{
  "type": "levels",
  "title": "THE 5 LEVELS OF AI",
  "points": [
    { "title": "Chatbots", "text": "Answers direct prompts using conversational pattern matching.", "icon": "a speech bubble" },
    { "title": "Reasoners", "text": "Solves complex logic, math and coding problems step by step.", "icon": "a brain with gears" }
  ]
}
```

With nothing else named, the skill builds this prompt from the full file:

<!-- sample:start -->
```text
Create a clean, modern editorial vector infographic titled "THE 5 LEVELS OF AI" in bold sans-serif type at the top.
Design a large, centered 5-tier pyramid that rises from a wide foundation at the bottom to a sharp apex at the top. Level 1 is the base and Level 5 is the apex. Each tier is a distinct muted color block with a minimalist vector icon inside it. Put the title and the description of each level in a callout label beside its tier, connected by thin leader lines.
- Level 5: Organizations & AGI (a minimalist vector icon of a network of nodes): Coordinates autonomous multi-agent systems at full enterprise scale.
- Level 4: Innovators (a minimalist vector icon of a lightbulb and a flask): Discovers novel solutions, research and complex strategies.
- Level 3: Autonomous Agents (a minimalist vector icon of a compass and a wrench): Plans multi-step workflows, calls tools and executes tasks independently.
- Level 2: Reasoners (a minimalist vector icon of a brain with gears): Solves complex logic, math and coding problems step by step.
- Level 1: Chatbots (a minimalist vector icon of a speech bubble): Answers direct prompts using conversational pattern matching.
Style: Modern editorial vector design with crisp sans-serif typography, a clean balanced layout, generous whitespace and subtle drop shadows. Warm off-white paper background, dark charcoal text, and a muted palette of slate gray, soft teal, steel blue, warm amber and coral red. 4:5 vertical aspect ratio.
Text: spell the title and every label exactly as written here, keep all text sharp and readable, and add no other words, logos or watermarks.
```
<!-- sample:end -->

Name a layout, a style, a theme or a ratio to change the picture and keep the words:

```bash
cd skills/infographic
python3 scripts/build_prompt.py examples/levels.json --layout staircase --style sketchnote
python3 scripts/build_prompt.py examples/versus.json --layout iceberg --style flat-vector --theme dark
python3 scripts/build_prompt.py examples/versus.json --style developer-schematic --ratio 16:9
```

## Install

With the [skills CLI](https://github.com/vercel-labs/skills), which installs into Claude Code, Codex, Cursor and other agents:

```bash
npx skills add ivikash/infographic-skills
```

By hand, copy the one folder into your agent's skills directory. For Claude Code:

```bash
git clone https://github.com/ivikash/infographic-skills.git
cp -r infographic-skills/skills/infographic ~/.claude/skills/
```

The skill is Markdown files and one Python script that uses only the standard library. The skill needs no API key and makes no network call. Your agent's own image tool makes the picture. With no image tool you get the prompt to paste into an image model.

## Use

Ask in plain words. The agent loads the skill when the request matches.

```text
Make an infographic of the four stages of team maturity.
Make an infographic: how to fine-tune a model.
Make an infographic of my seven tips for better code reviews, as a sketchnote.
Make a "monolith vs microservices" infographic as an iceberg, dark theme.
```

## Contribute

A contribution is one Markdown file. No code changes.

| # | You want to add | You write | Copy from |
|---|---|---|---|
| 1 | A style, such as watercolor or pixel art | `skills/infographic/styles/<name>.md` | [templates/style.md](templates/style.md) |
| 2 | A layout, such as a ladder or a tug of war | `skills/infographic/layouts/<type>/<name>.md` | [templates/layout.md](templates/layout.md) |
| 3 | A type, such as a timeline of dates or a chart of numbers | A type file, one layout and one example | [templates/type.md](templates/type.md) |

Then run one command. The command checks your file, builds a prompt for every type, layout, style and theme, and updates the catalog:

```bash
python3 scripts/check.py --write
```

[CONTRIBUTING.md](CONTRIBUTING.md) has the steps. Do you have a prompt that made a good picture and no time to write the file? Open an issue with the "Propose a style" form and paste the prompt there.

The repository has no gallery yet. A picture made from one of these prompts is welcome in a pull request.

## How it fits together

| # | Path | What it holds |
|---|---|---|
| 1 | `skills/infographic/SKILL.md` | The steps the agent follows |
| 2 | `skills/infographic/types/` | One file per type: its fields, its limits and how its points are listed |
| 3 | `skills/infographic/layouts/<type>/` | One file per layout: the drawing, with no colors or fonts |
| 4 | `skills/infographic/styles/` | One file per style: five phrases, a look, a light palette and a dark one |
| 5 | `skills/infographic/scripts/build_prompt.py` | Joins one type, one layout and one style into a prompt |
| 6 | `scripts/check.py` | The check that runs on every pull request |
| 7 | `tests/` | Tests of the script and of the check: `python3 -m unittest discover -s tests` |
| 8 | `GLOSSARY.md`, `docs/decisions.md` | The words used here, and why things are the way they are |

## Author

Vikash Agrawal

- [LinkedIn](https://linkedin.com/in/ivikash)
- [Instagram](https://instagram.com/decodingwithvikash)
- [X](https://x.com/know_vikash)
- [YouTube](https://youtube.com/@VikashAgrawal)

## License

[MIT](LICENSE)
