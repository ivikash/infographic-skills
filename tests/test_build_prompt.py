#!/usr/bin/env python3
"""Tests of the prompt builder and of the repository check.

  python3 -m unittest discover -s tests -v

The builder tests read the real type, layout and style files. The check tests
copy the repository to a temporary folder, break one thing in the copy, and
expect the check to fail and to name the broken file.
"""

import contextlib
import importlib.util
import io
import json
import shutil
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "skills" / "infographic"


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


builder = load("build_prompt", SKILL / "scripts" / "build_prompt.py")
check = load("check", ROOT / "scripts" / "check.py")


def example(name):
    return json.loads((SKILL / "examples" / f"{name}.json").read_text(encoding="utf-8"))


THREE = {"type": "levels", "title": "Three stages", "points": ["Crawl", "Walk", "Run"]}


class BuildLevels(unittest.TestCase):
    def test_default_is_light_clean_editorial_pyramid(self):
        prompt = builder.build(example("levels"))
        self.assertIn('titled "THE 5 LEVELS OF AI"', prompt)
        self.assertIn("5-tier pyramid", prompt)
        self.assertIn("Warm off-white paper background", prompt)
        self.assertIn("4:5 vertical aspect ratio.", prompt)

    def test_every_point_is_in_the_prompt(self):
        content = example("levels")
        prompt = builder.build(content)
        for point in content["points"]:
            self.assertIn(point["title"], prompt)
            self.assertIn(point["text"], prompt)

    def test_pyramid_lists_the_highest_level_first(self):
        prompt = builder.build(example("levels"))
        self.assertLess(prompt.index("- Level 5:"), prompt.index("- Level 1:"))

    def test_staircase_lists_the_lowest_level_first(self):
        prompt = builder.build(example("levels"), layout="staircase")
        self.assertLess(prompt.index("- Level 1:"), prompt.index("- Level 5:"))

    def test_points_may_be_plain_strings(self):
        prompt = builder.build(THREE)
        self.assertIn("- Level 2: Walk\n", prompt)
        self.assertIn("3-tier pyramid", prompt)

    def test_style_phrases_reach_the_layout(self):
        prompt = builder.build(THREE, layout="winding-path", style="sketchnote")
        self.assertIn("connects three stations with hand-drawn arrows", prompt)
        self.assertIn("a simple hand-drawn doodle", prompt)

    def test_optional_lines_appear_only_with_a_value(self):
        plain = builder.build(THREE)
        self.assertNotIn("subtitle", plain)
        self.assertNotIn("Summary banner", plain)
        full = builder.build(dict(THREE, subtitle="From zero to one", takeaway="Start small."))
        self.assertIn('subtitle under the title: "From zero to one".', full)
        self.assertIn('Summary banner across the bottom: "Start small."', full)

    def test_braces_in_the_content_stay_as_written(self):
        prompt = builder.build(dict(THREE, title="Use {fill} and [[this]]"))
        self.assertIn('titled "Use {fill} and [[this]]"', prompt)


class BuildStepsAndList(unittest.TestCase):
    def test_steps_are_numbered_first_to_last(self):
        prompt = builder.build(example("steps"))
        self.assertIn("Stack six cards", prompt)
        self.assertIn("- Step 1: Define the Task (a minimalist vector icon of a target):", prompt)
        self.assertLess(prompt.index("- Step 1:"), prompt.index("- Step 6:"))
        self.assertNotIn("Level", prompt)

    def test_every_steps_layout_keeps_the_order(self):
        for layout in builder.available(SKILL / "layouts" / "steps"):
            prompt = builder.build(example("steps"), layout=layout)
            self.assertLess(prompt.index("- Step 1:"), prompt.index("- Step 6:"), layout)

    def test_a_list_has_no_numbers_and_takes_nine_points(self):
        content = example("list")
        prompt = builder.build(content)
        self.assertIn("Arrange nine equal cards", prompt)
        self.assertIn("- Process: The steps of a workflow or a how-to, in order.", prompt)
        for word in ("Level 1", "Step 1"):
            self.assertNotIn(word, prompt)
        content["points"].append("One too many")
        with self.assertRaises(builder.Problem) as caught:
            builder.build(content)
        self.assertIn("3 to 9 points", str(caught.exception))

    def test_every_type_has_an_example_that_builds_with_every_layout(self):
        for kind in builder.available(SKILL / "types"):
            for layout in builder.available(SKILL / "layouts" / kind):
                self.assertIn("Style:", builder.build(example(kind), layout=layout), f"{kind} {layout}")


