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
| `check-doc-quality-gates.py`  | `PreToolUse` hook (see `hooks/hooks.json`, matcher `Write\|Edit`) — mechanically enforces the two quality-gate checks answerable from the single edited file: the metadata audit (front matter present, `type`/`status` on the approved lists) and a per-file dangling-link check (active old-path search proxy). Only fires on Markdown inside a plugin repo, and excludes `skills/`, `agents/`, `commands/`, `bin/`, `hooks/`, `templates/`, `.agent/`, `.github/` plus the GitHub-convention filenames (`CONTRIBUTING.md`, `SECURITY.md`, `CODE_OF_CONDUCT.md`, `LICENSE.md`) — content that uses a different or no front-matter schema. `CHANGELOG.md` is exempt from the link check only. Fails open on any gap in the checker itself. `python3 check-doc-quality-gates.py --selftest`; not meant to be run by hand otherwise. |
| `deny-unauthorized-push.py`   | `PreToolUse` hook (matcher `Bash`) — denies any Bash command that would publish (push, or open/merge a pull request) unless a live, single-use approval marker exists for that exact repository and branch. Never special-cases a remote name, and never creates a marker itself. Built after an unauthorized publish on 2026-07-19, to turn a rule that was only ever prompted into a mechanical one. Not meant to be run by hand. |
| `guard-worktree-checkout.py`  | `PreToolUse` hook (matcher `Bash`) — denies a `git checkout`/`git switch` that would change the checked-out branch of a *shared primary checkout* already claimed by another live session, recommending an isolated `git worktree add` instead. File-restore forms (`git checkout -- path`) and linked worktrees are skipped. Claim marker: `<checkout>/.git/claude-agent-claim.json`, stale after `WORKTREE_GUARD_STALE_MINUTES` (default 30). `python3 guard-worktree-checkout.py --selftest`; not meant to be run by hand otherwise. |
| `push_approval.py`            | Shared library behind the publish gate: state-root resolution, repository/branch identification, and marker read/write/consume helpers — factored into one module so the deny path and the approve path cannot silently drift apart. Markers live under this plugin's *own* installed root, so their location never depends on the shape of the workspace being worked on. Not a CLI. |
| `approve-push.py`             | The only script permitted to create an approval marker, deliberately separate from the hook so that granting approval is an auditable act carrying its own `--note` explaining why. `python3 approve-push.py --repo <name> --branch <name> --note "<why>"`; `--repo`/`--branch` auto-detect from the current repository when omitted, but pass them explicitly whenever there is any doubt — a mismatch means the hook never finds the marker. |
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
