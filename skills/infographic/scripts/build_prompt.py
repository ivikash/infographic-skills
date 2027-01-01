#!/usr/bin/env python3
"""Build one image-model prompt for an infographic.

Reads a content file (JSON) and the type, layout and style files of this
skill, and prints the prompt. It sends nothing anywhere and needs only the
Python standard library.

  python3 scripts/build_prompt.py content.json
  python3 scripts/build_prompt.py content.json --layout staircase --style sketchnote
  python3 scripts/build_prompt.py content.json --theme dark --ratio 16:9
  python3 scripts/build_prompt.py --list

Use - in place of content.json to read the content from standard input.
Exit code 0 prints the prompt. Exit code 2 prints what to fix.
"""

import argparse
import json
import re
import sys
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent

COMMENT = re.compile(r"<!--.*?-->", re.S)
OPTIONAL = re.compile(r"\[\[(.*?)\]\]", re.S)
PLACEHOLDER = re.compile(r"\{([a-z][a-z0-9_]*)\}")
RATIO = re.compile(r"^[1-9][0-9]?:[1-9][0-9]?$")
THEMES = ("light", "dark")
STYLE_PHRASES = ("medium", "lettering", "fill", "icon", "line")
NUMBER_WORDS = (
    "zero one two three four five six seven eight nine ten eleven twelve".split()
)

# The order of every prompt. {composition} comes from the layout, {list} from
# the type and the content, and the Style line from the style and the theme.
SKELETON = (
    'Create {medium} infographic titled "{title}" {lettering}.'
    '[[ Place this subtitle under the title: "{subtitle}".]]',
    "{composition}",
    "{list}",
    '[[Summary banner across the bottom: "{takeaway}"]]',
    "Style: {look} {palette} {ratio} {orientation} aspect ratio.",
    "Text: spell the title and every label exactly as written here, keep all "
    "text sharp and readable, and add no other words, logos or watermarks.",
)


class Problem(Exception):
    """Something the person can fix: a missing field, an unknown name."""


def read_definition(path):
    """Return (meta, sections) of one type, layout or style file.

    meta holds the `key: value` lines between the two --- lines, with the
    double quotes around a value removed. sections
    maps each lower-cased `## Heading` to its text joined into one line.
    """
    path = Path(path)
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---\n") or "\n---\n" not in text[4:]:
        raise Problem(f"{path.name}: the file must start with a --- block")
    head, _, body = text[4:].partition("\n---\n")
    meta = {}
    for line in head.splitlines():
        if not line.strip():
            continue
        key, colon, value = line.partition(":")
        if not colon:
            raise Problem(f"{path.name}: expected `key: value`, found `{line}`")
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] == '"':
            value = value[1:-1]
        meta[key.strip()] = value
    sections = {}
    current = None
    for line in COMMENT.sub("", body).splitlines():
        if line.startswith("## "):
            current = line[3:].strip().lower()
            sections[current] = []
        elif current is not None and line.strip():
            sections[current].append(line.strip())
    return meta, {name: " ".join(lines) for name, lines in sections.items()}


def render(template, values, where):
    """Fill {placeholders}. A [[block]] is dropped when a value in it is empty."""

    def known(name):
        if name not in values:
            raise Problem(f"{where}: unknown placeholder {{{name}}}")
        return str(values[name])

    def optional(match):
        inner = match.group(1)
        filled = [known(name) for name in PLACEHOLDER.findall(inner)]
        return inner if all(filled) else ""

    return PLACEHOLDER.sub(lambda m: known(m.group(1)), OPTIONAL.sub(optional, template))


def available(folder):
    return sorted(path.stem for path in Path(folder).glob("*.md"))


def load(folder, name, what):
    """Read folder/name.md, or say which names exist."""
    path = Path(folder) / f"{name}.md"
    if not path.is_file():
        names = ", ".join(available(folder)) or "none"
        raise Problem(f'no {what} named "{name}". Available: {names}')
    return read_definition(path)


def point_range(meta):
    low, _, high = meta.get("points", "").partition("-")
    return int(low), int(high or low)


