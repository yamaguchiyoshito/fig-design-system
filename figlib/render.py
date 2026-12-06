"""Safe deterministic exports. Renderer capabilities are deliberately explicit."""

from __future__ import annotations

import copy
import html
import json
import math
import re
import shutil
import subprocess
import unicodedata
import xml.etree.ElementTree as ET
from pathlib import Path

from .core import ROOT, FigureError, require_valid

SVG_NS = "http://www.w3.org/2000/svg"
ET.register_namespace("", SVG_NS)
KIND_LABELS = {"entity": "個体", "event": "事象", "concept": "概念", "activity": "活動",
               "decision": "判断", "artifact": "成果物"}
RELATION_LABELS = {"association": "関連", "causes": "因果", "enables": "成立条件", "derives": "導出",
                   "transfers": "転用", "interacts": "相互作用", "precedes": "時間的先行",
                   "input": "入力", "produces": "生成"}
CLAIM_LABELS = {"observation": "観測・記録", "inference": "推論", "hypothesis": "仮説",
                "definition": "定義"}
STATUS_LABELS = {"supported": "根拠あり", "contested": "異論あり", "unverified": "未確認",
                 "not_applicable": "検証対象外"}
REPRESENTATION_LABELS = {"conceptual": "模式図", "measured": "観測に基づく関係図",
                        "simulation": "シミュレーションに基づく関係図"}
GRAPH_PATTERNS = {"structure", "causality", "dependency", "network", "hierarchy", "cycle", "transformation"}
SHAPES = {"entity": "ellipse", "event": "ellipse", "concept": "box", "activity": "box",
          "decision": "diamond", "artifact": "note"}


def _epistemic(ep: dict) -> str:
    source = " / 出典 " + ", ".join(ep["sources"]) if ep["sources"] else ""
    return f"{CLAIM_LABELS[ep['claim']]} / {STATUS_LABELS[ep['status']]}{source}"


def _item_label(data: dict, item: dict, type_label: str) -> str:
    label = f"{type_label}\n{item['label']}"
    if "epistemic" in item:
        label += "\n［" + _epistemic(item["epistemic"]) + "］"
    return label


def _require_graph(data: dict) -> None:
    require_valid(data)
    if data["pattern"] not in GRAPH_PATTERNS:
        raise FigureError(f"V-REN-001: {data['pattern']} is table-only in v0.1; use --format table or the manual pattern guide.")
    if any(edge["type"] == "precedes" for edge in data["relations"]):
        raise FigureError("V-REN-001: precedes cannot be rendered as a graph arrow in v0.1; use --format table.")


def _merge(base: dict, override: dict) -> dict:
    result = copy.deepcopy(base)
    for key, value in override.items():
        if isinstance(value, dict) and isinstance(result.get(key), dict):
            result[key] = _merge(result[key], value)
        else:
            result[key] = copy.deepcopy(value)
    return result


def load_tokens(profile: str, path: str | Path | None = None) -> dict:
    tokens = json.loads(Path(path or ROOT / "tokens/design-tokens.json").read_text(encoding="utf-8"))
    if profile not in tokens.get("profiles", {}):
        raise FigureError(f"V-REN-002: Unknown profile: {profile}")
    return _merge(tokens, tokens["profiles"][profile])


def _width(text: str) -> int:
    return sum(2 if unicodedata.east_asian_width(char) in {"F", "W"} else 1 for char in text)


def _wrap(text: str, columns: int) -> list[str]:
    lines = []
    for paragraph in text.split("\n"):
        line = ""
        for char in paragraph:
            if line and _width(line + char) > columns:
                if char in "、。，．？！?!）」』】)]}":
                    line += char
                    continue
                carry = ""
                while line and line[-1] in "（「『【([{":
                    carry = line[-1] + carry
                    line = line[:-1]
                lines.append(line)
                line = carry
            line += char
        lines.append(line)
    return lines


def _dot_quote(text: object) -> str:
    return '"' + str(text).replace("\\", "\\\\").replace('"', '\\"').replace("\r", "").replace("\n", "\\n") + '"'


def _attrs(values: dict) -> str:
    return "[" + ", ".join(f"{key}={_dot_quote(value)}" for key, value in values.items()) + "]"


