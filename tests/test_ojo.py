"""Run from the skill folder with python3 tests/test_ojo.py."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
CLI = ROOT / "scripts/ojo.py"
MENU = ROOT / "examples/menu.json"
COPY = ROOT / "examples/copy.json"
REGIONS = ROOT / "examples/regions.json"


class LayoutTest(unittest.TestCase):
    def setUp(self):
        space = tempfile.TemporaryDirectory()
        self.addCleanup(space.cleanup)
        self.path = Path(space.name)
        self.output = self.path / "样稿.svg"

    def run_cli(self, *args, reject=False):
        run = subprocess.run([sys.executable, str(CLI), *map(str, args)], cwd=self.path,
                             capture_output=True, text=True, encoding="utf-8")
        if reject:
            self.assertNotEqual(run.returncode, 0)
            self.assertNotIn("Traceback", run.stderr)
        else:
            self.assertEqual(run.returncode, 0, run.stderr)
            return json.loads(run.stdout)

    def test_row_breakpoint(self):
        args = "row --left 16 --right 16 --reserved 64 --gap 12 --size 18 --text 燕麦冰拿铁 --width".split()
        row = self.run_cli(*args, 328)
        self.assertEqual([row["inner"], row["available"], row["estimated"]], [296, 220, 90])
        self.assertEqual(row["min_width"], 198)
        self.assertTrue(self.run_cli(*args, 198)["fits_estimate"])
        self.assertFalse(self.run_cli(*args, 197)["fits_estimate"])

    def test_grid(self):
        args = "grid --width 1080 --left 72 --right 72 --columns 6 --gap 24 --span".split()
        self.assertEqual(self.run_cli(*args, 3), {"column": 136, "span": 456, "total": 1080})
        self.run_cli(*args, 7, reject=True)
        self.run_cli(*args, 2, "--width", "100%", reject=True)

    def test_prior_backgrounds_and_near_matches(self):
        for base in ("#F6F1E6", "#F5F1E8", "#fbf7eb", "#faf7ef", "#fbf4e9"):
            with self.subTest(base=base):
                result = self.run_cli("palette", "--base", base, "--ink", "#182f26",
                                      "--previous", "#FbF7Eb", "--previous", "#303132")
                self.assertTrue(result["warm_light"])
                self.assertEqual(result["near_previous"], ["#FbF7Eb"])
                self.assertEqual(result["base"], base)

    def test_supplied_warm_background_survives_export(self):
        menu = json.loads(MENU.read_text(encoding="utf-8"))
        menu["background"] = "#F6F1E6"
        (self.path / "brand.json").write_text(json.dumps(menu))
        self.run_cli("proof", "brand.json", COPY, self.output)
        background = ET.parse(self.output).find("{http://www.w3.org/2000/svg}rect")
        self.assertEqual(background.get("fill"), menu["background"])

    def test_near_matches_include_other_hues(self):
        result = self.run_cli("palette", "--base", "#082630", "--ink", "#ffffff",
                              "--previous", "#092933", "--previous", "#fbf7eb")
        self.assertEqual(result["near_previous"], ["#092933"])
        self.assertFalse(result["warm_light"])
        self.assertFalse(result["below_4_5"])

    def test_contrast_and_neutral_exceptions(self):
        for base in ("#FFFFFF", "#e6e6e6", "#D2EBFE", "#FFD700", "#AE0510"):
            self.assertFalse(self.run_cli("palette", "--base", base, "--ink", "#222222")["warm_light"])
        result = self.run_cli("palette", "--base", "#000000", "--ink", "#FFFFFF")
        self.assertEqual(result["contrast"], 21)
        self.assertEqual(result["near_previous"], [])
        self.assertTrue(self.run_cli("palette", "--base", "#FFFFFF", "--ink", "#777777")["below_4_5"])
        self.run_cli("palette", "--base", "#FFFFFF", "--ink", "#FFFFFF", "--previous", "red", reject=True)

    def test_editable_menu_and_no_overwrite(self):
        result = self.run_cli("proof", MENU, COPY, self.output)
        self.assertEqual(result["contrast_below_4_5"], [])
        self.assertEqual(result["regions_checked"], 0)
        self.assertTrue(result["needs_group_review"])
        original = json.loads(COPY.read_text(encoding="utf-8"))
        lines = ET.parse(self.output).findall("{http://www.w3.org/2000/svg}text")
        self.assertEqual([line.text for line in lines], original)
        self.output.write_bytes(b"keep")
        self.run_cli("proof", MENU, COPY, self.output, reject=True)
        self.assertEqual(self.output.read_bytes(), b"keep")

    def test_grouped_description_wrap_keeps_source_indices(self):
        menu = json.loads(MENU.read_text(encoding="utf-8"))
        description = menu["layers"][5]
        menu["layers"][5:6] = [
            {**description, "text": "双份浓缩，"},
            {**description, "text": "鲜奶与冰。", "y": 426},
        ]
        (self.path / "wrap.json").write_text(json.dumps(menu))
        result = self.run_cli("proof", "wrap.json", COPY, self.output, "--regions", REGIONS)
        self.assertEqual(result["regions_checked"], 4)
        self.assertFalse(result["needs_group_review"])
        texts = ET.parse(self.output).findall("{http://www.w3.org/2000/svg}text")
        self.assertEqual([line.text for line in texts[5:7]], ["双份浓缩，", "鲜奶与冰。"])

    def test_content_swapped_by_position_only(self):
        for field, left, right, args in (
            ("prices without regions", 4, 8, ()),
            ("prices", 4, 8, ("--regions", REGIONS)),
            ("product names", 3, 7, ("--regions", REGIONS)),
            ("descriptions", 5, 9, ("--regions", REGIONS)),
        ):
            with self.subTest(field=field):
                menu = json.loads(MENU.read_text(encoding="utf-8"))
                a, b = menu["layers"][left], menu["layers"][right]
                a["y"], b["y"] = b["y"], a["y"]
                (self.path / "swap.json").write_text(json.dumps(menu))
                self.run_cli("proof", "swap.json", COPY, self.output, *args, reject=True)
                self.assertFalse(self.output.exists())

    def test_shared_region_still_needs_review(self):
        combined = [{"items": list(range(1, 13)), "box": [0, 0, 1200, 900]}]
        (self.path / "one.json").write_text(json.dumps(combined))
        result = self.run_cli("proof", MENU, COPY, self.output, "--regions", "one.json")
        self.assertEqual(result["regions_checked"], 1)
        self.assertTrue(result["needs_group_review"])

    def test_reject_split_amount_or_changed_source_boundary(self):
        menu = json.loads(MENU.read_text(encoding="utf-8"))
        menu["layers"] = menu["layers"][:2]
        for source, first, second in (
            (["¥28"], "¥2", "8"),
            (["原价 ￥1,299.90 / 人"], "原价 ￥1,299.90", " / 人"),
            (["168 元一位"], "168 元", "一位"),
            (["¥2", "80杯"], "¥28", "0杯"),
        ):
            with self.subTest(source=source):
                menu["layers"][0]["text"] = first
                menu["layers"][1]["text"] = second
                (self.path / "split.json").write_text(json.dumps(menu))
                (self.path / "copy.json").write_text(json.dumps(source))
                self.run_cli("proof", "split.json", "copy.json", self.output, reject=True)
                self.assertFalse(self.output.exists())

    def test_reject_invalid_regions(self):
        regions = json.loads(REGIONS.read_text(encoding="utf-8"))
        for field, value in (("items", [1]), ("items", [1, 2, 3]), ("items", [True, 2]),
                             ("box", [0, 0, 1200, 190]), ("box", [0, 0, 1201, 180])):
            with self.subTest(field=field, value=value):
                invalid = [{**regions[0], field: value}, *regions[1:]]
                (self.path / "regions.json").write_text(json.dumps(invalid))
                self.run_cli("proof", MENU, COPY, self.output, "--regions", "regions.json", reject=True)
                self.assertFalse(self.output.exists())

    def test_breaks_escaping_and_low_contrast(self):
        menu = json.loads(MENU.read_text(encoding="utf-8"))
        menu["layers"] = menu["layers"][:2]
        menu["layers"][0].update(text=" A & <B> ", color="#EEEEEE")
        menu["layers"][1].update(text="¥32")
        (self.path / "lines.json").write_text(json.dumps(menu))
        (self.path / "copy.json").write_text(json.dumps([" A & <B> ¥32"]))
        result = self.run_cli("proof", "lines.json", "copy.json", self.output)
        self.assertEqual(result["contrast_below_4_5"], [1])
        self.assertEqual("".join(ET.parse(self.output).getroot().itertext()), " A & <B> ¥32")

    def test_rejection_leaves_no_file(self):
        data = json.loads(MENU.read_text(encoding="utf-8"))
        layers = data["layers"]
        changes = {
            "price": {"layers": [{**layer, "text": "¥29"} if layer["text"] == "¥28" else layer
                                 for layer in layers]},
            "avoid": {"avoid": [[75, 65, 100, 100]]},
            "bounds": {"height": 400},
            "collision": {"layers": [{**layers[0], "y": 245}, *layers[1:]]},
            "width": {"layers": [{**layers[0], "w": 30}, *layers[1:]]},
            "color": {"layers": [{**layers[0], "color": data["background"]}, *layers[1:]]},
            "number": {"width": True},
            "limit": {"layers": layers * 3},
        }
        cases = {k: json.dumps({**data, **v}) for k, v in changes.items()}
        cases["duplicate"] = '{"layers":[],' + json.dumps(data)[1:]
        for name, raw in cases.items():
            with self.subTest(name=name):
                (self.path / "bad.json").write_text(raw)
                self.run_cli("proof", "bad.json", COPY, self.output, reject=True)
                self.assertFalse(self.output.exists())


if __name__ == "__main__":
    unittest.main()
