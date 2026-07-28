#!/usr/bin/env python3
"""Graph-native knowledge layer CRUD: node files under
`<graph_root>/nodes/<TYPE>/<ID>.md`, plus the generated `index.json` and
`edges.jsonl` caches. See `templates/graph-schema.md` for the schema this
module builds to -- do not re-derive field lists or the id format here.

No third-party dependency (matches this repository's other `bin/*.py`
scripts): front matter is parsed with a small hand-rolled parser, adapting
`check-doc-quality-gates.py`'s scalar-field regex approach and
`search-vector-db.py`'s `parse_frontmatter_lists()` block-list state machine
into one combined scalar+list parser, since neither of those two hyphenated
scripts is importable by name and neither alone parses both shapes.

Importable by `kaizen_run.py` and `kaizen.py` (underscore filename, following
this repository's own `push_approval.py` cross-script-import precedent).
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from datetime import date
from pathlib import Path

TYPE_CODES = [
    "BR", "FR", "NFR", "ADR", "US", "QST", "AC", "FLOW",
    "API", "EVT", "CMD", "ENT", "COMP", "PAGE", "INT",
]

# Human-friendly CLI aliases, one per type, matching this repository's own
# template filenames (templates/<alias>-template.md) so `graph new
# business-rule ...` reads the same as the template a human would otherwise
# copy by hand.
TYPE_ALIASES = {
    "business-rule": "BR",
    "requirement": "FR",
    "nfr": "NFR",
    "adr": "ADR",
    "user-story": "US",
    "question": "QST",
    "acceptance-criteria": "AC",
    "user-flow": "FLOW",
    "api": "API",
    "event": "EVT",
    "command": "CMD",
    "entity": "ENT",
    "ui-component": "COMP",
    "ui-page": "PAGE",
    "integration": "INT",
}

STATUSES = [
    "Idea", "Discovery", "Requirements", "Design", "Approved",
    "Implementation", "Completed", "Deprecated", "Archived",
]

# "why" (ADR) and "how" (FLOW) are the two facets templates/graph-schema.md
# names explicitly; the rest extend that same one-word-facet convention.
FACET_MAP = {
    "ADR": "why", "FLOW": "how", "AC": "validates", "US": "stories",
    "QST": "open_questions", "BR": "rules", "FR": "requirements",
    "NFR": "constraints", "API": "apis", "EVT": "events", "CMD": "commands",
    "ENT": "entities", "COMP": "components", "PAGE": "pages", "INT": "integrations",
}

FRONT_MATTER_RE = re.compile(r"^---\r?\n(.*?)\r?\n---\r?\n", re.DOTALL)
KEY_LINE_RE = re.compile(r"^([A-Za-z_][A-Za-z0-9_]*):\s*(.*)$")
WIKILINK_RE = re.compile(r"\[\[([A-Za-z]+-\d{4})\]\]")
RUN_REF_RE = re.compile(r"(?i)runs[\\/]|\.kaizen[\\/]runs")

FRONT_MATTER_KEY_ORDER = ["id", "title", "type", "status", "domain", "related", "last_updated"]


def resolve_type(type_arg: str) -> str:
    """Maps a CLI type argument (a code like 'BR' or an alias like
    'business-rule', case-insensitive) to its canonical type code."""
    upper = type_arg.strip().upper()
    if upper in TYPE_CODES:
        return upper
    alias = TYPE_ALIASES.get(type_arg.strip().lower())
    if alias:
        return alias
    raise ValueError(f"Unknown node type '{type_arg}'. Use one of {TYPE_CODES} or an alias like 'business-rule'.")


def _reject_run_reference(value) -> None:
    """Raises ValueError if value is run-id-shaped -- contains 'runs/' (or
    'runs\\\\' on Windows) or '.kaizen/runs' anywhere in it. Called by every
    function below that writes a field value, related-id, or body value,
    before any disk write happens -- the one-way reference rule."""
    if value is None:
        return
    text = str(value)
    if RUN_REF_RE.search(text):
        raise ValueError(f"Graph nodes may not reference a run workspace: rejected value {value!r}")


def parse_yaml_block(text: str) -> dict:
    """Parses a flat YAML block (scalar fields plus '- item' block lists,
    one level deep, no nesting) without PyYAML. Combines
    check-doc-quality-gates.py's scalar-regex approach with
    search-vector-db.py's parse_frontmatter_lists() list state machine."""
    fields = {}
    current_list_key = None
    for line in text.split("\n"):
        if line.strip() == "":
            continue
        if not line[:1].isspace():
            m = KEY_LINE_RE.match(line)
            if not m:
                current_list_key = None
                continue
            key, value = m.group(1), m.group(2).strip()
            if value == "":
                fields[key] = []
                current_list_key = key
            elif value == "[]":
                fields[key] = []
                current_list_key = None
            else:
                fields[key] = value.strip('"').strip("'")
                current_list_key = None
        elif current_list_key is not None:
            stripped = line.strip()
            if stripped.startswith("- "):
                fields[current_list_key].append(stripped[2:].strip().strip('"').strip("'"))
    return fields


