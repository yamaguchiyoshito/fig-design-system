"""Behavioral checks for semantic losses, unsafe inputs, and accessible output."""

from __future__ import annotations

import copy
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from figlib import FigureError, load_figure, render_mermaid, render_svg, render_table, validate_figure
from figlib.render import load_tokens


def fixture() -> dict:
    return {"spec_version": "0.1.0", "id": "example-figure", "title": "知識の転用", "question": "何が利用されるか",
            "takeaway": "解法を別の活動に利用する。", "alt": "解法から活動へ転用の矢印。",
            "caption": "説明のために構成したモデル。", "pattern": "dependency", "representation": "conceptual",
            "profile": "default", "layout": {"direction": "LR"},
            "epistemic": {"claim": "definition", "status": "not_applicable", "sources": []},
            "nodes": [{"id": "solution", "label": "解法", "kind": "concept"},
                      {"id": "planning", "label": "経路計画", "kind": "activity"}],
            "relations": [{"id": "transfer", "source": "solution", "target": "planning", "type": "transfers", "label": "利用する"}],
            "sources": []}


class ParserTests(unittest.TestCase):
    def load(self, text: str, suffix: str = ".json") -> dict:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / ("input" + suffix)
            path.write_text(text, encoding="utf-8")
            return load_figure(path)

    def test_json_and_yaml_accept_valid_unicode(self):
        self.assertEqual(self.load(json.dumps(fixture(), ensure_ascii=False))["title"], "知識の転用")
        self.assertEqual(self.load("title: 図\n", ".yaml"), {"title": "図"})

    def test_duplicate_json_key_rejected(self):
        with self.assertRaisesRegex(FigureError, "Duplicate JSON"):
            self.load('{"title":"A","title":"B"}')

    def test_duplicate_yaml_key_rejected(self):
        with self.assertRaisesRegex(FigureError, "Duplicate YAML"):
            self.load("title: A\ntitle: B\n", ".yaml")

    def test_yaml_alias_rejected(self):
        with self.assertRaisesRegex(FigureError, "aliases"):
            self.load("a: &a [1]\nb: *a\n", ".yaml")

    def test_yaml_unsafe_tag_rejected(self):
        with self.assertRaises(FigureError):
            self.load('a: !!python/object/apply:os.system ["echo forbidden"]', ".yaml")

    def test_nonfinite_numbers_rejected(self):
        for text, suffix in [('{"a":NaN}', ".json"), ('{"a":1e9999}', ".json"), ("a: .inf", ".yaml")]:
            with self.subTest(text=text), self.assertRaises(FigureError):
                self.load(text, suffix)

    def test_invalid_xml_character_rejected(self):
        with self.assertRaisesRegex(FigureError, "Unicode"):
            self.load('{"label":"\\u0001"}')

    def test_non_object_root_rejected(self):
        with self.assertRaises(FigureError):
            self.load("[]")

    def test_invalid_extension_rejected(self):
        with self.assertRaises(FigureError):
            self.load("{}", ".svg")

    def test_large_input_rejected_before_parse(self):
        with self.assertRaisesRegex(FigureError, "2 MiB"):
            self.load(" " * (2 * 1024 * 1024 + 1))