def _dot_source(data: dict, tokens: dict) -> str:
    color, typo, space, geometry = (tokens[key] for key in ("colors", "typography", "spacing", "geometry"))
    font = typo["font_family"]
    lines = ["digraph figure {",
             "graph " + _attrs({"rankdir": data["layout"]["direction"], "bgcolor": "transparent",
                                "pad": 0.08, "nodesep": space["node_gap"] / 96,
                                "ranksep": space["rank_gap"] / 96, "fontname": font,
                                "fontsize": typo["label_size"] * 0.75,
                                "fontcolor": color["ink"], "newrank": "true"}) + ";",
             "node " + _attrs({"fontname": font, "fontsize": typo["font_size"] * 0.75,
                               "fontcolor": color["ink"], "color": color["primary"],
                               "fillcolor": color["node_fill"], "style": "filled",
                               "penwidth": geometry["stroke_width"] * 0.75,
                               "margin": f"{space['node_padding']/96},{space['node_padding']/96}"}) + ";",
             "edge " + _attrs({"fontname": font, "fontsize": typo["label_size"] * 0.75,
                               "fontcolor": color["ink"], "color": color["line"],
                               "penwidth": geometry["stroke_width"] * 0.75,
                               "arrowhead": "vee", "arrowsize": 0.8}) + ";"]
    children: dict[str | None, list[dict]] = {}
    for group in data.get("groups", []):
        children.setdefault(group.get("parent"), []).append(group)
    grouped_nodes: dict[str | None, list[dict]] = {}
    for node in data["nodes"]:
        grouped_nodes.setdefault(node.get("group"), []).append(node)

    def add_nodes(group_id: str | None) -> None:
        for node in grouped_nodes.get(group_id, []):
            label = "\n".join(_wrap(_item_label(data, node, KIND_LABELS[node["kind"]]), 28))
            values = {"id": "node-" + node["id"], "label": label, "shape": SHAPES[node["kind"]],
                      "style": "rounded,filled" if node["kind"] == "activity" else "filled"}
            lines.append(_dot_quote(node["id"]) + " " + _attrs(values) + ";")
        for group in children.get(group_id, []):
            lines.append("subgraph " + _dot_quote("cluster_" + group["id"]) + " {")
            lines.append("graph " + _attrs({"id": "group-" + group["id"], "label": "領域：" + group["label"],
                                           "color": color["line"], "style": "filled", "fillcolor": color["group_fill"],
                                           "penwidth": geometry["stroke_width"] * 0.75,
                                           "margin": space["node_padding"] * 1.5}) + ";")
            add_nodes(group["id"])
            if not grouped_nodes.get(group["id"]) and not children.get(group["id"]):
                lines.append(_dot_quote("__empty_" + group["id"]) + " " +
                             _attrs({"label": "（要素なし）", "shape": "plaintext", "style": "", "fontcolor": color["muted"]}) + ";")
            lines.append("}")

    add_nodes(None)
    for edge in data["relations"]:
        values = {"id": "relation-" + edge["id"],
                  "label": "\n".join(_wrap(_item_label(data, edge, RELATION_LABELS[edge["type"]]), 26))}
        if edge["type"] == "association":
            values["dir"] = "none"
        elif edge["type"] == "causes":
            values["arrowhead"] = "normal"
        elif edge["type"] == "interacts":
            values.update({"dir": "both", "arrowtail": "vee"})
        lines.append(f"{_dot_quote(edge['source'])} -> {_dot_quote(edge['target'])} " + _attrs(values) + ";")
    lines.append("}")
    return "\n".join(lines)


def _svg_tag(name: str) -> str:
    return "{" + SVG_NS + "}" + name


def _text_block(parent: ET.Element, text: str, x: float, y: float, font_size: float,
                font_family: str, color: str, max_width: float, weight: str = "400") -> float:
    columns = max(12, int(max_width / (font_size * 0.57)))
    lines = _wrap(text, columns)
    element = ET.SubElement(parent, _svg_tag("text"), {"x": str(x), "y": str(y),
                            "font-size": str(font_size), "font-family": font_family,
                            "font-weight": weight, "fill": color})
    for i, line in enumerate(lines):
        span = ET.SubElement(element, _svg_tag("tspan"), {"x": str(x), "dy": "0" if i == 0 else str(font_size * 1.5)})
        span.text = line
    return y + len(lines) * font_size * 1.5


def _namespace_ids(root: ET.Element, prefix: str) -> None:
    mapping = {}
    for element in root.iter():
        if "id" in element.attrib:
            old = element.attrib["id"]
            mapping[old] = prefix + old
            element.set("id", prefix + old)
    for element in root.iter():
        for key, value in list(element.attrib.items()):
            for old, new in mapping.items():
                value = value.replace(f"url(#{old})", f"url(#{new})")
                if value == "#" + old:
                    value = "#" + new
            element.set(key, value)