class BuildVersus(unittest.TestCase):
    def test_default_is_side_by_side_with_both_groups(self):
        prompt = builder.build(example("versus"))
        self.assertIn("two equal halves", prompt)
        self.assertIn('- Left side (labeled "AI SKILLS"): Draw a simple toolbox', prompt)
        self.assertIn('- Right side (labeled "AI AGENTS"):', prompt)
        self.assertIn('"Does ONE job well", "Follows strict rules"', prompt)

    def test_layout_decides_the_positions(self):
        prompt = builder.build(example("versus"), layout="iceberg")
        self.assertIn('- Above the waterline (labeled "AI SKILLS")', prompt)
        self.assertIn('- Below the waterline (labeled "AI AGENTS")', prompt)

    def test_bridge_labels_the_arrow_only_when_given(self):
        content = example("versus")
        self.assertIn('labeled "Adding memory, planning and loops"',
                      builder.build(content, layout="before-after"))
        del content["bridge"]
        without = builder.build(content, layout="before-after")
        self.assertIn("to the right stage. Each stage", without)

    def test_a_group_without_a_visual_has_no_draw_sentence(self):
        content = example("versus")
        del content["groups"][0]["visual"]
        prompt = builder.build(content)
        self.assertIn('- Left side (labeled "AI SKILLS"): Labels:', prompt)


class Choices(unittest.TestCase):
    def test_dark_theme_changes_only_the_palette(self):
        light = builder.build(THREE, style="developer-schematic")
        dark = builder.build(THREE, style="developer-schematic", theme="dark")
        self.assertIn("#F6F8FA", light)
        self.assertIn("#0D1117", dark)
        self.assertEqual(light.splitlines()[:5], dark.splitlines()[:5])

    def test_ratio_words(self):
        for ratio, word in (("1:1", "square"), ("16:9", "widescreen"), ("9:16", "vertical")):
            self.assertIn(f"{ratio} {word} aspect ratio.", builder.build(THREE, ratio=ratio))

    def test_the_style_names_the_ratio_when_nothing_else_does(self):
        self.assertIn("16:9 widescreen", builder.build(THREE, style="blueprint"))
        self.assertIn("1:1 square", builder.build(THREE, style="isometric"))

    def test_content_keys_choose_and_arguments_win(self):
        content = dict(THREE, layout="staircase", style="sketchnote", theme="dark", ratio="16:9")
        chosen = builder.build(content)
        self.assertIn("staircase of three steps", chosen)
        self.assertIn("Black dot-grid notebook page", chosen)
        self.assertIn("16:9 widescreen", chosen)
        overridden = builder.build(content, layout="pyramid", style="blueprint", theme="light")
        self.assertIn("3-tier pyramid", overridden)
        self.assertIn("White drafting paper", overridden)

    def test_every_style_builds_in_light_and_the_default_exists(self):
        defaults = json.loads((SKILL / "defaults.json").read_text(encoding="utf-8"))
        styles = builder.available(SKILL / "styles")
        self.assertIn(defaults["style"], styles)
        self.assertEqual(defaults["theme"], "light")
        for style in styles:
            self.assertIn("Style:", builder.build(THREE, style=style))


