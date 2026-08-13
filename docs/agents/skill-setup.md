# Skill setup guide

Core agent skills are **not** vendored in this template. They install globally into `~/.agents/skills`.

Install order matters: install **Matt Pocock skills first**, then pinned skills via `python scripts/init.py`, so overlapping skill names resolve to your pinned set for init/planning.

## Prerequisites

- Python 3.10+
- Node.js (only for `npx skills` installs)
- This template cloned (not ZIP)

## 1. Recommended: Matt Pocock skills (global)

Install [mattpocock/skills](https://github.com/mattpocock/skills) once per machine:

```bash
npx skills@latest add mattpocock/skills -g
```

Use the interactive picker for the skills and agents you want. Docs: https://www.skills.sh/mattpocock/skills

Skip this step if you already installed Matt’s skills globally on this machine.

### In this template: skip `/setup-matt-pocock-skills`

`python scripts/init.py` already configures what that setup skill would ask about:

- Issue tracker → `docs/agents/issue-tracker.md`
- Domain layout → `docs/agents/domain.md` (+ `CONTEXT.md` / `docs/adr/`)
- Agent entrypoint → `AGENTS.md`

Do **not** re-run `/setup-matt-pocock-skills` in repos based on this template unless you intend to overwrite those defaults.

In **other** projects (not this template), run `/setup-matt-pocock-skills` once per repo after installing Matt’s skills.

## 2. Pinned skills from your skills repo

Pinned names live in `skills-manifest.json`. Choose a path:

### Path A — skills repo ready

Point init at your published skills repo (`owner/repo`), then run init so missing pinned skills install (and overwrite overlapping Matt names).

**PowerShell:**

```powershell
$env:SKILLS_REPO_URL = "your-org/your-skills-repo"
python scripts/init.py
```

**bash:**

```bash
export SKILLS_REPO_URL="your-org/your-skills-repo"
python scripts/init.py
```

Or permanently replace the placeholder in `skills-manifest.json`:

```json
"skillsRepo": "your-org/your-skills-repo"
```

Init installs each missing core skill with:

```bash
npx skills add <owner/repo>@<skill-name> -g -y
```

Already-installed skills are skipped. Re-run is safe.

### Path B — placeholder only (skills repo not published yet)

If `skillsRepo` is still `YOUR_ORG/YOUR_SKILLS_REPO` and `SKILLS_REPO_URL` is unset:

```bash
python scripts/init.py
```

Scaffold still succeeds; pinned skills are not installed. `python scripts/validate.py` may warn about missing pinned skills — schema/docs checks can still pass.

When a skills repo is available later, set `SKILLS_REPO_URL` (or edit the manifest) and re-run `python scripts/init.py`.

### Skip skill installs

```bash
python scripts/init.py --skip-skills
```

## Core skills (v1)

Pinned in `skills-manifest.json`:

| Skill | Role |
| --- | --- |
| `project-init` | Interview, fill YAML, sync README, set `ready-for-planning` |
| `feature-planning` | Guard: refuse until validate + ready status |
| `domain-modeling` | Domain model / ADRs |
| `to-spec` | Spec from planning |
| `to-tickets` | Tickets from spec |
| `implement` | Implementation |
| `tdd` | Test-driven development |
| `code-review` | Review |
| `writing-for-agents` | Agent-facing docs |

## Verify

```bash
python scripts/validate.py
```

Install dir:

- Windows: `%USERPROFILE%\.agents\skills\<skill-name>`
- macOS/Linux: `~/.agents/skills/<skill-name>`

## After skills are installed

1. In your agent, run `/project-init`
2. Run `python scripts/validate.py`
3. When `project-init.yaml` has `status: ready-for-planning`, run `/feature-planning`

See [`handoff.md`](handoff.md) for the init ↔ planning contract.

## New projects on the same machine

Global skills are shared. For another clone of this template: run `pip install -e .` + `python scripts/init.py` (already-installed skills are skipped), skip the Matt install if you already did `-g` once, then run `/project-init` for that project’s YAML.