def normalize(content, kind):
    """Return (title, groups). Each group is {name, visual, points}."""
    name = kind["name"]
    title = content.get("title")
    if not isinstance(title, str) or not title.strip():
        raise Problem('the content needs a "title"')
    groups = content.get("groups")
    if groups is None and "points" in content:
        groups = [{"points": content["points"]}]
    wanted = int(kind["groups"])
    if not isinstance(groups, list) or len(groups) != wanted:
        key = '"points"' if wanted == 1 else f'"groups" with {wanted} entries'
        raise Problem(f"a {name} infographic needs {key}")
    low, high = point_range(kind)
    cleaned = []
    for number, group in enumerate(groups, 1):
        if not isinstance(group, dict):
            raise Problem(f"group {number} must be an object")
        if wanted > 1 and not str(group.get("name", "")).strip():
            raise Problem(f'group {number} needs a "name"')
        points = []
        for point in group.get("points") or []:
            if isinstance(point, str):
                point = {"title": point}
            if not isinstance(point, dict) or not str(point.get("title", "")).strip():
                raise Problem(f'every point needs a "title" (group {number})')
            points.append(point)
        if not low <= len(points) <= high:
            raise Problem(
                f"a {name} infographic takes {low} to {high} points in a group, "
                f"and group {number} has {len(points)}"
            )
        cleaned.append(
            {
                "name": str(group.get("name", "")).strip(),
                "visual": str(group.get("visual", "")).strip(),
                "points": points,
            }
        )
    return title.strip(), cleaned


def orientation(ratio):
    width, height = (int(part) for part in ratio.split(":"))
    if width == height:
        return "square"
    return "vertical" if width < height else "widescreen"


def label(point):
    text = str(point.get("text", "")).strip()
    quoted = '"' + str(point["title"]).strip() + '"'
    return f'{quoted} with the caption "{text}"' if text else quoted


def build(content, layout=None, style=None, theme=None, ratio=None, root=SKILL):
    """Return the prompt for one content object. Arguments win over content keys."""
    root = Path(root)
    defaults = json.loads((root / "defaults.json").read_text(encoding="utf-8"))
    if not isinstance(content, dict):
        raise Problem("the content must be a JSON object")
    type_name = content.get("type")
    if not type_name:
        names = ", ".join(available(root / "types"))
        raise Problem(f'the content needs a "type". Available: {names}')
    kind, kind_sections = load(root / "types", type_name, "type")
    title, groups = normalize(content, kind)

    layout = layout or content.get("layout") or kind["default_layout"]
    layout_meta, layout_sections = load(
        root / "layouts" / type_name, layout, f"{type_name} layout"
    )
    style = style or content.get("style") or defaults["style"]
    style_meta, style_sections = load(root / "styles", style, "style")
    theme = theme or content.get("theme") or defaults["theme"]
    if theme not in THEMES:
        raise Problem(f'the theme is "light" or "dark", not "{theme}"')
    if theme not in style_sections:
        others = [
            name
            for name in available(root / "styles")
            if theme in read_definition(root / "styles" / f"{name}.md")[1]
        ]
        raise Problem(
            f'the style "{style}" has no {theme} theme. '
            f"Styles with a {theme} theme: {', '.join(others) or 'none'}"
        )
    ratio = ratio or content.get("ratio") or style_meta["ratio"]
    if not RATIO.match(str(ratio)):
        raise Problem(f'the ratio looks like "4:5" or "16:9", not "{ratio}"')

    positions = [
        part.strip() for part in layout_meta.get("positions", "").split("|") if part.strip()
    ]
    if len(groups) > 1 and len(positions) != len(groups):
        raise Problem(
            f'the layout "{layout}" needs {len(groups)} positions separated by |'
        )
    count = max(len(group["points"]) for group in groups)
    values = {
        "title": title,
        "subtitle": str(content.get("subtitle", "")).strip(),
        "takeaway": str(content.get("takeaway", "")).strip(),
        "bridge": str(content.get("bridge", "")).strip(),
        "count": count,
        "count_word": NUMBER_WORDS[count] if count < len(NUMBER_WORDS) else str(count),
    }
    for phrase in STYLE_PHRASES:
        values[phrase] = style_meta[phrase]
    for number, group in enumerate(groups, 1):
        values[f"name{number}"] = group["name"]
        values[f"position{number}"] = positions[number - 1] if positions else ""

    high_first = layout_meta.get("order", "low-first") == "high-first"
    lines = []
    for number, group in enumerate(groups, 1):
        point_lines = []
        if "point" in kind_sections:
            for n, point in enumerate(group["points"], 1):
                point_values = dict(
                    values,
                    n=n,
                    point=str(point["title"]).strip(),
                    text=str(point.get("text", "")).strip(),
                    hint=str(point.get("icon", "")).strip(),
                )
                point_lines.append(
                    render(kind_sections["point"], point_values, f"types/{type_name}.md")
                )
            if high_first:
                point_lines.reverse()
        if "group" in kind_sections:
            group_values = dict(
                values,
                n=number,
                position=values[f"position{number}"],
                name=group["name"],
                visual=group["visual"],
                labels=", ".join(label(point) for point in group["points"]),
                points="\n".join(point_lines),
            )
            lines.append(
                render(kind_sections["group"], group_values, f"types/{type_name}.md")
            )
        else:
            lines.extend(point_lines)

    values["composition"] = render(
        layout_sections["composition"], values, f"layouts/{type_name}/{layout}.md"
    )
    values["list"] = "\n".join(lines)
    values["look"] = style_sections["look"]
    values["palette"] = style_sections[theme]
    values["ratio"] = ratio
    values["orientation"] = orientation(ratio)
    rendered = (render(line, values, "the prompt order") for line in SKELETON)
    return "\n".join(line for line in rendered if line.strip())


