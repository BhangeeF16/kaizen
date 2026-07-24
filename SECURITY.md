# Security Policy

## Reporting a Vulnerability

Please **do not** open a public issue for a security vulnerability. Instead, use GitHub's private reporting flow:

1. Go to this repository's **Security** tab.
2. Click **Report a vulnerability**.
3. Describe the issue: what's affected, how to reproduce it, and its potential impact.

This opens a private advisory visible only to maintainers until a fix is ready. You'll get a response acknowledging the report, and credit in the eventual advisory unless you ask not to be named.

## Scope

kaizen is a Claude Code plugin: commands, agent personas, skills, and a small set of Python hooks (`bin/*.py`) that run automatically on certain tool calls (`PreToolUse`/`SessionStart`) inside a Claude Code session. Security-relevant surface area specific to this plugin includes:

- The push/PR-approval hooks (`deny-unauthorized-push.py`, `approve-push.py`, `push_approval.py`) — anything that would let an unauthorized `git push`, `gh pr create`, or `gh pr merge` slip through the marker-based approval gate.
- The worktree-checkout guard (`guard-worktree-checkout.py`) — anything that would let it fail to detect a real collision, or misidentify a directory as a primary checkout vs. a linked worktree.
- The knowledge-search steering and documentation-quality hooks (`steer-knowledge-search.py`, `check-doc-quality-gates.py`) — a bypass that lets restricted content leak through unintended, or a false-positive/false-negative severe enough to be a real trust issue rather than a usability one.
- Anything that would let a hook execute arbitrary code from untrusted input (a crafted tool-call payload, a crafted `.agent/workspace.map.yaml`, or similar) beyond what it's designed to read.

Ordinary bugs that aren't security-relevant (a skill giving bad advice, a persona missing a rule, a broken doc link) belong in a regular GitHub issue, not a security report.

## Supported Versions

This project does not yet maintain multiple concurrent release branches. Security fixes land on the latest version on `main`; there is no backport policy until a versioning scheme with multiple supported lines exists.