def render_yaml_block(fields: dict, key_order: list | None = None) -> str:
    """Inverse of parse_yaml_block(). Scalars are double-quoted; a list
    renders as `key: []` when empty, else one `  - item` line per entry."""
    ordered_keys = list(key_order or [])
    ordered_keys += [k for k in fields if k not in ordered_keys]
    lines = []
    for key in ordered_keys:
        if key not in fields:
            continue
        value = fields[key]
        if isinstance(value, list):
            if not value:
                lines.append(f"{key}: []")
            else:
                lines.append(f"{key}:")
                for item in value:
                    lines.append(f"  - {item}")
        elif value is None:
            lines.append(f"{key}: ")
        else:
            escaped = str(value).replace('"', '\\"')
            lines.append(f'{key}: "{escaped}"')
    return "\n".join(lines)


def split_front_matter(text: str):
    """Returns (front_matter_text, body_text); front_matter_text is '' if
    the document carries none (BOM-tolerant, per find-references.py's own
    utf-8-sig precedent)."""
    if text.startswith("﻿"):
        text = text[1:]
    m = FRONT_MATTER_RE.match(text)
    if not m:
        return "", text
    return m.group(1), text[m.end():]


def _render_body(fields: dict) -> str:
    if not fields:
        return "\n"
    if len(fields) == 1:
        (_, value), = fields.items()
        return f"{value}\n"
    lines = []
    for key, value in fields.items():
        lines.append(f"**{key}:** {value}")
    return "\n".join(lines) + "\n"


def _node_path(graph_root: Path, node_id: str) -> Path:
    code = node_id.split("-")[0]
    return graph_root / "nodes" / code / f"{node_id}.md"


def _read_index(graph_root: Path) -> dict:
    index_path = graph_root / "index.json"
    if not index_path.is_file():
        return {"nodes": {}}
    with open(index_path, "r", encoding="utf-8") as f:
        return json.load(f)


def _write_index(graph_root: Path, index: dict) -> None:
    index_path = graph_root / "index.json"
    with open(index_path, "w", encoding="utf-8") as f:
        json.dump(index, f, indent=2, sort_keys=True)
        f.write("\n")


def init_graph(graph_root: Path) -> None:
    """Scaffolds `graph_root/nodes/<TYPE>/` for all fifteen types plus an
    empty index.json/edges.jsonl. Safe to run again over an existing graph
    (idempotent -- never truncates an existing index/edges cache with data,
    only fills in what is missing)."""
    for code in TYPE_CODES:
        (graph_root / "nodes" / code).mkdir(parents=True, exist_ok=True)
    index_path = graph_root / "index.json"
    if not index_path.is_file():
        _write_index(graph_root, {"nodes": {}})
    edges_path = graph_root / "edges.jsonl"
    if not edges_path.is_file():
        edges_path.write_text("", encoding="utf-8")


