# ai-coding-package

Template for **project init**: agent infrastructure and required project decisions before any feature coding.

> `project-init.yaml` is the source of truth. After you fill it, regenerate this file (and editor rule files) with `python scripts/sync_readme.py` or `/project-init`.

## Initial setup

1. `pip install -e .`
2. **Recommended:** install Matt Pocock skills globally (once per machine):
   ```bash
   npx skills@latest add mattpocock/skills -g
   ```
   In this template, skip `/setup-matt-pocock-skills` — `python scripts/init.py` already writes tracker/domain docs.
3. Optionally set `SKILLS_REPO_URL` (or edit `skills-manifest.json`) if you have a published skills repo, then:
   ```bash
   python scripts/init.py
   ```
4. In your agent, run `/project-init` — fill `project-init.yaml` (including optional `agent_rules`), sync this README, validate, set `status: ready-for-planning`
5. Run `python scripts/validate.py`, then `/feature-planning` only when status is `ready-for-planning`

Full Path A/B detail, verify steps, and new-project notes: [`docs/agents/skill-setup.md`](docs/agents/skill-setup.md).

## What init sets up

- `docs/agents/` — issue tracker + domain defaults (replaces interactive Matt setup)
- `docs/adr/` — ADR folder for later domain modeling
- `AGENTS.md` — agent entrypoint
- `project-init.yaml` — required metadata + decisions (including optional `agent_rules`)
- Global skill pins from `skills-manifest.json` (when your skills repo is published)
- `.cursor/rules/project.mdc` and `.github/copilot-instructions.md` — generated when `agent_rules` is non-empty

## Commands

| Command | Purpose |
| --- | --- |
| `python scripts/init.py` | Scaffold dirs/docs, install missing skills |
| `python scripts/init.py --force` | Overwrite scaffold files (never clobbers filled YAML) |
| `python scripts/validate.py` | Schema + docs + skills checks |
| `python scripts/sync_readme.py` | Regenerate README and editor rule files from YAML |

See [`docs/agents/handoff.md`](docs/agents/handoff.md) for the full handoff contract.
