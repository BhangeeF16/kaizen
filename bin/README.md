# bin

Executables bundled with the plugin. Anything placed here is available on the
command line to every skill and hook this plugin defines, the same way a
program installed on your PATH is available from any terminal.

## Index

| Script                       | Purpose                                                                                    |
| ----------------------------- | ------------------------------------------------------------------------------------------- |
| `kaizen.py`                   | The CLI for the graph-native knowledge layer and run workspaces — thin argparse dispatcher over `kaizen_graph.py` (`graph` verbs) and `kaizen_run.py` (`run` verbs). No business logic lives in this file; run `python3 kaizen.py --help` or `python3 kaizen.py --selftest` (temp-dir smoke test of the dispatcher itself). |
| `kaizen_graph.py`             | Graph-native knowledge layer library: allocates ids, reads/writes `graph/nodes/<TYPE>/<ID>.md`, rebuilds `graph/index.json`/`graph/edges.jsonl`, enforces the one-way rule that graph nodes may never reference a run workspace, and (`--semantic`) shells out to `search-vector-db.py --kind graph-node` for semantic query ranking. `python3 kaizen_graph.py --selftest`. |
| `kaizen_run.py`               | Run-workspace library: scaffolds `.kaizen/runs/<run-id>/` (the six stage subfolders, `run.yaml`, `journal.md`), advances/reads `run.yaml`'s six-field contract, and merges graph node ids into `discovery/manifest.yaml`. `python3 kaizen_run.py --selftest`. |
| `update-vector-db.py`         | Builds/refreshes a local search index from a set of source-root folders (paths supplied by the caller). |
| `search-vector-db.py`         | Searches a previously built local search index. |
| `find-references.py`          | Scans a folder for literal terms across Markdown/YAML files. |
| `remove-matching-content.py`  | Removes content matching a regex pattern across Markdown/YAML files, at a selectable granularity. |
| `session-start-nudge.py`      | `SessionStart` hook command (see `hooks/hooks.json`) — prints a short nudge toward the `init-workspace` skill when neither `.kaizen/workspace.map.yaml` nor a legacy `.agent/workspace.map.yaml` exists yet for the current project. Not meant to be run by hand. |
| `check-doc-quality-gates.py`  | `PreToolUse` hook (see `hooks/hooks.json`, matcher `Write\|Edit`) — mechanically enforces the checkable subset of the quality gates: the metadata audit (front matter present, `type`/`status` on the approved lists), manifest path validation (every `$root/...` value in a `*.manifest.yaml` resolves), and a per-file dangling-link check (active old-path search proxy). Excludes `skills/`, `agents/`, `bin/`, `hooks/`, `.agent/`, and `templates/` — plugin-native or bundled-template content this standard doesn't govern. Not meant to be run by hand. |
| `check-develop-run.py`        | Mechanical run checker for the flattened commands — the scriptable half of the `evidence-verification` skill's completion check. Given a run-journal file and a `commands/*.process.yaml`, reports which sequence actions were dispatched/skipped, which checkpoints recorded a decision, and what the journal is missing. Run by the delivery-lead at completion, or by hand for an audit. |

## Usage

All scripts take their inputs as flags — none assumes a fixed local
filesystem layout. Run any script with `--help` for its full flag list.

`python3 kaizen.py graph --path <graph-root> new <type> --title "..." --field key=value [--related ID ...]`

`python3 kaizen.py graph --path <graph-root> query --semantic "..." [--type T] [--domain D] [--status S]`

`python3 kaizen.py run --path <runs-root> init "<target>"` then `run advance --stage S --step T --role R --result RES`

`--path` on either subcommand defaults to `.kaizen/graph` / `.kaizen/runs` relative to the current directory; pass an absolute path when scripting against a project whose `workspace.map.yaml` records a different location. `--semantic` degrades to an empty result set (never raises) if no vector index has been built yet at `<graph-root>/../.vector/indexes` — build one with `update-vector-db.py` first, pointed at a `vector-sources.json` with a `"kind": "graph-node"` source rooted at the graph path (see `skills/init-workspace/SKILL.md`).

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

`python3 check-develop-run.py --journal <path> --process <path/to/commands/X.process.yaml>`

Exits non-zero when a sequence action has neither a journal entry nor a
recorded skip, or when a checkpoint has no recorded decision — the mechanical
completion evidence the delivery-lead cites before reporting a run completed.

## History

`update-vector-db.py`, `search-vector-db.py`, `find-references.py`, and
`remove-matching-content.py` are cross-platform Python ports of PowerShell
originals that used to live in a `scripts/` folder; that folder is gone now
(all its scripts were either ported here or, in the case of the one that
wasn't, removed with no replacement) and this folder is the sole copy.