class Problems(unittest.TestCase):
    def problem(self, content, **choices):
        with self.assertRaises(builder.Problem) as caught:
            builder.build(content, **choices)
        return str(caught.exception)

    def test_unknown_names_list_what_exists(self):
        self.assertIn("Available: academic-editorial", self.problem(THREE, style="nope"))
        self.assertIn("Available: pyramid", self.problem(THREE, layout="iceberg"))
        self.assertIn("Available: levels, list, steps, versus", self.problem(dict(THREE, type="timeline")))

    def test_content_limits(self):
        self.assertIn("3 to 7 points", self.problem(dict(THREE, points=["a", "b"])))
        self.assertIn("3 to 7 points", self.problem(dict(THREE, points=list("abcdefgh"))))
        self.assertIn('needs a "title"', self.problem({"type": "levels", "points": ["a", "b", "c"]}))
        self.assertIn('needs a "type"', self.problem({"title": "T", "points": ["a", "b", "c"]}))
        self.assertIn('every point needs a "title"', self.problem(dict(THREE, points=["a", {}, "c"])))

    def test_versus_needs_two_named_groups(self):
        one = {"type": "versus", "title": "A vs B", "groups": [{"name": "A", "points": ["x", "y"]}]}
        self.assertIn('"groups" with 2 entries', self.problem(one))
        unnamed = {"type": "versus", "title": "A vs B",
                   "groups": [{"points": ["x", "y"]}, {"name": "B", "points": ["x", "y"]}]}
        self.assertIn('group 1 needs a "name"', self.problem(unnamed))

    def test_bad_theme_and_ratio(self):
        self.assertIn('"light" or "dark"', self.problem(THREE, theme="sepia"))
        self.assertIn('"4:5" or "16:9"', self.problem(THREE, ratio="wide"))


class CommandLine(unittest.TestCase):
    def run_main(self, *argv):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = builder.main(list(argv))
        return code, out.getvalue(), err.getvalue()

    def test_a_content_file_prints_the_prompt(self):
        path = str(SKILL / "examples" / "levels.json")
        code, out, _ = self.run_main(path, "--style", "sketchnote")
        self.assertEqual(code, 0)
        self.assertEqual(out.rstrip("\n"), builder.build(example("levels"), style="sketchnote"))

    def test_a_problem_exits_2_and_says_what_to_fix(self):
        code, out, err = self.run_main(str(SKILL / "examples" / "levels.json"), "--style", "nope")
        self.assertEqual((code, out), (2, ""))
        self.assertIn('no style named "nope"', err)

    def test_list_prints_the_catalog_file(self):
        code, out, _ = self.run_main("--list")
        self.assertEqual(code, 0)
        self.assertEqual(out, (SKILL / "CATALOG.md").read_text(encoding="utf-8") + "\n")


