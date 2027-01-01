#!/usr/bin/env python3
"""Check every type, layout and style file, then build every prompt they allow.

A contribution is one Markdown file, so this check is what tells a contributor
that the file fits. It fails when a file misses a field, uses an unknown
placeholder, names a blocked word, or leaves a placeholder in a built prompt.
It also keeps two copies equal to their source: the catalog inside the skill
and the sample prompt in README.md.

  python3 scripts/check.py            check only
  python3 scripts/check.py --write    also rewrite the catalog and the sample

Exit code 0 means every check passed. Exit code 1 lists what failed.
"""

import argparse
import contextlib
import importlib.util
import io
import json
import re
import shlex
import sys
from pathlib import Path

SKILL_NAME = "infographic"
MAX_DESCRIPTION = 1024
NAME = re.compile(r"^[a-z][a-z0-9]*(-[a-z0-9]+)*$")
LEFTOVER = re.compile(r"\{[a-z][a-z0-9_]*\}|\[\[|\]\]")
LETTER_CASE = re.compile(r"capital|upper.?case|all.caps|lower.?case", re.I)
SAMPLE = re.compile(r"(<!-- sample:start -->\n).*?(<!-- sample:end -->)", re.S)
UNSAFE_YAML = re.compile(r": | #|:$")
YAML_NUMBER = re.compile(r"\d+:\d+")
GALLERY_PICTURE = re.compile(r'<img src="(examples/[^"]+)"')
GALLERY_COMMAND = re.compile(r"<!-- command: python3 scripts/build_prompt\.py (.+?) -->")
GALLERY_REQUEST = re.compile(r"<br>([A-Z][^<\n]+)\n<!-- command:")
TEXT_SUFFIXES = {".md", ".json", ".py", ".txt", ".yml", ".yaml"}

TYPE_KEYS = ("name", "summary", "groups", "points", "default_layout")
LAYOUT_KEYS = ("name", "type", "summary")
STYLE_KEYS = ("name", "summary", "ratio", "medium", "lettering", "fill", "icon", "line")
STYLE_SENTENCES = ("look", "light", "dark")