def allocate_id(graph_root: Path, node_type: str) -> str:
    code = resolve_type(node_type)
    index = _read_index(graph_root)
    prefix = f"{code}-"
    seqs = [int(nid[len(prefix):]) for nid in index["nodes"] if nid.startswith(prefix) and nid[len(prefix):].isdigit()]
    return f"{code}-{max(seqs, default=0) + 1:04d}"


def new_node(graph_root: Path, node_type: str, title: str,
             fields: dict, related: list, domain) -> str:
    code = resolve_type(node_type)
    _reject_run_reference(title)
    for value in fields.values():
        _reject_run_reference(value)
    for related_id in (related or []):
        _reject_run_reference(related_id)

    node_id = allocate_id(graph_root, code)
    front_matter = {
        "id": node_id,
        "title": title,
        "type": code,
        "status": "Requirements",
        "domain": domain or "",
        "related": list(related or []),
        "last_updated": date.today().isoformat(),
    }
    body = _render_body(fields)
    path = _node_path(graph_root, node_id)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(f"---\n{render_yaml_block(front_matter, FRONT_MATTER_KEY_ORDER)}\n---\n\n{body}", encoding="utf-8")

    index = _read_index(graph_root)
    index["nodes"][node_id] = {
        "path": path.relative_to(graph_root).as_posix(),
        "type": code, "status": front_matter["status"], "domain": front_matter["domain"],
    }
    _write_index(graph_root, index)
    return node_id


def get_node(graph_root: Path, node_id: str) -> dict:
    path = _node_path(graph_root, node_id)
    if not path.is_file():
        raise FileNotFoundError(f"No such node: {node_id} (expected at {path})")
    text = path.read_text(encoding="utf-8")
    fm_text, body = split_front_matter(text)
    node = parse_yaml_block(fm_text)
    node["body"] = body.strip("\n")
    return node


def _write_node(graph_root: Path, node_id: str, front_matter: dict, body: str) -> None:
    path = _node_path(graph_root, node_id)
    path.write_text(f"---\n{render_yaml_block(front_matter, FRONT_MATTER_KEY_ORDER)}\n---\n\n{body.strip(chr(10))}\n", encoding="utf-8")


def update_node(graph_root: Path, node_id: str, fields: dict | None, status: str | None) -> None:
    path = _node_path(graph_root, node_id)
    if not path.is_file():
        raise FileNotFoundError(f"No such node: {node_id} (expected at {path})")
    text = path.read_text(encoding="utf-8")
    fm_text, body = split_front_matter(text)
    front_matter = parse_yaml_block(fm_text)

    for key, value in (fields or {}).items():
        _reject_run_reference(value)
        front_matter[key] = value
    if status:
        front_matter["status"] = status
    front_matter["last_updated"] = date.today().isoformat()
    _write_node(graph_root, node_id, front_matter, body)

    index = _read_index(graph_root)
    if node_id in index["nodes"]:
        index["nodes"][node_id]["status"] = front_matter["status"]
        index["nodes"][node_id]["domain"] = front_matter.get("domain", index["nodes"][node_id].get("domain", ""))
        _write_index(graph_root, index)


def remove_node(graph_root: Path, node_id: str) -> None:
    path = _node_path(graph_root, node_id)
    if not path.is_file():
        raise FileNotFoundError(f"No such node: {node_id} (expected at {path})")
    path.unlink()
    index = _read_index(graph_root)
    index["nodes"].pop(node_id, None)
    _write_index(graph_root, index)


def deprecate_node(graph_root: Path, node_id: str, superseded_by: str | None) -> None:
    fields = {"superseded_by": superseded_by} if superseded_by else {}
    update_node(graph_root, node_id, fields, status="Deprecated")


def _add_related(graph_root: Path, node_id: str, other_id: str) -> None:
    node = get_node(graph_root, node_id)
    related = node.get("related") or []
    if other_id not in related:
        related.append(other_id)
    update_node(graph_root, node_id, {"related": related}, status=None)


