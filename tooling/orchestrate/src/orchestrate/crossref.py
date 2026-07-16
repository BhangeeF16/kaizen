"""Cross-reference checks over a loaded Rulebook."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING, Iterator

if TYPE_CHECKING:
    from .loader import Rulebook


@dataclass
class Finding:
    severity: str  # "error" | "warning"
    file: str
    locus: str
    message: str


def _resolve(root, dollar_path: str):
    from .loader import resolve

    return resolve(root, dollar_path)


def _walk_root_paths(data, prefix: str = "") -> Iterator[tuple[str, str]]:
    if isinstance(data, dict):
        for key, value in data.items():
            child_prefix = f"{prefix}.{key}" if prefix else str(key)
            yield from _walk_root_paths(value, child_prefix)
    elif isinstance(data, list):
        for idx, value in enumerate(data):
            yield from _walk_root_paths(value, f"{prefix}[{idx}]")
    elif isinstance(data, str):
        if data.startswith("$root") and "<" not in data:
            yield prefix, data


def _check_1_paths_resolve(rb: "Rulebook") -> list[Finding]:
    findings = []
    sources = [
        ("repository.manifest.yaml", rb.repository),
        ("manifests/process.manifest.yaml", rb.process_manifest),
        ("manifests/stage.manifest.yaml", rb.stage_manifest),
    ]
    for file_label, data in sources:
        for locus, dollar_path in _walk_root_paths(data):
            path = _resolve(rb.root, dollar_path)
            if not path.exists():
                findings.append(
                    Finding(
                        severity="error",
                        file=file_label,
                        locus=locus,
                        message=f"path '{dollar_path}' does not resolve to an existing file or directory ({path})",
                    )
                )
    return findings


def _check_2_process_files(rb: "Rulebook") -> list[Finding]:
    findings = []
    for entry in rb.process_manifest.get("processes", []):
        path = _resolve(rb.root, entry.get("path", ""))
        if not path.is_file():
            findings.append(
                Finding(
                    severity="error",
                    file="manifests/process.manifest.yaml",
                    locus=f"processes[{entry.get('id')}].path",
                    message=f"no loadable process file at '{entry.get('path')}'",
                )
            )
            continue
        data = rb.processes.get(entry.get("id"))
        if data is not None and data.get("id") != entry.get("id"):
            findings.append(
                Finding(
                    severity="error",
                    file="manifests/process.manifest.yaml",
                    locus=f"processes[{entry.get('id')}].id",
                    message=f"registry id '{entry.get('id')}' does not match file id '{data.get('id')}'",
                )
            )
    return findings


def _check_3_invocations(rb: "Rulebook") -> list[Finding]:
    findings = []
    declared_processes = {e.get("id") for e in rb.process_manifest.get("processes", [])}
    declared_target_types = {t.get("id") for t in rb.process_manifest.get("target_types", [])}
    for inv in rb.process_manifest.get("invocations", []):
        verb = inv.get("verb")
        for target_type, proc_id in (inv.get("targets") or {}).items():
            if target_type not in declared_target_types:
                findings.append(
                    Finding(
                        severity="error",
                        file="manifests/process.manifest.yaml",
                        locus=f"invocations[{verb}].targets.{target_type}",
                        message=f"target type '{target_type}' is not a declared target type",
                    )
                )
            if proc_id not in declared_processes:
                findings.append(
                    Finding(
                        severity="error",
                        file="manifests/process.manifest.yaml",
                        locus=f"invocations[{verb}].targets.{target_type}",
                        message=f"process id '{proc_id}' is not a declared process",
                    )
                )
    return findings


def _check_4_stage_registry(rb: "Rulebook") -> list[Finding]:
    findings = []
    declared_stage_ids = {e.get("id") for e in rb.stage_manifest.get("stages", [])}
    for pid, process_data in rb.processes.items():
        for s in process_data.get("stages", []):
            if s.get("id") not in declared_stage_ids:
                findings.append(
                    Finding(
                        severity="error",
                        file=f"processes/{pid}",
                        locus=f"stages[{s.get('id')}]",
                        message=f"stage '{s.get('id')}' is not registered in stage.manifest.yaml",
                    )
                )
    for entry in rb.stage_manifest.get("stages", []):
        sid = entry.get("id")
        for field_name in ("path", "playbook"):
            resolved = _resolve(rb.root, entry.get(field_name, ""))
            if not resolved.exists():
                findings.append(
                    Finding(
                        severity="error",
                        file="manifests/stage.manifest.yaml",
                        locus=f"stages[{sid}].{field_name}",
                        message=f"'{entry.get(field_name)}' does not resolve to an existing file",
                    )
                )
        stage_data = rb.stages.get(sid)
        if stage_data is not None and stage_data.get("id") != sid:
            findings.append(
                Finding(
                    severity="error",
                    file="manifests/stage.manifest.yaml",
                    locus=f"stages[{sid}].id",
                    message=f"registry id '{sid}' does not match file id '{stage_data.get('id')}'",
                )
            )
    return findings


def _check_5_process_entry(rb: "Rulebook") -> list[Finding]:
    findings = []
    for pid, process_data in rb.processes.items():
        entry = process_data.get("entry", {})
        stage = rb.stages.get(entry.get("stage"))
        if stage is None:
            findings.append(
                Finding(
                    severity="error",
                    file=f"processes/{pid}",
                    locus="entry.stage",
                    message=f"entry stage '{entry.get('stage')}' does not exist",
                )
            )
            continue
        step_ids = {s.get("id") for s in stage.get("steps", [])}
        if entry.get("step") not in step_ids:
            findings.append(
                Finding(
                    severity="error",
                    file=f"processes/{pid}",
                    locus="entry.step",
                    message=f"entry step '{entry.get('step')}' does not exist in stage '{entry.get('stage')}'",
                )
            )
    return findings


def _check_6_roles(rb: "Rulebook") -> list[Finding]:
    findings = []
    for stage_id, stage_data in rb.stages.items():
        for step in stage_data.get("steps", []):
            role = step.get("role")
            if role not in rb.roles:
                findings.append(
                    Finding(
                        severity="error",
                        file=f"stages/{stage_id}",
                        locus=f"steps[{step.get('id')}].role",
                        message=f"role '{role}' does not exist in execution-role.manifest.yaml",
                    )
                )
            for sr in step.get("supporting_roles", []) or []:
                if sr not in rb.roles:
                    findings.append(
                        Finding(
                            severity="error",
                            file=f"stages/{stage_id}",
                            locus=f"steps[{step.get('id')}].supporting_roles[{sr}]",
                            message=f"supporting role '{sr}' does not exist in execution-role.manifest.yaml",
                        )
                    )
    return findings


def _check_7_transition_key_vocabulary(rb: "Rulebook") -> list[Finding]:
    findings = []
    required_keys = set(rb.stage_manifest.get("required_transition_keys", []))
    for stage_id, stage_data in rb.stages.items():
        td_keys = set((stage_data.get("transition_defaults") or {}).keys())
        for missing in sorted(required_keys - td_keys):
            findings.append(
                Finding(
                    severity="error",
                    file=f"stages/{stage_id}",
                    locus=f"transition_defaults.{missing}",
                    message=f"stage-level transition_defaults is missing required key '{missing}'",
                )
            )
        for extra in sorted(td_keys - required_keys):
            findings.append(
                Finding(
                    severity="error",
                    file=f"stages/{stage_id}",
                    locus=f"transition_defaults.{extra}",
                    message=f"transition_defaults key '{extra}' is not in the declared vocabulary",
                )
            )
        for step in stage_data.get("steps", []):
            override_keys = set((step.get("transitions") or {}).keys())
            for extra in sorted(override_keys - required_keys):
                findings.append(
                    Finding(
                        severity="error",
                        file=f"stages/{stage_id}",
                        locus=f"steps[{step.get('id')}].transitions.{extra}",
                        message=f"transitions key '{extra}' is not in the declared vocabulary",
                    )
                )
    return findings


def _check_8_transition_destinations(rb: "Rulebook") -> list[Finding]:
    findings = []
    allowed_actions = set(rb.stage_manifest.get("allowed_transition_actions", []))

    def _check_value(stage_id: str, locus: str, value: dict):
        if "stage" in value:
            dest_stage = rb.stages.get(value["stage"])
            if dest_stage is None:
                findings.append(
                    Finding(
                        severity="error",
                        file=f"stages/{stage_id}",
                        locus=locus,
                        message=f"transition destination stage '{value['stage']}' does not exist",
                    )
                )
                return
            step_ids = {s.get("id") for s in dest_stage.get("steps", [])}
            if value.get("step") not in step_ids:
                findings.append(
                    Finding(
                        severity="error",
                        file=f"stages/{stage_id}",
                        locus=locus,
                        message=f"transition destination step '{value.get('step')}' does not exist in stage '{value['stage']}'",
                    )
                )
        elif "action" in value:
            if value["action"] not in allowed_actions:
                findings.append(
                    Finding(
                        severity="error",
                        file=f"stages/{stage_id}",
                        locus=locus,
                        message=f"transition action '{value['action']}' is not an allowed transition action",
                    )
                )

    for stage_id, stage_data in rb.stages.items():
        for key, value in (stage_data.get("transition_defaults") or {}).items():
            _check_value(stage_id, f"transition_defaults.{key}", value)
        for step in stage_data.get("steps", []):
            for key, value in (step.get("transitions") or {}).items():
                _check_value(stage_id, f"steps[{step.get('id')}].transitions.{key}", value)
    return findings


def _competency_filename(competency_id: str) -> str:
    return competency_id.replace("_", "-") + ".md"


def _check_9_competencies_exist(rb: "Rulebook") -> list[Finding]:
    findings = []
    for role_id, role_data in rb.roles.items():
        for comp in role_data.get("competencies", []):
            path = rb.root / "competencies" / _competency_filename(comp)
            if not path.is_file():
                findings.append(
                    Finding(
                        severity="error",
                        file="manifests/execution-role.manifest.yaml",
                        locus=f"roles.{role_id}.competencies[{comp}]",
                        message=f"competency file 'competencies/{_competency_filename(comp)}' does not exist",
                    )
                )
    return findings


def _check_10_orphan_competencies(rb: "Rulebook") -> list[Finding]:
    findings = []
    referenced = set()
    for role_data in rb.roles.values():
        for comp in role_data.get("competencies", []):
            referenced.add(_competency_filename(comp))
    competencies_dir = rb.root / "competencies"
    if competencies_dir.is_dir():
        for path in sorted(competencies_dir.glob("*.md")):
            if path.name == "README.md":
                continue
            if path.name not in referenced:
                findings.append(
                    Finding(
                        severity="warning",
                        file=f"competencies/{path.name}",
                        locus="(file)",
                        message="competency file is not referenced by any role's competencies list",
                    )
                )
    return findings


def _check_11_gate_sanity(rb: "Rulebook") -> list[Finding]:
    findings = []
    allowed_actions = set(rb.stage_manifest.get("allowed_transition_actions", []))
    for stage_id, stage_data in rb.stages.items():
        defaults = stage_data.get("gate_defaults", {})
        for step in stage_data.get("steps", []):
            gate = {**defaults, **(step.get("gate") or {})}
            minimum = gate.get("minimum_score")
            preferred = gate.get("preferred_score")
            if minimum is not None and preferred is not None and not (0 <= minimum <= preferred <= 100):
                findings.append(
                    Finding(
                        severity="error",
                        file=f"stages/{stage_id}",
                        locus=f"steps[{step.get('id')}].gate",
                        message=f"gate scores must satisfy 0 <= minimum_score ({minimum}) <= preferred_score ({preferred}) <= 100",
                    )
                )
            blocking = gate.get("blocking_unknown_action")
            if blocking is not None and blocking not in allowed_actions:
                findings.append(
                    Finding(
                        severity="error",
                        file=f"stages/{stage_id}",
                        locus=f"steps[{step.get('id')}].gate.blocking_unknown_action",
                        message=f"blocking_unknown_action '{blocking}' is not an allowed transition action",
                    )
                )
    return findings


def _duplicates(ids: list[str]) -> set[str]:
    seen = set()
    dupes = set()
    for i in ids:
        if i in seen:
            dupes.add(i)
        seen.add(i)
    return dupes


def _check_12_duplicates(rb: "Rulebook") -> list[Finding]:
    findings = []
    process_ids = [e.get("id") for e in rb.process_manifest.get("processes", [])]
    for dup in sorted(_duplicates(process_ids)):
        findings.append(
            Finding(
                severity="error",
                file="manifests/process.manifest.yaml",
                locus="processes",
                message=f"duplicate process id '{dup}'",
            )
        )
    stage_ids = [e.get("id") for e in rb.stage_manifest.get("stages", [])]
    for dup in sorted(_duplicates(stage_ids)):
        findings.append(
            Finding(
                severity="error",
                file="manifests/stage.manifest.yaml",
                locus="stages",
                message=f"duplicate stage id '{dup}'",
            )
        )
    for stage_id, stage_data in rb.stages.items():
        step_ids = [s.get("id") for s in stage_data.get("steps", [])]
        for dup in sorted(_duplicates(step_ids)):
            findings.append(
                Finding(
                    severity="error",
                    file=f"stages/{stage_id}",
                    locus="steps",
                    message=f"duplicate step id '{dup}' within stage '{stage_id}'",
                )
            )
    return findings


_CHECKS = (
    _check_1_paths_resolve,
    _check_2_process_files,
    _check_3_invocations,
    _check_4_stage_registry,
    _check_5_process_entry,
    _check_6_roles,
    _check_7_transition_key_vocabulary,
    _check_8_transition_destinations,
    _check_9_competencies_exist,
    _check_10_orphan_competencies,
    _check_11_gate_sanity,
    _check_12_duplicates,
)


def crossref(rb: "Rulebook") -> list[Finding]:
    findings: list[Finding] = []
    for check in _CHECKS:
        findings.extend(check(rb))
    return findings
