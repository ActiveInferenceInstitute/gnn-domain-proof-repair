"""Keep historical evidence and verify the preprint metadata at release."""

from pathlib import Path
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tomllib
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "vendor"), str(ROOT / "packages"), str(ROOT)]
from gnn_research import test_publication as previous


class PublicationTests(previous.PublicationTests):
    def test_unreleased_author_metadata(self):
        """Compare the historical reservation with the final DOI and byline."""
        r = json.loads((ROOT / "docs/manuscript/reservation.json").read_bytes())
        self.assertFalse(r["submitted"])
        self.assertEqual(r["file_count"], 0)
        self.assertEqual(
            r["title"], json.loads((ROOT / "evidence/pilot.json").read_bytes())["title"]
        )
        self.assertEqual(r["doi"], "10.5281/zenodo." + str(r["deposition_id"]))
        self.assertEqual(
            r["doi"], json.loads((ROOT / "publication.json").read_bytes())["doi"]
        )
        text = (ROOT / "docs/manuscript/config.yaml").read_text()
        for line in [
            "email: daniel@activeinference.institute",
            "orcid: 0000-0001-6232-9096",
            "release_status: published",
            "doi: " + r["doi"],
        ]:
            self.assertIn(line, text)
        self.assertNotIn("(reserved)", text)
        self.assertNotIn("doi_status:", text)

    def test_citation(self):
        project = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]
        x = json.loads((ROOT / "publication.json").read_bytes())
        self.assertEqual(project["version"], x["version"])
        for key in ["doi", "version", "title"]:
            self.assertIn(x[key], (ROOT / "CITATION.cff").read_text())
        self.assertEqual(
            (ROOT / "README.md").read_text().splitlines()[0], "# " + x["title"]
        )

    def test_sensitivity_bindings(self):
        data = json.loads((ROOT / "data/measurements.json").read_bytes())
        self.assertIn("exploratory/margins.json", data["exploratory_sources"])
        for k, v in data["exploratory_sources"].items():
            self.assertEqual(
                hashlib.sha256((ROOT / k).read_bytes()).hexdigest(), v["sha256"]
            )
            self.assertEqual(json.loads((ROOT / k).read_bytes()), v["data"])
        if (ROOT / "domain.json").exists():
            for k in ("primary", "second"):
                x = json.loads((ROOT / "exploratory" / (k + ".json")).read_bytes())
                old = json.loads(
                    (ROOT / "evidence" / ("public-" + k + ".json")).read_bytes()
                )
                self.assertEqual(x["labels"], old["labels"])
                self.assertTrue(x["exploratory"])
                self.assertFalse(x["smoke"])
                self.assertEqual(x["n"], 512)
                self.assertEqual(len(x["levels"]) * 2, len(x["cells"]))
                for i, name in ((0, "stress"), (len(x["levels"]) - 1, "restored")):
                    self.assertEqual(
                        x["cells"][i]["gain"], old["phases"][name]["summary"]["gain"]
                    )

    def test_component_bindings(self):
        for p, h in json.loads((ROOT / "publication.json").read_bytes())[
            "components"
        ].items():
            self.assertEqual(hashlib.sha256((ROOT / p).read_bytes()).hexdigest(), h, p)

    def test_manuscript_presentation_and_formal_inventory(self):
        manuscript = ROOT / "docs/manuscript"
        chapters = sorted(manuscript.glob("[0-9][0-9]_*.md"))
        self.assertEqual([p.name[:2] for p in chapters], [f"{n:02d}" for n in range(6)])
        plates = sorted(manuscript.glob("00[a-z]_plate.md"))
        self.assertEqual(len(plates), 4)
        text = "\n".join(p.read_text() for p in chapters + plates)
        registry = json.loads((manuscript / "figures/figure_registry.json").read_text())
        labels = {row["label"] for row in registry["figures"]}
        self.assertEqual(len(labels), 10)
        for label in labels:
            self.assertRegex(text, r"\[-?@" + re.escape(label) + r"\]")
            self.assertIn(f"{{#{label}", text)
        formal = re.findall(r"#((?:def|prop|thm|lem|ex|cor|rem|claim|ax):[\w-]+)", text)
        self.assertGreaterEqual(len(formal), 8)
        self.assertIn("def:paired-estimand", formal)
        self.assertIn("def:dependency-maintenance", formal)
        self.assertIn("prop:stale-mark-inert", formal)
        self.assertIn("prop:decision-boundaries", formal)
        for key in formal:
            self.assertRegex(text, r"@" + re.escape(key) + r"(?![\w:-])")
        equations = re.findall(r"\{#eq:([\w-]+)\}", text)
        self.assertGreaterEqual(len(equations), 12)
        for key in equations:
            self.assertRegex(text, r"@eq:" + re.escape(key) + r"(?![\w:-])")
        tables = re.findall(r"\{#(tbl:[\w-]+)\}", text)
        self.assertGreaterEqual(len(tables), 10)
        for key in tables:
            self.assertRegex(text, r"@" + re.escape(key) + r"(?![\w:-])")
        self.assertNotRegex(text, r"\b(?:Definition|Proposition|Theorem|Lemma|Corollary|Remark|Axiom|Claim|Example) \d+\b")
        self.assertRegex(text, r"::: \{#def:verified-prefix \.definition")
        self.assertRegex(text, r"::: \{#prop:stale-demotion \.proposition")

    def test_offline_receipt_pages(self):
        receipt = json.loads((ROOT / "paper/receipt.json").read_bytes())
        self.assertIsInstance(receipt.get("pages"), int)
        self.assertGreater(receipt["pages"], 0)
        pdf = ROOT / "paper/gnn-domain-proof-repair.pdf"
        pages = None
        if shutil.which("pdfinfo"):
            info = subprocess.check_output(["pdfinfo", str(pdf)], text=True)
            match = re.search(r"^Pages:\s+(\d+)", info, re.M)
            if match:
                pages = int(match.group(1))
        if pages is None:
            pages = len(re.findall(rb"/Type\s*/Page\b", pdf.read_bytes()))
        self.assertEqual(receipt["pages"], pages)

    def test_cover_and_figure_constraints(self):
        import struct

        figures = ROOT / "docs/manuscript/figures"
        for path in sorted(figures.glob("*.png")):
            header = path.read_bytes()[:24]
            self.assertEqual(header[:8], b"\x89PNG\r\n\x1a\n")
            width, height = struct.unpack(">II", header[16:24])
            self.assertGreaterEqual(width, 1800, path.name)
            self.assertGreater(height, 600, path.name)
        cover = json.loads((ROOT / "publication.json").read_bytes())["alt"]
        config = (ROOT / "docs/manuscript/config.yaml").read_text()
        self.assertIn(cover, config.replace("'", ""))
        self.assertIn("Graphical abstract", cover)
        self.assertIn("512", cover)
        self.assertIn("SE", cover)
        self.assertIn("no real-library validation", cover)


if __name__ == "__main__":
    unittest.main()