def _open_arrowheads(graph: ET.Element, data: dict) -> None:
    """Convert Graphviz's filled vee outlines to actual open, two-stroke arrowheads."""
    open_edges = {"relation-" + edge["id"] for edge in data["relations"]
                  if edge["type"] not in {"association", "causes"}}
    for group in graph.iter():
        if group.attrib.get("id") not in open_edges:
            continue
        for index, element in enumerate(list(group)):
            if element.tag != _svg_tag("polygon"):
                continue
            points = [tuple(map(float, pair.split(","))) for pair in element.attrib["points"].split()]
            tip = points[0]
            distinct = set(points[1:]) - {tip}
            wings = sorted(distinct, key=lambda point: (point[0] - tip[0]) ** 2 + (point[1] - tip[1]) ** 2, reverse=True)[:2]
            if len(wings) != 2:
                raise FigureError("V-REN-003: Graphviz arrow geometry could not be converted safely.")
            attributes = dict(element.attrib)
            attributes.update({"points": " ".join(f"{point[0]},{point[1]}" for point in (wings[0], tip, wings[1])),
                               "fill": "none", "stroke-linejoin": "round", "stroke-linecap": "round"})
            group.remove(element)
            group.insert(index, ET.Element(_svg_tag("polyline"), attributes))


def _protect_graph_labels(graph: ET.Element, tokens: dict) -> None:
    """Keep edges and cluster boundaries from drawing through readable labels."""
    colors = tokens["colors"]
    halo = str(tokens["geometry"]["stroke_width"] * 1.5)
    for group in graph.iter():
        if group.attrib.get("class") not in {"edge", "cluster"}:
            continue
        background = colors["group_fill"] if group.attrib.get("class") == "cluster" else colors["background"]
        for text in group.findall(_svg_tag("text")):
            text.attrib.update({"paint-order": "stroke fill", "stroke": background,
                                "stroke-width": halo, "stroke-linejoin": "round"})
    # Graphviz draws cluster titles before the incoming edges. Retain each cluster
    # ID/title/text together, but put its opaque boundary behind and its text last.
    for container in graph.iter():
        if container.attrib.get("class") != "graph":
            continue
        labels = []
        for group in list(container):
            if group.attrib.get("class") != "cluster":
                continue
            boundary = ET.Element(_svg_tag("g"), {"class": "cluster-boundary", "aria-hidden": "true"})
            for child in list(group):
                if child.tag not in {_svg_tag("title"), _svg_tag("text")}:
                    group.remove(child)
                    boundary.append(child)
            position = list(container).index(group)
            container.insert(position, boundary)
            container.remove(group)
            labels.append(group)
        for group in labels:
            container.append(group)