def _remove_related(graph_root: Path, node_id: str, other_id: str) -> None:
    node = get_node(graph_root, node_id)
    related = [r for r in (node.get("related") or []) if r != other_id]
    update_node(graph_root, node_id, {"related": related}, status=None)


def link(graph_root: Path, id_a: str, id_b: str) -> None:
    _reject_run_reference(id_a)
    _reject_run_reference(id_b)
    _add_related(graph_root, id_a, id_b)
    _add_related(graph_root, id_b, id_a)


def unlink(graph_root: Path, id_a: str, id_b: str) -> None:
    _remove_related(graph_root, id_a, id_b)
    _remove_related(graph_root, id_b, id_a)


def _semantic_ids(graph_root: Path, semantic_text: str, top: int = 20) -> list:
    """Shells out to bin/search-vector-db.py --kind graph-node and pulls
    ranked node ids out of its human-readable stdout in rank order. Degrades
    to an empty list (never raises) if no vector index has been built yet --
    a missing index is a setup gap, not a query error."""
    index_dir = graph_root.parent / ".vector" / "indexes"
    script = Path(__file__).resolve().parent / "search-vector-db.py"
    if not index_dir.is_dir() or not script.is_file():
        return []
    try:
        result = subprocess.run(
            [sys.executable, str(script), "--query", semantic_text,
             "--index-dir", str(index_dir), "--kind", "graph-node", "--top", str(top)],
            capture_output=True, text=True, timeout=30,
        )
    except (OSError, subprocess.SubprocessError):
        return []
    if result.returncode != 0:
        return []
    seen = []
    for match in re.finditer(r"\b([A-Z]{2,4}-\d{4})\b", result.stdout):
        node_id = match.group(1)
        if node_id not in seen:
            seen.append(node_id)
    return seen


def query(graph_root: Path, node_type: str | None = None, domain: str | None = None,
          status: str | None = None, semantic_text: str | None = None) -> list:
    index = _read_index(graph_root)
    results = [{"id": nid, **meta} for nid, meta in index["nodes"].items()]
    if node_type:
        code = resolve_type(node_type)
        results = [r for r in results if r["type"] == code]
    if domain:
        results = [r for r in results if r["domain"] == domain]
    if status:
        results = [r for r in results if r["status"] == status]
    if semantic_text:
        ranked_ids = _semantic_ids(graph_root, semantic_text)
        rank = {nid: i for i, nid in enumerate(ranked_ids)}
        results = [r for r in results if r["id"] in rank]
        results.sort(key=lambda r: rank[r["id"]])
    return results


def _discover_edges(graph_root: Path):
    """One (from, to) pair per discovered edge, both directions -- links are
    undirected (templates/graph-schema.md), so an inline body mention (which
    is only ever written on one side) still gets a synthesized reverse edge,
    the same as a related: entry (which link() already writes reciprocally)."""
    pairs = set()
    for path in sorted((graph_root / "nodes").glob("*/*.md")):
        text = path.read_text(encoding="utf-8")
        fm_text, body = split_front_matter(text)
        front_matter = parse_yaml_block(fm_text)
        node_id = front_matter.get("id") or path.stem
        targets = set(front_matter.get("related") or [])
        targets |= set(WIKILINK_RE.findall(body))
        targets.discard(node_id)
        for target in targets:
            pairs.add((node_id, target))
            pairs.add((target, node_id))
    return pairs


def reindex(graph_root: Path) -> None:
    """Rebuilds index.json and edges.jsonl from scratch by walking every
    node file on disk. Never reads its own previous output -- safe to run
    any number of times, including after a partial/interrupted write."""
    nodes = {}
    for path in sorted((graph_root / "nodes").glob("*/*.md")):
        text = path.read_text(encoding="utf-8")
        fm_text, _ = split_front_matter(text)
        front_matter = parse_yaml_block(fm_text)
        node_id = front_matter.get("id")
        if not node_id:
            print(f"kaizen_graph reindex: skipping '{path}' -- no 'id' in front matter", file=sys.stderr)
            continue
        nodes[node_id] = {
            "path": path.relative_to(graph_root).as_posix(),
            "type": front_matter.get("type", path.parent.name),
            "status": front_matter.get("status", ""),
            "domain": front_matter.get("domain", ""),
        }
    _write_index(graph_root, {"nodes": nodes})

    edges_path = graph_root / "edges.jsonl"
    with open(edges_path, "w", encoding="utf-8") as f:
        for from_id, to_id in sorted(_discover_edges(graph_root)):
            f.write(json.dumps({"from": from_id, "to": to_id}) + "\n")


