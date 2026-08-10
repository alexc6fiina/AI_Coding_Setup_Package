# ai-coding-package

Template for **project init**: agent infrastructure and required project decisions before any feature coding.

> `project-init.yaml` is the source of truth. After you fill it, regenerate this file with `npm run sync-readme` or `/project-init`.

## Initial setup

1. `npm install`
2. **Recommended:** install Matt Pocock skills globally (once per machine):
   ```bash
   npx skills@latest add mattpocock/skills -g
   ```
   In this template, skip `/setup-matt-pocock-skills` — `npm run init` already writes tracker/domain docs.
3. Optionally set `SKILLS_REPO_URL` (or edit `skills-manifest.json`) if you have a published skills repo, then:
   ```bash
   npm run init
   ```
4. In your agent, run `/project-init` — fill `project-init.yaml`, sync this README, validate, set `status: ready-for-planning`
5. Run `npm run validate`, then `/feature-planning` only when status is `ready-for-planning`

Full Path A/B detail, verify steps, and new-project notes: [`docs/agents/skill-setup.md`](docs/agents/skill-setup.md).

## What init sets up

- `docs/agents/` — issue tracker + domain defaults (replaces interactive Matt setup)
- `docs/adr/` — ADR folder for later domain modeling
- `AGENTS.md` — agent entrypoint
- `project-init.yaml` — required metadata + decisions
- Global skill pins from `skills-manifest.json` (when your skills repo is published)

## Commands

| Command | Purpose |
| --- | --- |
| `npm run init` | Scaffold dirs/docs, install missing skills |
| `npm run init -- --force` | Overwrite scaffold files (never clobbers filled YAML) |
| `npm run validate` | Schema + docs + skills checks |
| `npm run sync-readme` | Regenerate README from YAML |

See [`docs/agents/handoff.md`](docs/agents/handoff.md) for the full handoff contract.
