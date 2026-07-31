# bin

Executables bundled with the plugin. Anything placed here is available on the
command line to every skill and hook this plugin defines, the same way a
program installed on your PATH is available from any terminal.

## Index

| Script                       | Purpose                                                                                    |
| ----------------------------- | ------------------------------------------------------------------------------------------- |
| `kaizen.py`                   | The CLI for the graph-native knowledge layer and run workspaces — thin argparse dispatcher over `kaizen_graph.py` (`graph` verbs) and `kaizen_run.py` (`run` verbs). No business logic lives in this file; run `python3 kaizen.py --help` or `python3 kaizen.py --selftest` (temp-dir smoke test of the dispatcher itself). |
| `kaizen_graph.py`             | Graph-native knowledge layer library: allocates ids, reads/writes `graph/nodes/<TYPE>/<ID>.md`, rebuilds `graph/index.json`/`graph/edges.jsonl`, and enforces the one-way rule that graph nodes may never reference a run workspace. `python3 kaizen_graph.py --selftest`. |
| `kaizen_run.py`               | Run-workspace library: scaffolds `.kaizen/runs/<run-id>/` (the six stage subfolders, `run.yaml`, `journal.md`), advances/reads `run.yaml`'s six-field contract, and merges graph node ids into `discovery/manifest.yaml`. `python3 kaizen_run.py --selftest`. |
| `session-start-nudge.py`      | `SessionStart` hook command (see `hooks/hooks.json`) — prints a short nudge toward the `init-workspace` skill when neither `.kaizen/workspace.map.yaml` nor a legacy `.agent/workspace.map.yaml` exists yet for the current project. Not meant to be run by hand. |
| `check-doc-quality-gates.py`  | `PreToolUse` hook (see `hooks/hooks.json`, matcher `Write\|Edit`) — mechanically enforces the checkable subset of the quality gates: the metadata audit (front matter present, `type`/`status` on the approved lists), manifest path validation (every `$root/...` value in a `*.manifest.yaml` resolves), and a per-file dangling-link check (active old-path search proxy). Excludes `skills/`, `agents/`, `bin/`, `hooks/`, `.agent/`, and `templates/` — plugin-native or bundled-template content this standard doesn't govern. Not meant to be run by hand. |
| `check-develop-run.py`        | Mechanical run checker for the flattened commands — the scriptable half of the `evidence-verification` skill's completion check. Given a run-journal file and a `commands/*.process.yaml`, reports which sequence actions were dispatched/skipped, which checkpoints recorded a decision, and what the journal is missing. Run by the delivery-lead at completion, or by hand for an audit. |

## Usage

All scripts take their inputs as flags — none assumes a fixed local
filesystem layout. Run any script with `--help` for its full flag list.

`python3 kaizen.py graph --path <graph-root> new <type> --title "..." --field key=value [--related ID ...]`

`python3 kaizen.py graph --path <graph-root> query [--type T] [--domain D] [--status S]`

`python3 kaizen.py run --path <runs-root> init "<target>"` then `run advance --stage S --step T --role R --result RES`

`--path` on either subcommand defaults to `.kaizen/graph` / `.kaizen/runs` relative to the current directory; pass an absolute path when scripting against a project whose `workspace.map.yaml` records a different location.

Searching the knowledge base needs no bundled script: `Grep` (ripgrep) over
the graph path covers it, and `graph/index.json` carries every node's id,
type, title, and status for structured filtering.

`python3 check-develop-run.py --journal <path> --process <path/to/commands/X.process.yaml>`

Exits non-zero when a sequence action has neither a journal entry nor a
recorded skip, or when a checkpoint has no recorded decision — the mechanical
completion evidence the delivery-lead cites before reporting a run completed.
