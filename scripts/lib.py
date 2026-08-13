import json
import os
import re
import subprocess
import sys
from pathlib import Path

import yaml


def _configure_stdio():
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if reconfigure is None:
            continue
        try:
            reconfigure(encoding="utf-8", errors="replace")
        except (OSError, ValueError):
            pass


_configure_stdio()

ROOT = Path(__file__).resolve().parent.parent
YAML_PATH = ROOT / "project-init.yaml"
MANIFEST_PATH = ROOT / "skills-manifest.json"
README_PATH = ROOT / "README.md"
AGENTS_PATH = ROOT / "AGENTS.md"
ISSUE_TRACKER_PATH = ROOT / "docs" / "agents" / "issue-tracker.md"
DOMAIN_PATH = ROOT / "docs" / "agents" / "domain.md"
HANDOFF_PATH = ROOT / "docs" / "agents" / "handoff.md"
CURSOR_RULES_PATH = ROOT / ".cursor" / "rules" / "project.mdc"
COPILOT_INSTRUCTIONS_PATH = ROOT / ".github" / "copilot-instructions.md"

ALLOWED_STATUSES = {"init", "ready-for-planning"}


def read_text(file_path):
    return Path(file_path).read_text(encoding="utf-8")


def write_text(file_path, contents):
    path = Path(file_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(contents, encoding="utf-8")


def exists(file_path):
    return Path(file_path).exists()


def ensure_dir(dir_path):
    Path(dir_path).mkdir(parents=True, exist_ok=True)


def load_manifest():
    return json.loads(read_text(MANIFEST_PATH))


def load_project_init():
    if not exists(YAML_PATH):
        return {"ok": False, "error": f"Missing {os.path.relpath(YAML_PATH, ROOT)}"}
    try:
        data = yaml.safe_load(read_text(YAML_PATH)) or {}
        return {"ok": True, "data": data}
    except yaml.YAMLError as err:
        return {"ok": False, "error": f"Invalid YAML in project-init.yaml: {err}"}


def is_non_empty_string(value):
    return isinstance(value, str) and len(value.strip()) > 0


def is_string_array(value):
    return isinstance(value, list) and all(isinstance(item, str) for item in value)


def validate_project_init(data):
    errors = []

    for key in ["name", "purpose", "owner", "problem"]:
        if not is_non_empty_string(data.get(key)):
            errors.append(f'"{key}" must be a non-empty string')

    if data.get("status") not in ALLOWED_STATUSES:
        errors.append(f'"status" must be one of: {", ".join(sorted(ALLOWED_STATUSES))}')

    scope_in = data.get("scope_in")
    if not is_string_array(scope_in) or len(scope_in) < 1:
        errors.append('"scope_in" must be an array with at least one string')

    scope_out = data.get("scope_out")
    if scope_out is not None and not is_string_array(scope_out):
        errors.append('"scope_out" must be an array of strings when present')

    success_criteria = data.get("success_criteria")
    if not is_string_array(success_criteria) or len(success_criteria) < 1:
        errors.append('"success_criteria" must be an array with at least one string')

    agent_rules = data.get("agent_rules")
    if agent_rules is not None and not is_string_array(agent_rules):
        errors.append('"agent_rules" must be an array of strings when present')

    tech_stack = data.get("tech_stack")
    if tech_stack is None:
        errors.append('"tech_stack" is required (use "TBD" if undecided)')
    elif isinstance(tech_stack, str):
        if not tech_stack.strip():
            errors.append('"tech_stack" must be non-empty (use "TBD" if undecided)')
    elif isinstance(tech_stack, list):
        if len(tech_stack) < 1 or not all(is_non_empty_string(item) for item in tech_stack):
            errors.append('"tech_stack" array must contain at least one non-empty string')
    else:
        errors.append('"tech_stack" must be a string or array of strings')

    return errors


def yaml_looks_filled(data):
    return (
        is_non_empty_string(data.get("name"))
        or is_non_empty_string(data.get("purpose"))
        or is_non_empty_string(data.get("owner"))
        or is_non_empty_string(data.get("problem"))
        or (isinstance(data.get("scope_in"), list) and len(data.get("scope_in")) > 0)
        or (isinstance(data.get("success_criteria"), list) and len(data.get("success_criteria")) > 0)
    )


def detect_github_remote():
    try:
        result = subprocess.run(
            ["git", "remote", "-v"],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        if result.returncode != 0:
            return False
        return bool(re.search(r"github\.com[:/]", result.stdout, re.I))
    except OSError:
        return False


def skills_home():
    return Path.home() / ".agents" / "skills"


def skill_installed(skill_name):
    return (skills_home() / skill_name).exists()


def resolve_skills_repo(manifest):
    env_key = manifest.get("skillsRepoEnv") or "SKILLS_REPO_URL"
    from_env = os.environ.get(env_key, "").strip()
    if from_env:
        return from_env
    return (manifest.get("skillsRepo") or "").strip()


def is_placeholder_repo(repo):
    if not repo:
        return True
    return bool(re.search(r"YOUR_ORG|YOUR_SKILLS_REPO|example\.com|placeholder", repo, re.I))


def format_tech_stack(tech_stack):
    if isinstance(tech_stack, list):
        return "\n".join(f"- {item}" for item in tech_stack)
    return str(tech_stack)


def format_list(items):
    if not items:
        return "_None listed._"
    return "\n".join(f"- {item}" for item in items)


def generate_readme(data):
    name = data.get("name") or "Project"
    purpose = data.get("purpose") or "_Not set yet._"
    owner = data.get("owner") or "_Not set yet._"
    status = data.get("status") or "init"
    problem = data.get("problem") or "_Not set yet._"
    scope_in = format_list(data.get("scope_in"))
    scope_out = format_list(data.get("scope_out"))
    success = format_list(data.get("success_criteria"))
    agent_rules = format_list(data.get("agent_rules"))
    tech = format_tech_stack(data["tech_stack"]) if "tech_stack" in data and data["tech_stack"] is not None else "TBD"
    tech_overview = tech if isinstance(tech, str) and "\n" not in tech else "see below"

    return f"""# {name}

> Generated from `project-init.yaml`. Edit the YAML (via `/project-init`) and run `python scripts/sync_readme.py` — do not treat this file as the source of truth.

## Overview

| Field | Value |
| --- | --- |
| **Purpose** | {purpose} |
| **Owner** | {owner} |
| **Status** | `{status}` |
| **Tech stack** | {tech_overview} |

## Problem

{problem}

## Scope

### In scope

{scope_in}

### Out of scope

{scope_out}

## Success criteria

{success}

## Tech stack

{tech}

## Agent rules

{agent_rules}

Always-apply copies live in `.cursor/rules/project.mdc` (Cursor) and `.github/copilot-instructions.md` (VS Code Copilot). Edit `agent_rules` in `project-init.yaml` and run `python scripts/sync_readme.py`.

## Project init workflow

1. `pip install -e .`
2. **Recommended:** `npx skills@latest add mattpocock/skills -g` (once per machine). In this template, skip `/setup-matt-pocock-skills`.
3. Optionally set `SKILLS_REPO_URL` (or edit `skills-manifest.json`), then `python scripts/init.py`
4. In your agent, run `/project-init` — fill `project-init.yaml`, sync this README, validate, set `status: ready-for-planning`
5. `python scripts/validate.py` — must pass before feature planning; run `/feature-planning` only when status is `ready-for-planning`

Full skill install detail: `docs/agents/skill-setup.md`. Handoff contract: `docs/agents/handoff.md`.
"""


def generate_cursor_rules(rules):
    bullets = "\n".join(f"- {item}" for item in rules)
    return f"""---
description: Project agent rules from project-init.yaml
alwaysApply: true
---

# Project rules

{bullets}
"""


def generate_copilot_instructions(rules):
    bullets = "\n".join(f"- {item}" for item in rules)
    return f"""# Project rules

These instructions are generated from `project-init.yaml` (`agent_rules`). Edit the YAML and run `python scripts/sync_readme.py`.

{bullets}
"""


def sync_agent_rules(data):
    rules = data.get("agent_rules")
    if not rules:
        return {"action": "skipped"}
    write_text(CURSOR_RULES_PATH, generate_cursor_rules(rules))
    write_text(COPILOT_INSTRUCTIONS_PATH, generate_copilot_instructions(rules))
    return {"action": "wrote"}


def stub_project_init_yaml():
    return """name: ""
purpose: ""
owner: ""
status: init
problem: ""
scope_in: []
scope_out: []
success_criteria: []
tech_stack: TBD
agent_rules: []
"""


def github_issue_tracker_doc():
    return """# Issue tracker: GitHub

Issues and specs for this repo live as GitHub issues. Use the `gh` CLI for all operations.

## Conventions

- **Create an issue**: `gh issue create --title "..." --body "..."`. Use a heredoc for multi-line bodies.
- **Read an issue**: `gh issue view <number> --comments`
- **List issues**: `gh issue list --state open --json number,title,body,labels`
- **Comment on an issue**: `gh issue comment <number> --body "..."`
- **Apply / remove labels**: `gh issue edit <number> --add-label "..."` / `--remove-label "..."`
- **Close**: `gh issue close <number> --comment "..."`

Infer the repo from `git remote -v` — `gh` does this automatically when run inside a clone.

## Pull requests as a triage surface

**PRs as a request surface: no.**

## When a skill says "publish to the issue tracker"

Create a GitHub issue.

## When a skill says "fetch the relevant ticket"

Run `gh issue view <number> --comments`.
"""


def local_issue_tracker_doc():
    return """# Issue tracker: Local Markdown

Issues and specs for this repo live as markdown files in `.scratch/`.

## Conventions

- One feature per directory: `.scratch/<feature-slug>/`
- The spec is `.scratch/<feature-slug>/spec.md`
- Implementation issues are one file per ticket at `.scratch/<feature-slug>/issues/<NN>-<slug>.md`, numbered from `01`
- Comments and conversation history append under a `## Comments` heading

## When a skill says "publish to the issue tracker"

Create a new file under `.scratch/<feature-slug>/` (creating the directory if needed).

## When a skill says "fetch the relevant ticket"

Read the file at the referenced path.
"""


def domain_doc():
    return """# Domain Docs

How the engineering skills should consume this repo's domain documentation when exploring the codebase.

## Before exploring, read these

- **`CONTEXT.md`** at the repo root (created lazily by domain-modeling when needed)
- **`docs/adr/`** — ADRs that touch the area you're about to work in

If these files don't exist yet, **proceed silently**. Don't flag their absence during project init; `/domain-modeling` creates them when terms or decisions are resolved.

## File structure

Single-context repo:

```
/
├── CONTEXT.md
├── docs/adr/
└── docs/agents/
```

## Use the glossary's vocabulary

When your output names a domain concept, use the term as defined in `CONTEXT.md`. Don't drift to synonyms the glossary explicitly avoids.
"""


def agents_skills_block(tracker_summary):
    return f"""## Agent skills

### Issue tracker

{tracker_summary} See `docs/agents/issue-tracker.md`.

### Domain docs

Single-context layout (`CONTEXT.md` + `docs/adr/`). See `docs/agents/domain.md`.

### Project rules

Agent coding rules from `project-init.yaml` (`agent_rules`). Synced into `.cursor/rules/` (Cursor) and `.github/copilot-instructions.md` (VS Code Copilot).

### Project init

1. Run `python scripts/init.py` for scaffold + skill installs.
2. Run `/project-init` to fill `project-init.yaml`, sync `README.md`, and set `status: ready-for-planning`.
3. Run `python scripts/validate.py` before `/feature-planning`.

Skill install (Matt global + pinned Path A/B): `docs/agents/skill-setup.md`. Pinned core skills: `skills-manifest.json`. Handoff rules: `docs/agents/handoff.md`.
"""


def ensure_agents_md(force, tracker_summary):
    block = agents_skills_block(tracker_summary)
    if not exists(AGENTS_PATH) or force:
        write_text(
            AGENTS_PATH,
            f"""# AGENTS.md

Guidance for coding agents working in this repository.

{block}""",
        )
        return "wrote"

    current = read_text(AGENTS_PATH)
    heading = "## Agent skills"
    idx = current.find(heading)
    if idx == -1:
        write_text(AGENTS_PATH, f"{current.rstrip()}\n\n{block}")
        return "appended"

    after = current[idx + len(heading) :]
    match = re.search(r"\n## ", after)
    before = current[:idx]
    rest = "" if match is None else after[match.start() :]
    write_text(AGENTS_PATH, f"{before}{block.rstrip()}\n{rest}")
    return "updated"


def write_if_allowed(file_path, contents, force, label):
    already = exists(file_path)
    if already and not force:
        return {"action": "skipped", "label": label}
    write_text(file_path, contents)
    return {"action": "overwrote" if already else "wrote", "label": label}


def try_install_skill(repo, skill_name):
    spec = f"{repo}@{skill_name}"
    result = subprocess.run(
        ["npx", "skills", "add", spec, "-g", "-y"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        shell=True,
    )
    return {
        "skill": skill_name,
        "spec": spec,
        "ok": result.returncode == 0,
        "status": result.returncode,
        "stdout": (result.stdout or "").strip(),
        "stderr": (result.stderr or "").strip(),
    }


def readme_looks_synced(data):
    if not exists(README_PATH) or not is_non_empty_string(data.get("name")):
        return False
    readme = read_text(README_PATH)
    return f"# {data['name']}" in readme and f"`{data['status']}`" in readme