class ValidationTests(unittest.TestCase):
    def assert_code(self, data: dict, code: str):
        self.assertIn(code, {issue.code for issue in validate_figure(data)})

    def test_valid_definition_model(self):
        self.assertEqual(validate_figure(fixture()), [])

    def test_unknown_property_cannot_encode_unsupported_magnitude(self):
        data = fixture()
        data["nodes"][0]["magnitude"] = 42
        self.assert_code(data, "V-SCH-001")

    def test_blank_label_rejected(self):
        data = fixture()
        data["nodes"][0]["label"] = "  \n"
        self.assert_code(data, "V-SCH-001")

    def test_duplicate_node_and_relation_ids_rejected(self):
        for collection in ("nodes", "relations"):
            data = fixture()
            data[collection].append(copy.deepcopy(data[collection][0]))
            self.assert_code(data, "V-ID-001")

    def test_dangling_relation_rejected(self):
        data = fixture()
        data["relations"][0]["target"] = "missing"
        self.assert_code(data, "V-REF-001")

    def test_dangling_group_rejected(self):
        data = fixture()
        data["nodes"][0]["group"] = "missing"
        self.assert_code(data, "V-REF-002")

    def test_group_cycle_rejected(self):
        data = fixture()
        data["groups"] = [{"id": "one", "label": "一", "parent": "two"}, {"id": "two", "label": "二", "parent": "one"}]
        self.assert_code(data, "V-SEM-004")

    def test_source_reference_required_for_supported(self):
        data = fixture()
        data["epistemic"] = {"claim": "observation", "status": "supported", "sources": []}
        self.assert_code(data, "V-EPI-001")

    def test_source_must_resolve(self):
        data = fixture()
        data["epistemic"] = {"claim": "observation", "status": "supported", "sources": ["missing"]}
        self.assert_code(data, "V-EPI-002")

    def test_item_override_does_not_inherit_sources(self):
        data = fixture()
        data["sources"] = [{"id": "record", "title": "構成した記録"}]
        data["epistemic"] = {"claim": "observation", "status": "supported", "sources": ["record"]}
        data["relations"][0]["epistemic"] = {"claim": "inference", "status": "supported", "sources": []}
        self.assert_code(data, "V-EPI-001")

    def test_unverified_inference_cannot_be_proven_cause(self):
        data = fixture()
        data["relations"][0]["type"] = "causes"
        data["relations"][0]["epistemic"] = {"claim": "inference", "status": "unverified", "sources": []}
        self.assert_code(data, "V-EPI-004")

    def test_explicit_causal_hypothesis_allowed(self):
        data = fixture()
        data["relations"][0]["type"] = "causes"
        data["relations"][0]["epistemic"] = {"claim": "hypothesis", "status": "unverified", "sources": []}
        self.assertEqual(validate_figure(data), [])

    def test_cause_as_definition_requires_conceptual_representation(self):
        data = fixture()
        data["relations"][0]["type"] = "causes"
        self.assertEqual(validate_figure(data), [])
        data["representation"] = "measured"
        self.assert_code(data, "V-EPI-004")

    def test_contested_observation_requires_source_but_is_allowed(self):
        data = fixture()
        data["sources"] = [{"id": "record", "title": "異なる観測記録"}]
        data["epistemic"] = {"claim": "observation", "status": "contested", "sources": ["record"]}
        self.assertEqual(validate_figure(data), [])

    def test_not_applicable_is_not_an_uncertainty_escape_hatch(self):
        data = fixture()
        data["epistemic"]["claim"] = "hypothesis"
        self.assert_code(data, "V-EPI-003")

    def test_source_url_is_https_only(self):
        data = fixture()
        data["sources"] = [{"id": "remote", "title": "外部資料", "url": "javascript:alert(1)"}]
        self.assert_code(data, "V-SCH-001")


