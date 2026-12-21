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

    def test_editable_menu_and_no_overwrite(self):
        result = self.run_cli("proof", MENU, COPY, self.output)
        self.assertEqual(result["contrast_below_4_5"], [])
        original = json.loads(COPY.read_text(encoding="utf-8"))
        lines = ET.parse(self.output).findall("{http://www.w3.org/2000/svg}text")
        self.assertEqual([line.text for line in lines], original)
        self.output.write_bytes(b"keep")
        self.run_cli("proof", MENU, COPY, self.output, reject=True)
        self.assertEqual(self.output.read_bytes(), b"keep")

    def test_breaks_escaping_and_low_contrast(self):
        menu = json.loads(MENU.read_text(encoding="utf-8"))
        menu["layers"] = menu["layers"][:2]
        menu["layers"][0].update(text=" A & <B> ", color="#F6F1E7")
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
