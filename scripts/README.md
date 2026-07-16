---
id: GUIDE-SCRIPTS-README
title: "[GUIDE] Scripts"
type: GUIDE
status: Approved
owner: Documentation Steward
priority: Medium
tags:
  - documentation
  - tooling
depends_on:
  - ../AGENTS.md
related:
  - ../governance/agent-conduct.md
last_updated: 2026-07-16
---

# Scripts

Reusable, portable maintenance scripts for this knowledge base (vector index maintenance, and future link-validation/markdown-lint/dead-link-detection tooling). Scripts here must stay generic — no hardcoded project-specific paths; callers supply source roots and output paths as parameters. This is distinct from [Tooling](../tooling/README.md), which holds the Python `orchestrate` conductor that executes the process/stage rulebook itself.

## Index

| Script                    | Purpose                                                                                    |
| -------------------------- | ------------------------------------------------------------------------------------------- |
| `update-vector-db.ps1`     | Builds/refreshes a local search index from a set of source-root folders (paths supplied by the caller). |
| `search-vector-db.ps1`     | Searches a previously built local search index.                                             |
| `find-references.ps1`      | Scans a folder for literal terms across Markdown/YAML files — use before deleting a file, retiring a concept, or removing a hardcoded sibling-repo name/path, to confirm every reference is found. |
| `remove-matching-content.ps1` | Removes content matching a regex pattern across Markdown/YAML files, at a selectable granularity (whole line, substring, sentence, paragraph, section, table row, or YAML key) — use to bulk-remove a retired sentence, bullet, section, or table row in one pass instead of editing file by file. Structural safeguards (front matter/code-fence protection, YAML re-validation when `powershell-yaml` is installed, a clean-git-tree write guard) keep it from leaving corrupted documents behind. |

## Usage

All scripts take their inputs as parameters — none assumes a fixed local filesystem layout.

`find-references.ps1 -Root <path> -Terms <string[]> [-Extensions ".md",".yaml"] [-ExcludedSegments "\.git\","\.obsidian\"]`

Reports every matching file, with line numbers and the matched line text, grouped by file. Use it, for example, to confirm no dangling references remain to a just-deleted file, a retired competency, or a hardcoded sibling-repo name before finishing a cleanup pass:

`./find-references.ps1 -Root . -Terms "old-sibling-repo-name"`

`remove-matching-content.ps1 -Root <path> -Pattern <regex> [-Mode Line|Substring|Sentence|Paragraph|Section|TableRow|YamlProperty] [-Extensions ".md",".yaml"] [-ExcludedSegments "\.git\","\.obsidian\"] [-IncludeCodeBlocks] [-IncludeFrontMatter] [-Preview] [-AllowDirty] [-WhatIf]`

Removes content matching `-Pattern` (case-insensitive regex) at the granularity chosen by `-Mode` and reports what changed per file. Run with `-WhatIf` first, or add `-Preview` to see a per-line diff before anything is written. Modes:

- `Line` (default) — delete every whole line that matches; matches the original behavior of this script.
- `Substring` — delete only the matched text within a line, leaving the rest of the line intact.
- `Sentence` — delete only the sentence(s) within a line that match (naive `.!?` splitting; best-effort).
- `Paragraph` — delete a whole blank-line-delimited paragraph if any line in it matches.
- `Section` — delete a Markdown heading and its body if the heading or its direct body text matches; nested subsections are only pulled in when their own ancestor section is what matched.
- `TableRow` — delete only matching data rows from a Markdown table, keeping the header and separator row intact.
- `YamlProperty` — delete a matching key (and its nested block) from YAML front matter or a `.yaml`/`.yml` file. Edits are still spliced in as text (so comments and formatting elsewhere in the file survive), but when the [`powershell-yaml`](https://www.powershellgallery.com/packages/powershell-yaml) module is installed, the affected block is re-parsed after the edit and the write is refused if the result would no longer be valid YAML (e.g. deleting an anchor that another key still references via `<<: *anchor`).

YAML front matter and fenced code blocks are never touched by any mode unless `-IncludeFrontMatter` / `-IncludeCodeBlocks` is passed. `Paragraph` mode skips (and warns on) a paragraph that overlaps a protected region rather than partially deleting it, and `TableRow` mode warns if a table would be left with zero data rows — review those warnings before trusting the result. Writing (anything other than `-WhatIf`/`-Preview`-only runs) requires a clean git working tree under `-Root` unless `-AllowDirty` is passed, so a bad run is one `git checkout` away from undone. Always run `find-references.ps1` afterward and review affected files for structural residue this tool can't detect on its own (e.g. a table row referencing a row this run just deleted):

`./remove-matching-content.ps1 -Root . -Pattern "owned by whatever (repository|process)" -Preview -WhatIf`

`./remove-matching-content.ps1 -Root . -Pattern "^retired-key$" -Mode YamlProperty -Preview -WhatIf`

`update-vector-db.ps1 -IndexDir <path> -SourcesConfig <path to JSON> [-ChunkSize 2400] [-Overlap 300]`

`-SourcesConfig` points at a JSON file shaped like:

```json
{
  "excludedSegments": ["\\bin\\", "\\obj\\"],
  "sources": [
    { "root": "C:\\path\\to\\some\\repo", "kind": "example-kind", "alias": "@example-repo", "extensions": [".md", ".yaml"] }
  ]
}
```

Each `sources` entry is indexed independently: `root` is the absolute folder to scan, `extensions` filters which files count, `kind` tags the resulting chunks for `-Kind` filtering at search time, and `alias` replaces the physical root in stored paths so the index stays portable across machines. A missing `root` is skipped with a warning, not a failure.

`search-vector-db.ps1 -Query "..." -IndexDir <path> [-Top 8] [-Kind <kind>]`

`-IndexDir` must point at a folder previously written by `update-vector-db.ps1`.

The config file and the generated `indexes/` output are both project-specific and machine-local — they do not live in this repository. See [Agent Conduct](../governance/agent-conduct.md#use-scripts-where-you-can) for when to prefer a script over manual reasoning.