def load_builder(skill):
    path = skill / "scripts" / "build_prompt.py"
    spec = importlib.util.spec_from_file_location("build_prompt", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class Check:
    def __init__(self, root):
        self.root = root
        self.skill = root / "skills" / SKILL_NAME
        self.builder = load_builder(self.skill)
        self.failures = []
        self.files = 0
        self.prompts = 0
        self.commands = 0

    def fail(self, path, message):
        self.failures.append(f"{Path(path).relative_to(self.root)}: {message}")

    def read(self, path, keys, sections, named=True):
        """Read one definition file and check its fields. None on a failure."""
        self.files += 1
        try:
            meta, found = self.builder.read_definition(path)
        except self.builder.Problem as error:
            self.failures.append(str(error))
            return None
        for key in keys:
            if not meta.get(key):
                self.fail(path, f"missing `{key}:` in the --- block")
        for section in sections:
            if not found.get(section):
                self.fail(path, f"missing or empty section `## {section.capitalize()}`")
        name = meta.get("name", "")
        if named and name != path.stem:
            self.fail(path, f"`name: {name}` must equal the file name `{path.stem}`")
        if named and not NAME.match(path.stem):
            self.fail(path, "the file name uses lower-case words joined by hyphens")
        return meta, found

    def check_style(self, path, named=True):
        result = self.read(path, STYLE_KEYS, ("look", "light"), named)
        if result is None:
            return
        meta, sections = result
        if meta.get("ratio") and not self.builder.RATIO.match(meta["ratio"]):
            self.fail(path, f'`ratio: {meta["ratio"]}` must look like 4:5 or 16:9')
        for phrase in self.builder.STYLE_PHRASES:
            if meta.get(phrase, "").endswith("."):
                self.fail(path, f"`{phrase}:` is a phrase inside a sentence, so no full stop")
        if LETTER_CASE.search(meta.get("lettering", "")):
            self.fail(path, "`lettering:` must not ask for capitals. The content decides the letter case")
        for section in STYLE_SENTENCES:
            if sections.get(section) and not sections[section].endswith("."):
                self.fail(path, f"`## {section.capitalize()}` must end with a full stop")

    def check_layout(self, path, types, named=True):
        result = self.read(path, LAYOUT_KEYS, ("composition",), named)
        if result is None:
            return
        meta, _ = result
        if named and meta.get("type") != path.parent.name:
            self.fail(path, f"`type:` must equal the folder name `{path.parent.name}`")
        if meta.get("type") not in types:
            self.fail(path, f'`type: {meta.get("type")}` is not a file in types/')
            return
        groups = int(types[meta["type"]]["groups"])
        positions = [part for part in meta.get("positions", "").split("|") if part.strip()]
        if groups > 1 and len(positions) != groups:
            self.fail(path, f"`positions:` needs {groups} entries separated by |")
        if meta.get("order", "low-first") not in ("low-first", "high-first"):
            self.fail(path, "`order:` is low-first or high-first")

    def check_type(self, path, named=True):
        result = self.read(path, TYPE_KEYS, ("use when", "content"), named)
        if result is None:
            return None
        meta, sections = result
        if "point" not in sections and "group" not in sections:
            self.fail(path, "needs a `## Point` or a `## Group` line")
        if meta.get("groups", "1") != "1" and "group" not in sections:
            self.fail(path, "a type with more than one group needs a `## Group` line")
        try:
            low, high = self.builder.point_range(meta)
            if not 1 <= low <= high:
                raise ValueError
            int(meta["groups"])
        except (ValueError, KeyError):
            self.fail(path, "`points:` looks like 3-7 and `groups:` is a number")
            return None
        return meta

    def check_definitions(self):
        types = {}
        for path in sorted((self.skill / "types").glob("*.md")):
            meta = self.check_type(path)
            if meta:
                types[path.stem] = meta
        if not types:
            self.failures.append("skills/infographic/types: no type file passed")
        for name, meta in types.items():
            folder = self.skill / "layouts" / name
            if not (folder / f"{meta['default_layout']}.md").is_file():
                self.fail(folder, f'the default layout "{meta["default_layout"]}" has no file')
            for path in sorted(folder.glob("*.md")):
                self.check_layout(path, types)
            if not (self.skill / "examples" / f"{name}.json").is_file():
                self.fail(self.skill / "examples", f"missing {name}.json, the example of the type")
        for folder in sorted((self.skill / "layouts").iterdir()):
            if folder.is_dir() and folder.name not in types:
                self.fail(folder, "this folder has no type file in types/")
        for path in sorted((self.skill / "styles").glob("*.md")):
            self.check_style(path)
        templates = self.root / "templates"
        self.check_style(templates / "style.md", named=False)
        self.check_layout(templates / "layout.md", types, named=False)
        self.check_type(templates / "type.md", named=False)
        return types

    def check_defaults(self):
        path = self.skill / "defaults.json"
        defaults = json.loads(path.read_text(encoding="utf-8"))
        style = self.skill / "styles" / f"{defaults.get('style')}.md"
        if not style.is_file():
            self.fail(path, f'the default style "{defaults.get("style")}" has no file')
        if defaults.get("theme") != "light":
            self.fail(path, "the default theme is light, which every style must have")

    def check_builds(self, types):
        """Build every type with every layout, style and theme it allows."""
        builder = self.builder
        styles = builder.available(self.skill / "styles")
        for name in types:
            example = self.skill / "examples" / f"{name}.json"
            if not example.is_file():
                continue
            content = json.loads(example.read_text(encoding="utf-8"))
            wanted = [content["title"]]
            for group in content.get("groups") or [{"points": content.get("points", [])}]:
                wanted.append(group.get("name", ""))
                for point in group["points"]:
                    wanted.append(point if isinstance(point, str) else point["title"])
            for layout in builder.available(self.skill / "layouts" / name):
                for style in styles:
                    sections = builder.read_definition(self.skill / "styles" / f"{style}.md")[1]
                    for theme in builder.THEMES:
                        if theme not in sections:
                            continue
                        combo = f"{name} + {layout} + {style} + {theme}"
                        try:
                            prompt = builder.build(
                                content, layout, style, theme, root=self.skill
                            )
                        except (builder.Problem, KeyError, ValueError) as error:
                            self.failures.append(f"{combo}: {error}")
                            continue
                        self.prompts += 1
                        leftover = LEFTOVER.search(prompt)
                        if leftover:
                            self.failures.append(f"{combo}: `{leftover.group(0)}` left in the prompt")
                        for text in wanted:
                            if text and text not in prompt:
                                self.failures.append(f'{combo}: "{text}" is missing from the prompt')

    def check_skill_header(self, types):
        path = self.skill / "SKILL.md"
        meta, _ = self.builder.read_definition(path)
        if meta.get("name") != SKILL_NAME:
            self.fail(path, f"`name:` must be {SKILL_NAME}, the folder name")
        description = meta.get("description", "")
        if not description or len(description) > MAX_DESCRIPTION:
            self.fail(path, f"`description:` must hold 1 to {MAX_DESCRIPTION} characters")
        for name in types:
            if not re.search(rf"(?<![a-z]){re.escape(name)}(?![a-z])", description.lower()):
                self.fail(path, f"`description:` must name the type `{name}`, or no agent loads the skill for it")

    def check_blocked_words(self):
        """No company, publication, studio, designer, product or typeface names."""
        listing = self.root / "scripts" / "blocked-words.txt"
        words = [
            line.strip().lower()
            for line in listing.read_text(encoding="utf-8").splitlines()
            if line.strip() and not line.startswith("#")
        ]
        for path in sorted(self.root.rglob("*")):
            if ".git" in path.parts or path == listing or not path.is_file():
                continue
            if path.suffix not in TEXT_SUFFIXES:
                continue
            text = path.read_text(encoding="utf-8").lower()
            for word in words:
                if re.search(rf"(?<![a-z]){re.escape(word)}(?![a-z])", text):
                    self.fail(path, f'"{word}" is a blocked word. Describe the look instead')

    def check_yaml_safety(self):
        """GitHub and skill installers read each --- block as YAML. Keep it valid."""
        for path in sorted(self.root.rglob("*.md")):
            if ".git" in path.parts:
                continue
            text = path.read_text(encoding="utf-8")
            if not text.startswith("---\n"):
                continue
            for line in text[4:].partition("\n---\n")[0].splitlines():
                key, colon, value = line.partition(":")
                value = value.strip()
                if not colon or not value:
                    continue
                if len(value) >= 2 and value[0] == value[-1] == '"':
                    if '"' in value[1:-1] or "\\" in value:
                        self.fail(path, f"`{key}:` is in double quotes, so it must hold no double quote and no backslash")
                elif UNSAFE_YAML.search(value) or value[0] in "[]{}>|*&!%@`'\"#,?-":
                    self.fail(path, f"`{key}:` breaks a YAML reader. Reword the value so no colon is followed by a space")
                elif YAML_NUMBER.fullmatch(value):
                    self.fail(path, f'`{key}: {value}` reads as a number in YAML. Write it as "{value}"')

    def check_gallery(self):
        """Every gallery picture exists, is shown, and its command builds."""
        readme_path = self.root / "README.md"
        section = readme_path.read_text(encoding="utf-8").partition("\n## Gallery\n")[2]
        section = section.partition("\n## ")[0]
        shown = set(GALLERY_PICTURE.findall(section))
        for source in sorted(shown):
            if not (self.root / source).is_file():
                self.fail(readme_path, f"the gallery shows `{source}`, which is not a file")
        folder = self.root / "examples"
        for path in sorted(folder.iterdir()) if folder.is_dir() else []:
            if f"examples/{path.name}" not in shown:
                self.fail(path, "this picture is not shown in the README gallery")
        if len(GALLERY_REQUEST.findall(section)) != len(shown):
            self.fail(readme_path, "every gallery picture needs one request line above its command comment")
        for command in GALLERY_COMMAND.findall(section):
            arguments = shlex.split(command)
            arguments[0] = str(self.skill / arguments[0])
            out, err = io.StringIO(), io.StringIO()
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                code = self.builder.main(arguments)
            if code != 0:
                self.fail(readme_path, f"gallery command `{command}` does not build: {err.getvalue().strip()}")
            else:
                self.commands += 1

    def check_copies(self, write):
        """The catalog and the README sample are copies. Keep them equal."""
        catalog_path = self.skill / "CATALOG.md"
        catalog = self.builder.catalog(self.skill)
        example = json.loads((self.skill / "examples" / "levels.json").read_text(encoding="utf-8"))
        sample = "```text\n" + self.builder.build(example, root=self.skill) + "\n```\n"
        readme_path = self.root / "README.md"
        readme = readme_path.read_text(encoding="utf-8")
        if not SAMPLE.search(readme):
            self.fail(readme_path, "the sample markers are missing")
            return
        new_readme = SAMPLE.sub(lambda m: m.group(1) + sample + m.group(2), readme)
        if write:
            catalog_path.write_text(catalog, encoding="utf-8")
            readme_path.write_text(new_readme, encoding="utf-8")
            return
        hint = "run `python3 scripts/check.py --write`"
        if not catalog_path.is_file() or catalog_path.read_text(encoding="utf-8") != catalog:
            self.fail(catalog_path, f"out of date, {hint}")
        if new_readme != readme:
            self.fail(readme_path, f"the sample prompt is out of date, {hint}")


def main(argv=None):
    parser = argparse.ArgumentParser(description="Check the infographic skill.")
    parser.add_argument("--write", action="store_true", help="rewrite the catalog and the sample")
    parser.add_argument("root", nargs="?", default=Path(__file__).resolve().parent.parent)
    args = parser.parse_args(argv)
    check = Check(Path(args.root).resolve())
    types = check.check_definitions()
    check.check_defaults()
    check.check_skill_header(types)
    check.check_blocked_words()
    check.check_yaml_safety()
    if not check.failures:
        check.check_builds(types)
    if not check.failures:
        check.check_copies(args.write)
        check.check_gallery()
    if check.failures:
        print(f"FAIL: {len(check.failures)} problem(s)")
        for number, failure in enumerate(check.failures, 1):
            print(f"  {number}. {failure}")
        return 1
    print(
        f"OK: {check.files} definition files checked, {check.prompts} prompts built, "
        f"{check.commands} gallery commands built"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
