<!--
This file bundles the Backend competency as a real reference file inside the
`implementation` skill's own folder, matching the `init-workspace` skill's
precedent of bundling supporting files under `templates/` rather than assuming
they live elsewhere, and matching `skills/design/references/`'s own precedent
from this migration's Milestone 1.

Mechanism note: the line below is a Claude Code live-injection directive
(`` !`command` ``). That syntax is resolved by Claude Code's own dynamic-content
substitution ONLY when it is scanned as part of the top-level SKILL.md file that is
actually being invoked as a skill — it is a single pass, not a recursive one, so it
does NOT re-resolve when this file is merely `cat`'d or `Read` from inside another
already-injected file. Concretely: `skills/implementation/SKILL.md` does not rely on
this file resolving — it injects `competencies/backend.md`'s content directly in its
own body. This file exists as a real, independently useful bundled copy of the same
source for anyone who opens it directly from a shell (where the line below resolves
normally) or who wants a stable path to the Backend competency without reading the
whole implementation skill. If you are an agent reading this file's raw text via a
Read tool call rather than a shell, you will see the literal injection syntax below,
not resolved content — read `competencies/backend.md` directly instead, or read
`skills/implementation/SKILL.md`, which already contains the resolved content inline.
-->

!`cat "${CLAUDE_PLUGIN_ROOT}/competencies/backend.md"`