def context(graph_root: Path, node_id: str) -> dict:
    node = get_node(graph_root, node_id)
    outgoing = set(node.get("related") or [])
    outgoing |= set(WIKILINK_RE.findall(node.get("body", "")))
    outgoing.discard(node_id)

    incoming = set()
    edges_path = graph_root / "edges.jsonl"
    if edges_path.is_file():
        with open(edges_path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                edge = json.loads(line)
                if edge["to"] == node_id:
                    incoming.add(edge["from"])
                if edge["from"] == node_id:
                    outgoing.add(edge["to"])
    outgoing.discard(node_id)
    incoming.discard(node_id)

    bundle = {
        "what": {
            "id": node_id, "title": node.get("title"),
            "status": node.get("status"), "body": node.get("body"),
        }
    }
    for linked_id in sorted(outgoing | incoming):
        try:
            linked = get_node(graph_root, linked_id)
        except FileNotFoundError:
            continue
        facet = FACET_MAP.get(linked.get("type"), "related")
        bundle.setdefault(facet, []).append({
            "id": linked_id, "title": linked.get("title"),
            "status": linked.get("status"), "superseded_by": linked.get("superseded_by"),
        })
    return bundle


def _selftest():
    """Assert-based self-check -- run with `python kaizen_graph.py
    --selftest`. Exercises init/new/get/link/unlink/reindex/context/
    deprecate/the one-way reference guard against a throwaway temp dir."""
    import shutil
    import tempfile

    tmp = Path(tempfile.mkdtemp(prefix="kaizen_graph_selftest_"))
    try:
        graph_root = tmp / "graph"
        init_graph(graph_root)
        for code in TYPE_CODES:
            assert (graph_root / "nodes" / code).is_dir()
        assert json.loads((graph_root / "index.json").read_text()) == {"nodes": {}}
        assert (graph_root / "edges.jsonl").read_text() == ""

        br_id = new_node(graph_root, "business-rule", "Refunds require approval",
                          {"statement": "Any refund over $500 requires manager approval."},
                          [], "checkout")
        assert br_id == "BR-0001"
        node = get_node(graph_root, br_id)
        assert node["type"] == "BR"
        assert node["status"] == "Requirements"
        assert node["body"] == "Any refund over $500 requires manager approval."

        adr_id = new_node(graph_root, "ADR", "Use graph nodes", {"context": "x"}, [], "platform")
        link(graph_root, br_id, adr_id)
        reindex(graph_root)
        bundle = context(graph_root, br_id)
        assert bundle["what"]["id"] == br_id
        assert any(n["id"] == adr_id for n in bundle.get("why", []))

        unlink(graph_root, br_id, adr_id)
        assert adr_id not in (get_node(graph_root, br_id).get("related") or [])

        deprecate_node(graph_root, adr_id, superseded_by=br_id)
        assert get_node(graph_root, adr_id)["status"] == "Deprecated"

        try:
            update_node(graph_root, br_id, {"notes": ".kaizen/runs/some-run/discovery/notes.md"}, None)
            raise AssertionError("expected ValueError for run-shaped reference")
        except ValueError:
            pass

        remove_node(graph_root, adr_id)
        try:
            get_node(graph_root, adr_id)
            raise AssertionError("expected FileNotFoundError after remove_node")
        except FileNotFoundError:
            pass

        print("kaizen_graph.py: selftest OK")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        _selftest()
    else:
        print("kaizen_graph.py is a library module -- invoke via bin/kaizen.py graph <verb>.")
