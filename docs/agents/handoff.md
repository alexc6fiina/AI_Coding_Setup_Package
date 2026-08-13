# Project init ↔ feature planning handoff

This document is the contract for the future skills repo (`project-init` and `feature-planning` skills). The Python scripts in this template are the mechanical source of truth for scaffolding and validation.

## Source of truth

| Artifact | Role |
| --- | --- |
| `project-init.yaml` | **Source of truth** for project metadata and init decisions |
| `README.md` | Generated/synced view of the YAML (never edit as authority) |
| `.cursor/rules/project.mdc` | Generated always-apply Cursor rules from `agent_rules` |
| `.github/copilot-instructions.md` | Generated VS Code Copilot instructions from `agent_rules` |
| `skills-manifest.json` | Pins core skill names + skills repo locator |
| `docs/agents/issue-tracker.md` | Where tickets live (written by `python scripts/init.py`) |
| `docs/agents/domain.md` | Domain doc layout (single-context) |
| `AGENTS.md` | Agent entrypoint + skills block |

## `project-init.yaml` schema

```yaml
name: ""              # required, non-empty
purpose: ""           # required, one-line
owner: ""             # required
status: init          # init | ready-for-planning
problem: ""           # required
scope_in: []          # required, ≥1 item
scope_out: []         # optional
success_criteria: []  # required, ≥1 item
tech_stack: TBD       # string or list; TBD allowed through init
agent_rules: []       # optional; always-apply agent coding rules
```

Validation is implemented in `scripts/validate.py` (`python scripts/validate.py`). It does **not** flip `status`.

## README sync contract

`/project-init` (skills repo) must:

1. Interview the user and write `project-init.yaml`
2. Run `python scripts/validate.py`
3. On success, set `status: ready-for-planning` in the YAML
4. Regenerate `README.md` from the YAML, and sync editor rule files from `agent_rules`

Local equivalent without the skill: edit YAML, then `python scripts/sync_readme.py`, then `python scripts/validate.py`. The generator lives in `scripts/lib.py` (`generate_readme`, `sync_agent_rules`) and is also used by `python scripts/sync_readme.py`.

Required README sections (produced by the generator):

- Title = `name`
- Overview table: purpose, owner, status, tech stack
- Problem
- Scope in / Scope out
- Success criteria
- Tech stack
- Agent rules
- Project init workflow reminder

## `/project-init` skill responsibilities

- Fill required YAML fields (do not leave empty strings / empty required arrays)
- Allow `tech_stack: TBD`
- Interview for `agent_rules` (conventions and must-dos; phrase prohibitions as positive rules). Empty `[]` is allowed
- Sync README and editor rule files after validate passes (`.cursor/rules/project.mdc`, `.github/copilot-instructions.md`). Skip those files when `agent_rules` is empty
- Set `status: ready-for-planning` only after validate passes
- Point the user at `/feature-planning` next

## `/feature-planning` skill (guard stub)

Before any planning or coding work:

1. Run `python scripts/validate.py`
2. Load `project-init.yaml` and require `status: ready-for-planning`
3. If either check fails: **refuse**, tell the user to finish `/project-init`, and stop
4. If both pass: acknowledge handoff and proceed with feature planning (full workflow may be implemented later)

## Skills install

Developer-facing install guide (Matt global + Path A/B): [`skill-setup.md`](skill-setup.md).

- Manifest: `skills-manifest.json`
- Install target: `~/.agents/skills` (global)
- Locator: `SKILLS_REPO_URL` env var overrides `skillsRepo` in the manifest
- Until the skills repo is published, `skillsRepo` stays a placeholder (`YOUR_ORG/YOUR_SKILLS_REPO`); `python scripts/init.py` **degrades gracefully** and does not fail the scaffold
- Recommended order: Matt Pocock skills (`npx skills@latest add mattpocock/skills -g`) first, then pinned skills via init (pinned wins name overlaps)

Core pins (v1):

- `project-init`
- `feature-planning`
- `domain-modeling`
- `to-spec`
- `to-tickets`
- `implement`
- `tdd`
- `code-review`
- `writing-for-agents`

## Idempotency

- `python scripts/init.py` is safe to re-run: creates missing files, installs missing skills
- `--force` overwrites scaffold docs / README / empty YAML stub
- Filled `project-init.yaml` is never clobbered by init (even with `--force`)
