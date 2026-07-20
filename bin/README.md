# bin

Executables bundled with the plugin. Anything placed here is available on the
command line to every skill and hook this plugin defines, the same way a
program installed on your PATH is available from any terminal.

## Index

| Script                       | Purpose                                                                                    |
| ----------------------------- | ------------------------------------------------------------------------------------------- |
| `update-vector-db.py`         | Builds/refreshes a local search index from a set of source-root folders (paths supplied by the caller). Cross-platform Python replacement for `scripts/update-vector-db.ps1`. |
| `search-vector-db.py`         | Searches a previously built local search index. Cross-platform Python replacement for `scripts/search-vector-db.ps1`. Reads indexes produced by either the Python or the legacy PowerShell builder. |
| `find-references.py`          | Scans a folder for literal terms across Markdown/YAML files. Cross-platform Python replacement for `scripts/find-references.ps1`. |
| `remove-matching-content.py`  | Removes content matching a regex pattern across Markdown/YAML files, at a selectable granularity. Cross-platform Python replacement for `scripts/remove-matching-content.ps1`. |
| `session-start-nudge.py`      | `SessionStart` hook command (see `hooks/hooks.json`) — prints a short nudge toward the `init-workspace` skill when no `.agent/workspace.map.yaml` exists yet for the current project. Not meant to be run by hand. |
| `gate-orchestrate-transition.py` | `PreToolUse` hook command (see `hooks/hooks.json`) — for a `Bash` call running `orchestrate transition --result on_pass\|on_pass_with_risks`, independently re-runs `gates.py`'s own `evaluate()` and denies the call if it disagrees, closing the raw-CLI evidence-check bypass proved 2026-07-19; also requires an on-disk blind-re-score record (see `_blind_rescore.py`) before letting a passing verdict through. Not meant to be run by hand. |
| `_blind_rescore.py`           | Shared library (not a hook, not run directly) defining the blind-re-score record's shape and fixed on-disk location, used by both `gate-orchestrate-transition.py` (reads) and `record-blind-rescore.py` (writes) so the two can never disagree about the record's format. |
| `record-blind-rescore.py`     | Writes a blind-re-score record (score, transition decision, residual risk statement, evidence) to the fixed location `gate-orchestrate-transition.py` checks for, after the real blind-re-score practice (`competencies/delivery-governance.md`'s "Blind Re-Score" section) has actually been run. |
| `check-doc-quality-gates.py`  | `PreToolUse` hook (see `hooks/hooks.json`, matcher `Write\|Edit`) — mechanically enforces the checkable subset of `governance/quality-gates.md` that `gate-orchestrate-transition.py` doesn't already cover: the metadata audit (front matter present, `type`/`status` on the approved lists), manifest path validation (every `$root/...` value in a `*.manifest.yaml` resolves), and a per-file dangling-link check (active old-path search proxy). Excludes `skills/`, `agents/`, `bin/`, `hooks/`, `.agent/`, and `templates/` — plugin-native or bundled-template content this standard doesn't govern. Not meant to be run by hand. |

## Usage

All scripts take their inputs as flags — none assumes a fixed local
filesystem layout. Run any script with `--help` for its full flag list.

`python3 update-vector-db.py --index-dir <path> --sources-config <path> [--chunk-size 2400] [--overlap 300]`

`--sources-config` points at a JSON file shaped like:

```json
{
  "excludedSegments": ["\\bin\\", "\\obj\\"],
  "sources": [
    { "root": "C:\\path\\to\\some\\repo", "kind": "example-kind", "alias": "@example-repo", "extensions": [".md", ".yaml"] }
  ]
}
```

Each `sources` entry is indexed independently: `root` is the absolute folder
to scan, `extensions` filters which files count, `kind` tags the resulting
chunks for `--kind` filtering at search time, and `alias` replaces the
physical root in stored paths so the index stays portable across machines. A
missing `root` is skipped with a warning, not a failure. Exclusion segments
match regardless of which path-separator style (`\` or `/`) they or the
scanned paths use, so a config authored on Windows still excludes correctly
on macOS/Linux and vice versa.

`python3 search-vector-db.py --query "..." --index-dir <path> [--top 8] [--kind <kind>]`

`--index-dir` must point at a folder previously written by
`update-vector-db.py` (or by the legacy `update-vector-db.ps1` — both
produce/consume the same `chunks.jsonl` / `sparse-vectors.jsonl` /
`lexical-index.json` shape, including transparently handling the UTF-8 BOM
that Windows PowerShell 5.1's `-Encoding UTF8` writes and Python's `json`
module does not accept by default).

`python3 find-references.py --root <path> --terms <term> [<term> ...] [--extensions .md .yaml] [--excluded-segments \.git\ \.obsidian\]`

Reports every matching file, with line numbers and the matched line text,
grouped by file. Use it, for example, to confirm no dangling references
remain to a just-deleted file, a retired competency, or a hardcoded
sibling-repo name before finishing a cleanup pass:

`python3 find-references.py --root . --terms "old-sibling-repo-name"`

`python3 remove-matching-content.py --root <path> --pattern <regex> [--mode Line|Substring|Sentence|Paragraph|Section|TableRow|YamlProperty] [--extensions .md .yaml] [--excluded-segments \.git\ \.obsidian\] [--include-code-blocks] [--include-front-matter] [--preview] [--allow-dirty] [--dry-run]`

Removes content matching `--pattern` (case-insensitive regex) at the
granularity chosen by `--mode` and reports what changed per file. Run with
`--dry-run` first, or add `--preview` to see a per-line diff before anything
is written. Modes:

- `Line` (default) — delete every whole line that matches.
- `Substring` — delete only the matched text within a line, leaving the rest of the line intact.
- `Sentence` — delete only the sentence(s) within a line that match (naive `.!?` splitting; best-effort).
- `Paragraph` — delete a whole blank-line-delimited paragraph if any line in it matches.
- `Section` — delete a Markdown heading and its body if the heading or its direct body text matches; nested subsections are only pulled in when their own ancestor section is what matched.
- `TableRow` — delete only matching data rows from a Markdown table, keeping the header and separator row intact.
- `YamlProperty` — delete a matching key (and its nested block) from YAML front matter or a `.yaml`/`.yml` file. Edits are still spliced in as text (so comments and formatting elsewhere in the file survive), but when [PyYAML](https://pyyaml.org/) is installed, the affected block is re-parsed after the edit and the write is refused if the result would no longer be valid YAML.

YAML front matter and fenced code blocks are never touched by any mode
unless `--include-front-matter` / `--include-code-blocks` is passed.
`Paragraph` mode skips (and warns on) a paragraph that overlaps a protected
region rather than partially deleting it, and `TableRow` mode warns if a
table would be left with zero data rows — review those warnings before
trusting the result. Writing (anything other than `--dry-run`/`--preview`
-only runs) requires a clean git working tree under `--root` unless
`--allow-dirty` is passed, so a bad run is one `git checkout` away from
undone. Always run `find-references.py` afterward and review affected files
for structural residue this tool can't detect on its own:

`python3 remove-matching-content.py --root . --pattern "owned by whatever (repository|process)" --preview --dry-run`

`python3 remove-matching-content.py --root . --pattern "^retired-key$" --mode YamlProperty --preview --dry-run`

## Relationship to `scripts/`

`scripts/*.ps1` are the original PowerShell implementations this folder's
scripts were ported from; they are left in place for now (see the ExecPlan
governing this migration) rather than deleted as part of this milestone.
