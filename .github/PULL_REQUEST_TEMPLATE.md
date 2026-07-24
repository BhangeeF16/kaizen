## What changed and why

<!-- The "why" matters more than the "what" — a reviewer needs the reasoning, not just the diff. -->

## Checklist

- [ ] Read [CONTRIBUTING.md](../CONTRIBUTING.md) — this change doesn't hardcode a specific product's name, folder layout, or business logic.
- [ ] If a hook script (`bin/*.py`) changed, it was smoke-tested directly with a representative stdin payload.
- [ ] If a concept was retired (renamed/removed), `python3 bin/find-references.py --root . --terms "<old-name>"` comes back empty outside historical `CHANGELOG.md` entries.
- [ ] `CHANGELOG.md` has a dated entry for this change.
- [ ] `claude plugin validate .` passes (or the failure is explained below).

## Related issue

<!-- Closes #, or "none" -->
