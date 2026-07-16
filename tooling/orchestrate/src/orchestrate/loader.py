"""Rulebook loading: repo-root discovery, $root path resolution, schema-validated parsing."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator

from .crossref import Finding

SCHEMAS_DIR = Path(__file__).parent / "schemas"


@dataclass
class Rulebook:
    root: Path
    repository: dict
    process_manifest: dict
    stage_manifest: dict
    processes: dict = field(default_factory=dict)
    stages: dict = field(default_factory=dict)
    roles: dict = field(default_factory=dict)


def find_root(start: Path | None = None) -> Path:
    current = (start or Path(__file__).parent).resolve()
    for candidate in [current, *current.parents]:
        if (candidate / "repository.manifest.yaml").is_file():
            return candidate
    raise FileNotFoundError(
        f"could not find repository.manifest.yaml walking up from {current}"
    )


def resolve(root: Path, dollar_path: str) -> Path:
    if dollar_path.startswith("$root/"):
        return (root / dollar_path[len("$root/") :]).resolve()
    if dollar_path == "$root":
        return root
    return (root / dollar_path).resolve()


def load_yaml(path: Path) -> dict:
    with open(path, "r", encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def _load_schema(name: str) -> dict:
    with open(SCHEMAS_DIR / name, "r", encoding="utf-8") as fh:
        return json.load(fh)


def _validate(data: dict, schema_name: str, file_label: str) -> list[Finding]:
    schema = _load_schema(schema_name)
    validator = Draft202012Validator(schema)
    findings = []
    for err in validator.iter_errors(data):
        locus = "/".join(str(p) for p in err.absolute_path) or "(root)"
        findings.append(
            Finding(
                severity="error",
                file=file_label,
                locus=locus,
                message=f"schema violation ({schema_name}): {err.message}",
            )
        )
    return findings


def load_alias_manifest(workspace: Path) -> dict[str, Path]:
    alias_path = workspace / ".agent" / "source.manifest.local.yaml"
    if not alias_path.is_file():
        return {}
    raw = load_yaml(alias_path) or {}
    return {k: Path(v) for k, v in raw.items()}


def load_rulebook(root: Path) -> tuple[Rulebook, list[Finding]]:
    findings: list[Finding] = []

    repository = load_yaml(root / "repository.manifest.yaml") or {}

    process_manifest_path = root / "manifests" / "process.manifest.yaml"
    process_manifest = load_yaml(process_manifest_path) or {}
    findings += _validate(
        process_manifest, "process-manifest.schema.json", "manifests/process.manifest.yaml"
    )

    stage_manifest_path = root / "manifests" / "stage.manifest.yaml"
    stage_manifest = load_yaml(stage_manifest_path) or {}
    findings += _validate(
        stage_manifest, "stage-manifest.schema.json", "manifests/stage.manifest.yaml"
    )

    role_manifest_path = root / "manifests" / "execution-role.manifest.yaml"
    role_manifest = load_yaml(role_manifest_path) or {}
    findings += _validate(
        role_manifest, "execution-roles.schema.json", "manifests/execution-role.manifest.yaml"
    )
    roles = role_manifest.get("roles", {})

    processes: dict[str, dict] = {}
    for entry in process_manifest.get("processes", []):
        rel = entry.get("path", "")
        path = resolve(root, rel)
        label = str(path.relative_to(root)).replace("\\", "/") if path.exists() else rel
        if not path.is_file():
            continue
        data = load_yaml(path) or {}
        findings += _validate(data, "process.schema.json", label)
        pid = data.get("id", entry.get("id"))
        if pid:
            processes[pid] = data

    stages: dict[str, dict] = {}
    for entry in stage_manifest.get("stages", []):
        rel = entry.get("path", "")
        path = resolve(root, rel)
        label = str(path.relative_to(root)).replace("\\", "/") if path.exists() else rel
        if not path.is_file():
            continue
        data = load_yaml(path) or {}
        findings += _validate(data, "stage.schema.json", label)
        sid = data.get("id", entry.get("id"))
        if sid:
            stages[sid] = data

    rb = Rulebook(
        root=root,
        repository=repository,
        process_manifest=process_manifest,
        stage_manifest=stage_manifest,
        processes=processes,
        stages=stages,
        roles=roles,
    )
    return rb, findings


def effective_step(rb: Rulebook, stage_id: str, step_id: str) -> dict:
    stage = rb.stages[stage_id]
    step = next(s for s in stage["steps"] if s["id"] == step_id)
    gate = {**stage.get("gate_defaults", {}), **step.get("gate", {})}
    transitions = {**stage.get("transition_defaults", {}), **step.get("transitions", {})}
    effective = {**step, "gate": gate, "transitions": transitions}
    return effective