class RendererTests(unittest.TestCase):
    def test_non_graph_patterns_are_explicitly_rejected_but_table_works(self):
        for pattern in ("timeline", "comparison", "matrix"):
            data = fixture()
            data["pattern"] = pattern
            for renderer in (render_svg, render_mermaid):
                with self.subTest(pattern=pattern), self.assertRaisesRegex(FigureError, "V-REN-001"):
                    renderer(data)
            self.assertIn("関係", render_table(data))

    def test_precedes_never_silently_becomes_causal_arrow(self):
        data = fixture()
        data["relations"][0]["type"] = "precedes"
        for renderer in (render_svg, render_mermaid):
            with self.assertRaisesRegex(FigureError, "precedes"):
                renderer(data)
        self.assertIn("時間的先行", render_table(data))

    def test_table_preserves_inherited_and_overridden_epistemics(self):
        data = fixture()
        data["relations"][0]["epistemic"] = {"claim": "hypothesis", "status": "unverified", "sources": []}
        output = render_table(data)
        self.assertIn("定義 / 検証対象外", output)
        self.assertIn("仮説 / 未確認", output)

    def test_table_escapes_embedded_html_and_pipes(self):
        data = fixture()
        data["nodes"][0]["label"] = '<script>alert("x")</script>|table'
        output = render_table(data)
        self.assertNotIn("<script>", output)
        self.assertIn("\\|table", output)

    def test_mermaid_preserves_type_and_fallback_note(self):
        data = fixture()
        output = render_mermaid(data)
        self.assertIn("転用", output)
        self.assertIn("概念", output)
        self.assertIn("fig_note", output)
        self.assertIn("図形と矢じりは簡略表現", output)

    def test_mermaid_escapes_link_directives_and_markup(self):
        data = fixture()
        data["nodes"][0]["label"] = '"]\nclick n_solution "https://malicious.invalid"<script>|'
        output = render_mermaid(data)
        self.assertNotIn("\nclick ", output)
        self.assertNotIn("<script>", output)
        self.assertIn("#34;", output)

    def test_unknown_profile_rejected(self):
        with self.assertRaisesRegex(FigureError, "Unknown profile"):
            load_tokens("missing")

    def test_missing_dot_reports_actionable_failure(self):
        with patch("figlib.render.shutil.which", return_value=None), self.assertRaisesRegex(FigureError, "Graphviz"):
            render_svg(fixture())

    @unittest.skipUnless(shutil.which("dot"), "Graphviz required")
    def test_svg_is_accessible_namespaced_and_preserves_japanese(self):
        data = fixture()
        data["relations"][0]["epistemic"] = {"claim": "hypothesis", "status": "unverified", "sources": []}
        root = ET.fromstring(render_svg(data))
        self.assertEqual(root.attrib["role"], "img")
        ids = [item.attrib["id"] for item in root.iter() if "id" in item.attrib]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertTrue(all(ident.startswith("fig-example-figure-") for ident in ids))
        self.assertTrue(all(ref in ids for ref in root.attrib["aria-labelledby"].split()))
        text = "".join(root.itertext())
        self.assertIn("仮説 / 未確認", text)
        self.assertIn("経路計画", text)

    @unittest.skipUnless(shutil.which("dot"), "Graphviz required")
    def test_svg_text_cannot_inject_elements_or_dot_attributes(self):
        data = fixture()
        data["nodes"][0]["label"] = '\"]; URL="https://bad.invalid"; <script>&"'
        root = ET.fromstring(render_svg(data))
        self.assertFalse(any(item.tag.split("}")[-1] in {"script", "a", "foreignObject"} for item in root.iter()))
        self.assertIn("<script>", "".join(root.itertext()))

    @unittest.skipUnless(shutil.which("dot"), "Graphviz required")
    def test_causal_and_enabling_arrowheads_remain_distinct(self):
        data = fixture()
        data["relations"][0]["type"] = "causes"
        causal = ET.fromstring(render_svg(data))
        edge = next(item for item in causal.iter() if item.attrib.get("id", "").endswith("relation-transfer"))
        self.assertTrue(any(item.tag.endswith("polygon") and item.attrib.get("fill") != "none" for item in edge))
        data["relations"][0]["type"] = "enables"
        enabled = ET.fromstring(render_svg(data))
        edge = next(item for item in enabled.iter() if item.attrib.get("id", "").endswith("relation-transfer"))
        self.assertTrue(any(item.tag.endswith("polyline") and item.attrib.get("fill") == "none" for item in edge))
        self.assertFalse(any(item.tag.endswith("polygon") for item in edge))

    @unittest.skipUnless(shutil.which("dot"), "Graphviz required")
    def test_empty_group_is_not_silently_dropped(self):
        data = fixture()
        data["groups"] = [{"id": "empty", "label": "空の領域"}]
        output = render_svg(data)
        self.assertIn("空の領域", output)
        self.assertIn("要素なし", output)

    @unittest.skipUnless(shutil.which("dot"), "Graphviz required")
    def test_profiles_render_without_changing_semantic_label(self):
        data = fixture()
        for profile in ("default", "editorial", "presentation", "vivia", "inline-chat"):
            output = render_svg(data, profile=profile)
            self.assertIn(f'data-profile="{profile}"', output)
            self.assertIn("経路計画", output)


class CLITests(unittest.TestCase):
    def test_cli_validates_then_writes_table(self):
        with tempfile.TemporaryDirectory() as directory:
            input_path, output_path = Path(directory) / "input.fig.json", Path(directory) / "output.md"
            input_path.write_text(json.dumps(fixture()), encoding="utf-8")
            result = subprocess.run([sys.executable, str(ROOT / "scripts/fig.py"), "validate", str(input_path), "--json"], capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertTrue(json.loads(result.stdout)[0]["valid"])
            result = subprocess.run([sys.executable, str(ROOT / "scripts/fig.py"), "render", str(input_path), "--format", "table", "--output", str(output_path)], capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("知識の転用", output_path.read_text(encoding="utf-8"))

    def test_cli_failure_does_not_create_output(self):
        with tempfile.TemporaryDirectory() as directory:
            input_path, output_path = Path(directory) / "bad.fig.json", Path(directory) / "output.svg"
            data = fixture()
            data["pattern"] = "timeline"
            input_path.write_text(json.dumps(data), encoding="utf-8")
            result = subprocess.run([sys.executable, str(ROOT / "scripts/fig.py"), "render", str(input_path), "--format", "svg", "--output", str(output_path)], capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("V-REN-001", result.stderr)
            self.assertFalse(output_path.exists())


if __name__ == "__main__":
    unittest.main()
