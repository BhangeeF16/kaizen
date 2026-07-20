<!--
This file bundles the Backend competency as a real reference file inside the
`code-review` skill's own folder. Claude Code's live-injection (`` !`command` ``)
is single-pass, not recursive: it resolves only when scanned as part of the
top-level SKILL.md actually invoked as a skill, not when this file is merely
`cat`'d or `Read` from inside another already-injected file. `skills/code-review/SKILL.md`
does not depend on this file's own injection resolving — it injects
`competencies/backend.md`'s content directly in its own body. This file exists as
a real, independently useful bundled copy for anyone who opens it directly from a
shell (where the line below resolves normally). If you are an agent reading this
file's raw text via a Read tool call rather than a shell, read
`competencies/backend.md` directly instead, or read `skills/code-review/SKILL.md`,
which already contains the resolved content inline.
-->

!`cat "${CLAUDE_PLUGIN_ROOT}/competencies/backend.md"`
