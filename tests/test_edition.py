"""Repository-specific edition checks layered on the shared manuscript tests."""

from pathlib import Path
import json
import math
import re
import sys
import unittest

base = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(base / "vendor"), str(base)]
from gnn_research import test_edition as previous
from gnn_research.publication import comparison

PAPER = base / "docs/manuscript"


class ManuscriptTests(previous.ManuscriptTests):
    def test_publication_inputs(self) -> None:
        pilot = json.loads((base / "evidence/pilot.json").read_text())
        rows = json.loads((PAPER / "figures/figure_registry.json").read_text())["figures"]
        registry = {row["label"]: row for row in rows}
        self.assertEqual(
            sorted(registry),
            sorted(
                [
                    "fig:panel1",
                    "fig:panel2",
                    "fig:panel3",
                    "fig:panel4",
                    "fig:panel5",
                    "fig:panel6",
                    "fig:panel7",
                    "fig:paired",
                    "fig:design",
                    "fig:sensitivity",
                ]
            ),
        )
        self.assertEqual(len(pilot["panels"]), 4)
        body = "\n".join(path.read_text() for path in sorted(PAPER.glob("0*.md")))
        for i, panel in enumerate(pilot["panels"], 1):
            row = registry[f"fig:panel{i}"]
            plate = (PAPER / f"00{chr(96 + i)}_plate.md").read_text()
            self.assertEqual(row["filename"], f"panel-{i}.png")
            self.assertEqual(len(panel["labels"]), len(panel["values"]))
            self.assertTrue(all(math.isfinite(n) for n in panel["values"]))
            for field in (row["label"], row["caption"], row["metadata"]["alt_text"]):
                self.assertIn(field, plate)
            self.assertGreater((PAPER / "figures" / row["filename"]).stat().st_size, 3000)

        extra = json.loads((base / "evidence/robustness.json").read_text())
        self.assertEqual(extra["panel"]["values"], [2, 2, 0, 0, 0, 0, 0, 0])
        extension = json.loads((base / "evidence/extension.json").read_text())
        self.assertEqual(len(extension["plot"]["labels"]), len(extension["plot"]["values"]))
        held = comparison(json.loads((base / "evidence/generative.json").read_bytes()))
        self.assertEqual(len(held["labels"]), len(held["values"]))
        for label, filename in (
            ("fig:panel5", "panel-5.png"),
            ("fig:panel6", "panel-6.png"),
            ("fig:panel7", "panel-7.png"),
            ("fig:paired", "paired.png"),
            ("fig:design", "figure-design.png"),
            ("fig:sensitivity", "figure-sensitivity.png"),
        ):
            row = registry[label]
            self.assertEqual(row["filename"], filename)
            self.assertGreater((PAPER / "figures" / filename).stat().st_size, 3000)
            for field in (row["caption"], row["metadata"]["alt_text"]):
                self.assertIn(field, body)
            self.assertRegex(body, r"\[-?@" + re.escape(label) + r"\]")
        for row in rows:
            for field in (row["label"], row["caption"], row["metadata"]["alt_text"]):
                self.assertTrue(field.strip())
            self.assertEqual(row["generated_by"], "scripts/illustrate.py")
            self.assertIn(f"figures/{row['filename']}", body)
        self.assertTrue((PAPER / "figures/cover.png").is_file())

    def test_followup_evidence_and_exhibit(self) -> None:
        extra = json.loads((base / "evidence/robustness.json").read_text())
        for key in ("question", "finding", "limitation"):
            self.assertGreater(len(extra[key].strip()), 12)
        registry = json.loads((base / "data/measurements.json").read_text())
        self.assertEqual(registry["inputs"]["evidence/robustness.json"]["data"], extra)
        self.assertEqual((PAPER / "03_results.md").read_text().count("#fig:panel5"), 1)
        self.assertTrue((base / "scripts/robustness.py").is_file())
        self.assertEqual(
            len(json.loads((base / "scripts/edition.json").read_text())["interpretation"]),
            4,
        )
        figures = json.loads((PAPER / "figures/figure_registry.json").read_text())["figures"]
        self.assertEqual(len(figures), 10)


if __name__ == "__main__":
    unittest.main()