def render_svg(data: dict, tokens_path: str | Path | None = None, profile: str | None = None) -> str:
    """Render graph patterns with Graphviz; preserve explicit semantics in text."""
    _require_graph(data)
    tokens = load_tokens(profile or data["profile"], tokens_path)
    executable = shutil.which("dot")
    if not executable:
        raise FigureError("V-REN-003: Graphviz dot is unavailable; install Graphviz or export --format table.")
    try:
        process = subprocess.run([executable, "-Tsvg"], input=_dot_source(data, tokens),
                                 capture_output=True, text=True, timeout=30, check=False)
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise FigureError(f"V-REN-003: Graphviz did not complete: {exc}") from exc
    if process.returncode:
        raise FigureError("V-REN-003: Graphviz failed: " + process.stderr.strip())
    try:
        graph = ET.fromstring(process.stdout)
        _, _, graph_width_pt, graph_height_pt = map(float, graph.attrib["viewBox"].split())
    except (ET.ParseError, KeyError, ValueError) as exc:
        raise FigureError(f"V-REN-003: Graphviz produced invalid SVG: {exc}") from exc
    _open_arrowheads(graph, data)
    _protect_graph_labels(graph, tokens)
    prefix = "fig-" + data["id"] + "-"
    _namespace_ids(graph, prefix)
    scale = 4 / 3  # Graphviz SVG coordinates are pt; our outer coordinate space is CSS px.
    margin = 28
    width = math.ceil(max(720, graph_width_pt * scale + margin * 2))
    color, typo = tokens["colors"], tokens["typography"]
    font = typo["font_family"]
    outer = ET.Element(_svg_tag("svg"), {"role": "img", "aria-labelledby": prefix + "title " + prefix + "desc",
                        "data-fig-id": data["id"], "data-spec-version": data["spec_version"],
                        "data-profile": profile or data["profile"], "width": str(width),
                        "preserveAspectRatio": "xMinYMin meet"})
    ET.SubElement(outer, _svg_tag("title"), {"id": prefix + "title"}).text = data["title"]
    description = data["alt"] + "\n" + data["takeaway"] + "\n図の既定値：" + _epistemic(data["epistemic"])
    nodes = {node["id"]: node for node in data["nodes"]}
    for edge in data["relations"]:
        description += (f"\n{nodes[edge['source']]['label']} — {RELATION_LABELS[edge['type']]}：{edge['label']} — "
                        f"{nodes[edge['target']]['label']}。" + _epistemic(edge.get("epistemic", data["epistemic"])))
    for source in data["sources"]:
        description += "\n出典 " + source["id"] + "：" + source["title"]
        description += " / " + " / ".join(source[key] for key in ("url", "note") if key in source)
    ET.SubElement(outer, _svg_tag("desc"), {"id": prefix + "desc"}).text = description
    background = ET.SubElement(outer, _svg_tag("rect"), {"width": "100%", "height": "100%", "fill": color["background"]})
    background.set("aria-hidden", "true")
    y = 36.0
    number = f"FIG.{data.get('figure_number', 1):02d}"
    y = _text_block(outer, number + " — " + data["title"], margin, y, typo["title_size"], font, color["ink"], width - 2 * margin, "600")
    y = _text_block(outer, "問い：" + data["question"], margin, y + 4, typo["caption_size"], font, color["muted"], width - 2 * margin)
    graph_x = (width - graph_width_pt * scale) / 2
    diagram = ET.SubElement(outer, _svg_tag("g"), {"transform": f"translate({graph_x:.2f},{y + 12:.2f}) scale({scale})"})
    for child in list(graph):
        if child.tag == _svg_tag("g"):
            diagram.append(child)
    y += graph_height_pt * scale + 30
    y = _text_block(outer, data["takeaway"], margin, y, typo["font_size"], font, color["ink"], width - 2 * margin, "600")
    y = _text_block(outer, data["caption"], margin, y + 5, typo["caption_size"], font, color["muted"], width - 2 * margin)
    y = _text_block(outer, REPRESENTATION_LABELS[data["representation"]] + "。図の既定値：" + _epistemic(data["epistemic"]),
                    margin, y + 3, typo["caption_size"], font, color["muted"], width - 2 * margin)
    for source in data["sources"]:
        y = _text_block(outer, "出典 " + source["id"] + "：" + source["title"], margin, y + 3,
                        typo["caption_size"], font, color["muted"], width - 2 * margin)
    for note in data.get("notes", []):
        y = _text_block(outer, "注：" + note, margin, y + 3, typo["caption_size"], font, color["muted"], width - 2 * margin)
    if data["pattern"] == "cycle":
        y = _text_block(outer, "配置は自動計算。循環の方向は矢印で読む。", margin, y + 3,
                        typo["caption_size"], font, color["muted"], width - 2 * margin)
    height = math.ceil(y + margin)
    outer.set("height", str(height))
    outer.set("viewBox", f"0 0 {width} {height}")
    return '<?xml version="1.0" encoding="UTF-8"?>\n' + ET.tostring(outer, encoding="unicode") + "\n"


def _mermaid_text(text: str) -> str:
    special = set('&<>"\'|[]{}()\\`#;')
    return "".join(f"#{ord(char)};" if char in special else " / " if char in "\r\n" else char for char in text)


