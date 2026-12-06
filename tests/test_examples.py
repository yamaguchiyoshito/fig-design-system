"""Integration acceptance checks for the published pedagogical corpus.

The fixture manifest is the test inventory. These tests exercise complete inputs
through the CLI and verify that exports preserve claims, rather than comparing
an SVG or Markdown snapshot to a copy of the implementation's output.
"""

from __future__ import annotations

import html
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from figlib import load_figure, render_svg, render_table

SVG = "{http://www.w3.org/2000/svg}"


def cli(*arguments: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(ROOT / "scripts/fig.py"), *arguments],
        cwd=ROOT,
        capture_output=True,
        text=True,
        timeout=60,
    )


def markdown_rows(markdown: str, heading: str) -> dict[str, list[str]]:
    """Read the simple GFM relation tables used by these corpus examples."""
    section = markdown.split("## " + heading + "\n", 1)[1].split("\n## ", 1)[0]
    rows = {}
    for line in section.splitlines():
        if not line.startswith("| "):
            continue
        cells = re.split(r"(?<!\\)\|", line)[1:-1]
        cells = [html.unescape(re.sub(r"\\([\\|`*_\[\]])", r"\1", c.strip())) for c in cells]
        if cells[0] not in {"ID", "—"}:
            rows[cells[0]] = cells
    return rows


def compact(text: str) -> str:
    return re.sub(r"\s+", "", text)


class PublishedCorpusTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = json.loads((ROOT / "tests/fixtures/manifest.json").read_text(encoding="utf-8"))
        cls.cases = cls.manifest["cases"]
        cls.positive = {case["id"]: case for case in cls.cases if case["validation"] == "pass"}

    def test_manifest_covers_every_published_input_and_cli_outcome(self):
        discovered = {str(path.relative_to(ROOT)) for path in (ROOT / "examples").rglob("*.fig.*")
                      if path.suffix in {".json", ".yaml", ".yml"}}
        self.assertEqual(discovered, {case["input"] for case in self.positive.values()})
        self.assertEqual(len(self.cases), len({case["input"] for case in self.cases}))
        self.assertTrue(any(Path(case["input"]).suffix == ".yaml" for case in self.positive.values()))

        result = cli("validate", *[case["input"] for case in self.cases], "--json")
        self.assertEqual(result.returncode, 1, "The manifest contains intentionally invalid inputs.")
        report = json.loads(result.stdout)
        by_path = {str(Path(row["path"]).resolve()): row for row in report}
        self.assertEqual(len(by_path), len(self.cases))
        for case in self.cases:
            with self.subTest(case=case["id"]):
                row = by_path[str((ROOT / case["input"]).resolve())]
                self.assertEqual(row["valid"], case["validation"] == "pass", row["issues"])
                observed_codes = {issue["code"] for issue in row["issues"]}
                self.assertTrue(set(case.get("expected_codes", [])).issubset(observed_codes), row["issues"])

    def test_all_relationship_tables_preserve_nodes_edges_and_membership(self):
        for case in self.positive.values():
            with self.subTest(case=case["id"]):
                data = load_figure(ROOT / case["input"])
                table = render_table(data)
                nodes = markdown_rows(table, "要素")
                relations = markdown_rows(table, "関係")
                self.assertEqual(set(nodes), {item["id"] for item in data["nodes"]})
                self.assertEqual(set(relations), {item["id"] for item in data["relations"]})
                for node in data["nodes"]:
                    self.assertEqual(nodes[node["id"]][2], node["label"])
                    self.assertEqual(nodes[node["id"]][3], node.get("group", "—"))
                for edge in data["relations"]:
                    row = relations[edge["id"]]
                    self.assertEqual((row[1], row[3], row[4]),
                                     (edge["source"], edge["label"], edge["target"]))
                    ep = edge.get("epistemic", data["epistemic"])
                    for source_id in ep["sources"]:
                        self.assertIn(source_id, row[5])
                if data.get("groups"):
                    groups = markdown_rows(table, "領域")
                    self.assertEqual(set(groups), {group["id"] for group in data["groups"]})
                    for group in data["groups"]:
                        self.assertEqual(groups[group["id"]][1:], [group["label"], group.get("parent", "—")])
                self.assertIn(data["caption"], table)
                self.assertIn(data["takeaway"], table)

    def test_observation_nodes_do_not_upgrade_hypothesis_edge(self):
        case = self.positive["hypothesis-between-observations"]
        table = render_table(load_figure(ROOT / case["input"]))
        nodes = markdown_rows(table, "要素")
        for row in nodes.values():
            self.assertIn("根拠あり", row[4])
            self.assertIn("fictional-diary", row[4])
        hypothesis = markdown_rows(table, "関係")["unverified-explanation"][5]
        self.assertIn("仮説", hypothesis)
        self.assertIn("未確認", hypothesis)
        self.assertNotIn("根拠あり", hypothesis)
        self.assertNotIn("fictional-diary", hypothesis)

    @unittest.skipUnless(shutil.which("dot"), "Graphviz is required for the SVG integration check")
    def test_representative_svg_exports_keep_each_visible_claim_and_direction(self):
        # Cross-domain membership, item epistemic overrides, and a real decision
        # branch cover the principal composition risks in the published corpus.
        for identifier in ("knowledge-transfer", "hypothesis-between-observations", "reversibility-decision"):
            with self.subTest(case=identifier):
                data = load_figure(ROOT / self.positive[identifier]["input"])
                svg = ET.fromstring(render_svg(data))
                elements = {element.attrib["id"]: element for element in svg.iter() if "id" in element.attrib}
                prefix = "fig-" + data["id"] + "-"
                for node in data["nodes"]:
                    element = elements[prefix + "node-" + node["id"]]
                    visible = "".join("".join(text.itertext()) for text in element.iter(SVG + "text"))
                    self.assertIn(compact(node["label"]), compact(visible))
                for edge in data["relations"]:
                    element = elements[prefix + "relation-" + edge["id"]]
                    visible = "".join("".join(text.itertext()) for text in element.iter(SVG + "text"))
                    self.assertIn(compact(edge["label"]), compact(visible))
                    self.assertEqual(element.find(SVG + "title").text, edge["source"] + "->" + edge["target"])
                    if edge.get("epistemic", {}).get("claim") == "hypothesis":
                        self.assertIn("仮説", visible)
                        self.assertIn("未確認", visible)
                for group in data.get("groups", []):
                    element = elements[prefix + "group-" + group["id"]]
                    self.assertIn(group["label"], "".join(element.itertext()))

    def test_chronology_cli_refuses_graphs_while_preserving_temporal_table(self):
        case = self.positive["chronology-only"]
        with tempfile.TemporaryDirectory() as directory:
            for output_format in ("svg", "mermaid"):
                with self.subTest(format=output_format):
                    destination = Path(directory) / ("chronology." + output_format)
                    result = cli("render", case["input"], "--format", output_format, "--output", str(destination))
                    self.assertNotEqual(result.returncode, 0)
                    self.assertIn("V-REN-001", result.stderr)
                    self.assertFalse(destination.exists())
            table_path = Path(directory) / "chronology.md"
            result = cli("render", case["input"], "--format", "table", "--output", str(table_path))
            self.assertEqual(result.returncode, 0, result.stderr)
            temporal_rows = markdown_rows(table_path.read_text(encoding="utf-8"), "関係")
            self.assertTrue(temporal_rows)
            self.assertTrue(all(row[2] == "時間的先行" for row in temporal_rows.values()))


if __name__ == "__main__":
    unittest.main()