def catalog(root=SKILL):
    """Return the Markdown list of every type, layout and style."""
    root = Path(root)
    defaults = json.loads((root / "defaults.json").read_text(encoding="utf-8"))
    out = [
        "# Catalog",
        "",
        "Generated by `python3 scripts/check.py --write` in the repository, from the "
        "files in `types/`, `layouts/` and `styles/`. Change those files and never "
        "this one.",
        "",
        "## Defaults",
        "",
        f"With nothing named, the style is `{defaults['style']}`, the theme is "
        f"`{defaults['theme']}`, the ratio is the one the style names and the layout "
        "is the default layout of the type.",
        "",
        "## Types",
        "",
        "| # | Type | What it holds | Groups | Points in a group | Default layout |",
        "|---|---|---|---|---|---|",
    ]
    types = available(root / "types")
    for number, name in enumerate(types, 1):
        meta, _ = read_definition(root / "types" / f"{name}.md")
        out.append(
            f"| {number} | `{name}` | {meta['summary']} | {meta['groups']} | "
            f"{meta['points'].replace('-', ' to ')} | `{meta['default_layout']}` |"
        )
    out += ["", "## Layouts", "", "| # | Type | Layout | What it draws |", "|---|---|---|---|"]
    number = 0
    for type_name in types:
        for name in available(root / "layouts" / type_name):
            meta, _ = read_definition(root / "layouts" / type_name / f"{name}.md")
            number += 1
            out.append(f"| {number} | `{type_name}` | `{name}` | {meta['summary']} |")
    out += ["", "## Styles", "", "| # | Style | Look | Themes | Ratio |", "|---|---|---|---|---|"]
    for number, name in enumerate(available(root / "styles"), 1):
        meta, sections = read_definition(root / "styles" / f"{name}.md")
        themes = ", ".join(theme for theme in THEMES if theme in sections)
        out.append(f"| {number} | `{name}` | {meta['summary']} | {themes} | {meta['ratio']} |")
    out += [
        "",
        "## Prompt order",
        "",
        "`scripts/build_prompt.py` fills these lines in this order. A `[[block]]` is "
        "left out when the content has no value for it.",
        "",
        "```text",
        *SKELETON,
        "```",
        "",
    ]
    return "\n".join(out)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Build one infographic prompt.")
    parser.add_argument("content", nargs="?", help="content JSON file, or - for stdin")
    parser.add_argument("--layout", help="layout name, for example staircase")
    parser.add_argument("--style", help="style name, for example sketchnote")
    parser.add_argument("--theme", choices=THEMES, help="light or dark")
    parser.add_argument("--ratio", help="width:height, for example 16:9")
    parser.add_argument("--list", action="store_true", help="print the catalog")
    args = parser.parse_args(argv)
    try:
        if args.list:
            print(catalog())
            return 0
        if not args.content:
            raise Problem("give a content JSON file, or --list")
        raw = (
            sys.stdin.read()
            if args.content == "-"
            else Path(args.content).read_text(encoding="utf-8")
        )
        try:
            content = json.loads(raw)
        except json.JSONDecodeError as error:
            raise Problem(f"the content is not valid JSON: {error}") from error
        print(build(content, args.layout, args.style, args.theme, args.ratio))
        return 0
    except (Problem, OSError, KeyError, ValueError) as error:
        print(f"build_prompt: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
