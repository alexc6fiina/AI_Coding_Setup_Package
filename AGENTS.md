# AGENTS.md

Guidance for coding agents working in this repository.

## Agent skills

### Issue tracker

Issues live as local markdown under `.scratch/`. See `docs/agents/issue-tracker.md`.

### Domain docs

Single-context layout (`CONTEXT.md` + `docs/adr/`). See `docs/agents/domain.md`.

### Project rules

Agent coding rules from `project-init.yaml` (`agent_rules`). Synced into `.cursor/rules/` (Cursor) and `.github/copilot-instructions.md` (VS Code Copilot).

### Project init

1. Run `python scripts/init.py` for scaffold + skill installs.
2. Run `/project-init` to fill `project-init.yaml`, sync `README.md`, and set `status: ready-for-planning`.
3. Run `python scripts/validate.py` before `/feature-planning`.

Skill install (Matt global + pinned Path A/B): `docs/agents/skill-setup.md`. Pinned core skills: `skills-manifest.json`. Handoff rules: `docs/agents/handoff.md`.