def render_mermaid(data: dict) -> str:
    """A textual semantic fallback; exact shape/arrowhead fidelity is not claimed."""
    _require_graph(data)
    lines = ["%% FIG-IR 0.1.0: semantic fallback; shapes, colors and arrowhead styles differ from the SVG profile.",
             "%% Types and epistemic states are preserved explicitly in labels.",
             "flowchart " + data["layout"]["direction"]]
    ids = {node["id"]: "n_" + node["id"].replace("-", "_") for node in data["nodes"]}
    children: dict[str | None, list[dict]] = {}
    for group in data.get("groups", []):
        children.setdefault(group.get("parent"), []).append(group)
    by_group: dict[str | None, list[dict]] = {}
    for node in data["nodes"]:
        by_group.setdefault(node.get("group"), []).append(node)

    def add_group(group_id: str | None, depth: int = 1) -> None:
        indent = "  " * depth
        for node in by_group.get(group_id, []):
            label = _item_label(data, node, KIND_LABELS[node["kind"]])
            lines.append(f'{indent}{ids[node["id"]]}["{_mermaid_text(label)}"]')
        for group in children.get(group_id, []):
            lines.append(f'{indent}subgraph g_{group["id"].replace("-", "_")}["領域：{_mermaid_text(group["label"])}"]')
            add_group(group["id"], depth + 1)
            if not by_group.get(group["id"]) and not children.get(group["id"]):
                lines.append(f'{indent}  empty_{group["id"].replace("-", "_")}["要素なし"]')
            lines.append(indent + "end")

    add_group(None)
    for edge in data["relations"]:
        arrow = "---" if edge["type"] == "association" else "<-->" if edge["type"] == "interacts" else "-->"
        label = _mermaid_text(_item_label(data, edge, RELATION_LABELS[edge["type"]]))
        lines.append(f'  {ids[edge["source"]]} {arrow}|"{label}"| {ids[edge["target"]]}')
    # A comment would be invisible in a rendered figure: use an isolated, clearly labelled annotation.
    annotation = (f"注記：{data['title']} / 問い：{data['question']} / {data['takeaway']} / "
                  f"{REPRESENTATION_LABELS[data['representation']]} / "
                  f"図の既定値：{_epistemic(data['epistemic'])} / {data['caption']} / "
                  "図形と矢じりは簡略表現。種類はラベルで読む。")
    lines.append(f'  fig_note["{_mermaid_text(annotation)}"]')
    for i, source in enumerate(data["sources"]):
        source_text = "出典 " + source["id"] + "：" + source["title"]
        source_text += " / " + " / ".join(source[key] for key in ("url", "note") if key in source)
        lines.append(f'  source_note_{i}["{_mermaid_text(source_text)}"]')
    for i, note in enumerate(data.get("notes", [])):
        lines.append(f'  extra_note_{i}["{_mermaid_text("注：" + note)}"]')
    return "\n".join(lines) + "\n"


def _md(text: object) -> str:
    escaped = html.escape(str(text), quote=False).replace("\r", "").replace("\n", " / ")
    for char in ("\\", "|", "`", "*", "_", "[", "]"):
        escaped = escaped.replace(char, "\\" + char)
    return escaped


def render_table(data: dict) -> str:
    """All ten patterns can be represented as explicit relationship tables."""
    require_valid(data)
    default = data["epistemic"]
    lines = [f"# FIG.{data.get('figure_number', 1):02d} — {_md(data['title'])}", "",
             f"**問い：** {_md(data['question'])}", "", f"**読み取ること：** {_md(data['takeaway'])}", "",
             _md(data["caption"]), "", f"表現：{REPRESENTATION_LABELS[data['representation']]}。",
             f"図の既定値：{_md(_epistemic(default))}。", "",
             "## 要素", "", "| ID | 種類 | ラベル | 所属 | 主張 / 根拠状態 |",
             "|---|---|---|---|---|"]
    for node in data["nodes"]:
        lines.append("| " + " | ".join(map(_md, (node["id"], KIND_LABELS[node["kind"]], node["label"],
                                                   node.get("group", "—"), _epistemic(node.get("epistemic", default))))) + " |")
    lines += ["", "## 関係", "", "| ID | 起点 | 関係の種類 | 説明 | 終点 | 主張 / 根拠状態 |", "|---|---|---|---|---|---|"]
    for edge in data["relations"]:
        lines.append("| " + " | ".join(map(_md, (edge["id"], edge["source"], RELATION_LABELS[edge["type"]],
                                                   edge["label"], edge["target"], _epistemic(edge.get("epistemic", default))))) + " |")
    if not data["relations"]:
        lines.append("| — | — | — | 関係線なし | — | — |")
    if data.get("groups"):
        lines += ["", "## 領域", "", "| ID | ラベル | 上位領域 |", "|---|---|---|"]
        for group in data["groups"]:
            lines.append("| " + " | ".join(map(_md, (group["id"], group["label"], group.get("parent", "—")))) + " |")
    lines += ["", "## 出典", ""]
    for source in data["sources"]:
        parts = [source["id"] + "：" + source["title"]]
        parts.extend(source[key] for key in ("url", "note") if key in source)
        lines.append("- " + " / ".join(_md(part) for part in parts))
    if not data["sources"]:
        lines.append("出典参照なし。主張の種類と根拠状態は上記の記述による。")
    if data.get("notes"):
        lines += ["", "## 注記", ""]
        lines.extend("- " + _md(note) for note in data["notes"])
    lines += ["", f"仕様：{data['spec_version']} / ID：{data['id']} / パターン：{data['pattern']}", ""]
    return "\n".join(lines)