class RepositoryCheck(unittest.TestCase):
    """Break one thing in a copy and expect the check to fail and name it."""

    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.copy = Path(self.folder.name) / "repo"
        shutil.copytree(ROOT, self.copy, ignore=shutil.ignore_patterns(".git", "__pycache__"))

    def tearDown(self):
        self.folder.cleanup()

    def run_check(self, *argv):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = check.main([*argv, str(self.copy)])
        return code, out.getvalue()

    def edit(self, relative, old, new):
        path = self.copy / relative
        text = path.read_text(encoding="utf-8")
        self.assertEqual(text.count(old), 1, f"{relative}: expected one `{old}`")
        path.write_text(text.replace(old, new), encoding="utf-8")

    def expect_failure(self, *needles):
        code, out = self.run_check()
        self.assertEqual(code, 1, out)
        for needle in needles:
            self.assertIn(needle, out)

    def test_the_repository_passes(self):
        code, out = self.run_check()
        self.assertEqual(code, 0, out)
        self.assertRegex(out, r"^OK: \d+ definition files checked, \d+ prompts built")

    def test_a_style_without_a_light_palette_fails(self):
        self.edit("skills/infographic/styles/blueprint.md", "## Light", "## Lite")
        self.expect_failure("styles/blueprint.md", "## Light")

    def test_an_unknown_placeholder_fails(self):
        self.edit("skills/infographic/layouts/levels/staircase.md", "{fill}", "{fil}")
        self.expect_failure("layouts/levels/staircase.md", "unknown placeholder {fil}")

    def test_an_unknown_placeholder_in_an_optional_block_fails(self):
        self.edit("skills/infographic/layouts/versus/before-after.md", "{bridge}", "{brige}")
        self.expect_failure("layouts/versus/before-after.md", "unknown placeholder {brige}")

    def test_a_blocked_word_fails(self):
        listing = (self.copy / "scripts" / "blocked-words.txt").read_text(encoding="utf-8")
        word = [line for line in listing.splitlines() if line and not line.startswith("#")][0]
        self.edit("skills/infographic/styles/swiss-poster.md",
                  "Strict modular grid", f"{word.title()} on a strict modular grid")
        self.expect_failure("styles/swiss-poster.md", "is a blocked word")

    def test_a_full_stop_in_a_style_phrase_fails(self):
        self.edit("skills/infographic/styles/flat-vector.md",
                  "icon: a flat vector icon", "icon: a flat vector icon.")
        self.expect_failure("styles/flat-vector.md", "no full stop")

    def test_lettering_that_asks_for_capitals_fails(self):
        self.edit("skills/infographic/styles/sketchnote.md",
                  "lettering: in bold marker lettering", "lettering: in bold marker capitals")
        self.expect_failure("styles/sketchnote.md", "must not ask for capitals")

    def test_a_name_that_differs_from_the_file_name_fails(self):
        self.edit("skills/infographic/styles/isometric.md", "name: isometric", "name: iso")
        self.expect_failure("styles/isometric.md", "must equal the file name")

    def test_a_versus_layout_without_positions_fails(self):
        self.edit("skills/infographic/layouts/versus/iceberg.md",
                  "positions: Above the waterline | Below the waterline\n", "")
        self.expect_failure("layouts/versus/iceberg.md", "positions")

    def test_a_new_style_from_the_template_needs_write_then_passes(self):
        template = (self.copy / "templates" / "style.md").read_text(encoding="utf-8")
        new = self.copy / "skills" / "infographic" / "styles" / "watercolor.md"
        new.write_text(template.replace("name: your-style-name", "name: watercolor"), encoding="utf-8")
        self.expect_failure("CATALOG.md", "out of date")
        self.assertEqual(self.run_check("--write")[0], 0)
        code, out = self.run_check()
        self.assertEqual(code, 0, out)
        catalog = (self.copy / "skills" / "infographic" / "CATALOG.md").read_text(encoding="utf-8")
        self.assertIn("`watercolor`", catalog)
        content = dict(THREE)
        self.assertIn("Style:", builder.build(content, style="watercolor", root=new.parent.parent))

    def test_a_type_missing_from_the_skill_description_fails(self):
        self.edit("skills/infographic/SKILL.md", "Steps (a how-to or process in order), ", "")
        self.expect_failure("SKILL.md", "must name the type `steps`")

    def test_the_gallery_has_a_picture_and_a_command_in_every_row(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        section = readme.partition("\n## Gallery\n")[2].partition("\n## ")[0]
        pictures = check.GALLERY_PICTURE.findall(section)
        commands = check.GALLERY_COMMAND.findall(section)
        self.assertGreater(len(pictures), 0)
        self.assertEqual(len(pictures), len(commands))
        self.assertEqual(len(pictures), len(set(pictures)))
        self.assertEqual(sorted(p.name for p in (ROOT / "examples").iterdir()),
                         sorted(Path(p).name for p in pictures))

    def test_a_gallery_picture_without_a_request_line_fails(self):
        self.edit("README.md", "<br>Make an infographic of the 5 levels of AI as a staircase.\n", "")
        self.expect_failure("README.md", "needs one request line")

    def test_a_gallery_picture_that_is_missing_fails(self):
        (self.copy / "examples" / "levels-staircase-clean-editorial-light.jpg").unlink()
        self.expect_failure("README.md", "which is not a file")

    def test_a_picture_that_the_gallery_does_not_show_fails(self):
        (self.copy / "examples" / "stray.jpg").write_bytes(b"x")
        self.expect_failure("examples/stray.jpg", "not shown in the README gallery")

    def test_a_gallery_command_that_does_not_build_fails(self):
        self.edit("README.md", "examples/versus.json --layout iceberg --style flat-vector -->",
                  "examples/versus.json --layout glacier --style flat-vector -->")
        self.expect_failure("README.md", "does not build", 'no versus layout named "glacier"')

    def test_a_description_that_breaks_yaml_fails(self):
        self.edit("skills/infographic/SKILL.md", "each with its own layouts. The types are Levels",
                  "each with its own layouts: Levels")
        self.expect_failure("SKILL.md", "breaks a YAML reader")

    def test_a_ratio_without_quotes_fails(self):
        self.edit("skills/infographic/styles/blueprint.md", 'ratio: "16:9"', "ratio: 16:9")
        self.expect_failure("styles/blueprint.md", "reads as a number in YAML")

    def test_a_stale_readme_sample_fails(self):
        self.edit("skills/infographic/styles/clean-editorial.md", "subtle drop shadows", "soft shadows")
        self.expect_failure("README.md", "sample prompt is out of date")


if __name__ == "__main__":
    unittest.main()
