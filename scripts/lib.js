'use strict';

const fs = require('fs');
const path = require('path');
const os = require('os');
const { execSync, spawnSync } = require('child_process');
const yaml = require('js-yaml');

const ROOT = path.resolve(__dirname, '..');
const YAML_PATH = path.join(ROOT, 'project-init.yaml');
const MANIFEST_PATH = path.join(ROOT, 'skills-manifest.json');
const README_PATH = path.join(ROOT, 'README.md');
const AGENTS_PATH = path.join(ROOT, 'AGENTS.md');
const ISSUE_TRACKER_PATH = path.join(ROOT, 'docs', 'agents', 'issue-tracker.md');
const DOMAIN_PATH = path.join(ROOT, 'docs', 'agents', 'domain.md');
const HANDOFF_PATH = path.join(ROOT, 'docs', 'agents', 'handoff.md');

const ALLOWED_STATUSES = new Set(['init', 'ready-for-planning']);

function readText(filePath) {
  return fs.readFileSync(filePath, 'utf8');
}

function writeText(filePath, contents) {
  fs.mkdirSync(path.dirname(filePath), { recursive: true });
  fs.writeFileSync(filePath, contents, 'utf8');
}

function exists(filePath) {
  return fs.existsSync(filePath);
}

function ensureDir(dirPath) {
  fs.mkdirSync(dirPath, { recursive: true });
}

function loadManifest() {
  return JSON.parse(readText(MANIFEST_PATH));
}

function loadProjectInit() {
  if (!exists(YAML_PATH)) {
    return { ok: false, error: `Missing ${path.relative(ROOT, YAML_PATH)}` };
  }
  try {
    const data = yaml.load(readText(YAML_PATH)) || {};
    return { ok: true, data };
  } catch (err) {
    return { ok: false, error: `Invalid YAML in project-init.yaml: ${err.message}` };
  }
}

function isNonEmptyString(value) {
  return typeof value === 'string' && value.trim().length > 0;
}

function isStringArray(value) {
  return Array.isArray(value) && value.every((item) => typeof item === 'string');
}

function validateProjectInit(data) {
  const errors = [];

  for (const key of ['name', 'purpose', 'owner', 'problem']) {
    if (!isNonEmptyString(data[key])) {
      errors.push(`"${key}" must be a non-empty string`);
    }
  }

  if (!ALLOWED_STATUSES.has(data.status)) {
    errors.push(`"status" must be one of: ${[...ALLOWED_STATUSES].join(', ')}`);
  }

  if (!isStringArray(data.scope_in) || data.scope_in.length < 1) {
    errors.push('"scope_in" must be an array with at least one string');
  }

  if (data.scope_out !== undefined && data.scope_out !== null && !isStringArray(data.scope_out)) {
    errors.push('"scope_out" must be an array of strings when present');
  }

  if (!isStringArray(data.success_criteria) || data.success_criteria.length < 1) {
    errors.push('"success_criteria" must be an array with at least one string');
  }

  if (data.tech_stack === undefined || data.tech_stack === null) {
    errors.push('"tech_stack" is required (use "TBD" if undecided)');
  } else if (typeof data.tech_stack === 'string') {
    if (!data.tech_stack.trim()) {
      errors.push('"tech_stack" must be non-empty (use "TBD" if undecided)');
    }
  } else if (Array.isArray(data.tech_stack)) {
    if (data.tech_stack.length < 1 || !data.tech_stack.every((item) => isNonEmptyString(item))) {
      errors.push('"tech_stack" array must contain at least one non-empty string');
    }
  } else {
    errors.push('"tech_stack" must be a string or array of strings');
  }

  return errors;
}

function yamlLooksFilled(data) {
  return (
    isNonEmptyString(data.name) ||
    isNonEmptyString(data.purpose) ||
    isNonEmptyString(data.owner) ||
    isNonEmptyString(data.problem) ||
    (Array.isArray(data.scope_in) && data.scope_in.length > 0) ||
    (Array.isArray(data.success_criteria) && data.success_criteria.length > 0)
  );
}

function detectGitHubRemote() {
  try {
    const remotes = execSync('git remote -v', {
      cwd: ROOT,
      encoding: 'utf8',
      stdio: ['ignore', 'pipe', 'ignore'],
    });
    return /github\.com[:/]/i.test(remotes);
  } catch {
    return false;
  }
}

function skillsHome() {
  return path.join(os.homedir(), '.agents', 'skills');
}

function skillInstalled(skillName) {
  const skillDir = path.join(skillsHome(), skillName);
  return fs.existsSync(skillDir);
}

function resolveSkillsRepo(manifest) {
  const envKey = manifest.skillsRepoEnv || 'SKILLS_REPO_URL';
  const fromEnv = process.env[envKey] && process.env[envKey].trim();
  if (fromEnv) return fromEnv;
  return (manifest.skillsRepo || '').trim();
}

function isPlaceholderRepo(repo) {
  if (!repo) return true;
  return /YOUR_ORG|YOUR_SKILLS_REPO|example\.com|placeholder/i.test(repo);
}

function formatTechStack(techStack) {
  if (Array.isArray(techStack)) return techStack.map((item) => `- ${item}`).join('\n');
  return String(techStack);
}

function formatList(items) {
  if (!items || items.length === 0) return '_None listed._';
  return items.map((item) => `- ${item}`).join('\n');
}

function generateReadme(data) {
  const name = data.name || 'Project';
  const purpose = data.purpose || '_Not set yet._';
  const owner = data.owner || '_Not set yet._';
  const status = data.status || 'init';
  const problem = data.problem || '_Not set yet._';
  const scopeIn = formatList(data.scope_in);
  const scopeOut = formatList(data.scope_out);
  const success = formatList(data.success_criteria);
  const tech = data.tech_stack !== undefined ? formatTechStack(data.tech_stack) : 'TBD';

  return `# ${name}

> Generated from \`project-init.yaml\`. Edit the YAML (via \`/project-init\`) and run \`npm run sync-readme\` — do not treat this file as the source of truth.

## Overview

| Field | Value |
| --- | --- |
| **Purpose** | ${purpose} |
| **Owner** | ${owner} |
| **Status** | \`${status}\` |
| **Tech stack** | ${typeof tech === 'string' && !tech.includes('\n') ? tech : 'see below'} |

## Problem

${problem}

## Scope

### In scope

${scopeIn}

### Out of scope

${scopeOut}

## Success criteria

${success}

## Tech stack

${tech}

## Project init workflow

1. \`npm install\`
2. **Recommended:** \`npx skills@latest add mattpocock/skills -g\` (once per machine). In this template, skip \`/setup-matt-pocock-skills\`.
3. Optionally set \`SKILLS_REPO_URL\` (or edit \`skills-manifest.json\`), then \`npm run init\`
4. In your agent, run \`/project-init\` — fill \`project-init.yaml\`, sync this README, validate, set \`status: ready-for-planning\`
5. \`npm run validate\` — must pass before feature planning; run \`/feature-planning\` only when status is \`ready-for-planning\`

Full skill install detail: \`docs/agents/skill-setup.md\`. Handoff contract: \`docs/agents/handoff.md\`.
`;
}

function stubProjectInitYaml() {
  return `name: ""
purpose: ""
owner: ""
status: init
problem: ""
scope_in: []
scope_out: []
success_criteria: []
tech_stack: TBD
`;
}

function githubIssueTrackerDoc() {
  return `# Issue tracker: GitHub

Issues and specs for this repo live as GitHub issues. Use the \`gh\` CLI for all operations.

## Conventions

- **Create an issue**: \`gh issue create --title "..." --body "..."\`. Use a heredoc for multi-line bodies.
- **Read an issue**: \`gh issue view <number> --comments\`
- **List issues**: \`gh issue list --state open --json number,title,body,labels\`
- **Comment on an issue**: \`gh issue comment <number> --body "..."\`
- **Apply / remove labels**: \`gh issue edit <number> --add-label "..."\` / \`--remove-label "..."\`
- **Close**: \`gh issue close <number> --comment "..."\`

Infer the repo from \`git remote -v\` — \`gh\` does this automatically when run inside a clone.

## Pull requests as a triage surface

**PRs as a request surface: no.**

## When a skill says "publish to the issue tracker"

Create a GitHub issue.

## When a skill says "fetch the relevant ticket"

Run \`gh issue view <number> --comments\`.
`;
}

function localIssueTrackerDoc() {
  return `# Issue tracker: Local Markdown

Issues and specs for this repo live as markdown files in \`.scratch/\`.

## Conventions

- One feature per directory: \`.scratch/<feature-slug>/\`
- The spec is \`.scratch/<feature-slug>/spec.md\`
- Implementation issues are one file per ticket at \`.scratch/<feature-slug>/issues/<NN>-<slug>.md\`, numbered from \`01\`
- Comments and conversation history append under a \`## Comments\` heading

## When a skill says "publish to the issue tracker"

Create a new file under \`.scratch/<feature-slug>/\` (creating the directory if needed).

## When a skill says "fetch the relevant ticket"

Read the file at the referenced path.
`;
}

function domainDoc() {
  return `# Domain Docs

How the engineering skills should consume this repo's domain documentation when exploring the codebase.

## Before exploring, read these

- **\`CONTEXT.md\`** at the repo root (created lazily by domain-modeling when needed)
- **\`docs/adr/\`** — ADRs that touch the area you're about to work in

If these files don't exist yet, **proceed silently**. Don't flag their absence during project init; \`/domain-modeling\` creates them when terms or decisions are resolved.

## File structure

Single-context repo:

\`\`\`
/
├── CONTEXT.md
├── docs/adr/
└── docs/agents/
\`\`\`

## Use the glossary's vocabulary

When your output names a domain concept, use the term as defined in \`CONTEXT.md\`. Don't drift to synonyms the glossary explicitly avoids.
`;
}

function agentsSkillsBlock(trackerSummary) {
  return `## Agent skills

### Issue tracker

${trackerSummary} See \`docs/agents/issue-tracker.md\`.

### Domain docs

Single-context layout (\`CONTEXT.md\` + \`docs/adr/\`). See \`docs/agents/domain.md\`.

### Project init

1. Run \`npm run init\` for scaffold + skill installs.
2. Run \`/project-init\` to fill \`project-init.yaml\`, sync \`README.md\`, and set \`status: ready-for-planning\`.
3. Run \`npm run validate\` before \`/feature-planning\`.

Skill install (Matt global + pinned Path A/B): \`docs/agents/skill-setup.md\`. Pinned core skills: \`skills-manifest.json\`. Handoff rules: \`docs/agents/handoff.md\`.
`;
}

function ensureAgentsMd(force, trackerSummary) {
  const block = agentsSkillsBlock(trackerSummary);
  if (!exists(AGENTS_PATH) || force) {
    writeText(
      AGENTS_PATH,
      `# AGENTS.md

Guidance for coding agents working in this repository.

${block}`
    );
    return 'wrote';
  }

  const current = readText(AGENTS_PATH);
  const heading = '## Agent skills';
  const idx = current.indexOf(heading);
  if (idx === -1) {
    writeText(AGENTS_PATH, `${current.trimEnd()}\n\n${block}`);
    return 'appended';
  }

  // Replace existing Agent skills section through EOF or next ## at same level after it
  const after = current.slice(idx + heading.length);
  const nextHeading = after.search(/\n## /);
  const before = current.slice(0, idx);
  const rest = nextHeading === -1 ? '' : after.slice(nextHeading);
  writeText(AGENTS_PATH, `${before}${block.trimEnd()}\n${rest}`);
  return 'updated';
}

function writeIfAllowed(filePath, contents, force, label) {
  const already = exists(filePath);
  if (already && !force) {
    return { action: 'skipped', label };
  }
  writeText(filePath, contents);
  return { action: already ? 'overwrote' : 'wrote', label };
}

function tryInstallSkill(repo, skillName) {
  const spec = `${repo}@${skillName}`;
  const result = spawnSync('npx', ['skills', 'add', spec, '-g', '-y'], {
    cwd: ROOT,
    encoding: 'utf8',
    shell: true,
  });
  return {
    skill: skillName,
    spec,
    ok: result.status === 0,
    status: result.status,
    stdout: (result.stdout || '').trim(),
    stderr: (result.stderr || '').trim(),
  };
}

function readmeLooksSynced(data) {
  if (!exists(README_PATH) || !isNonEmptyString(data.name)) return false;
  const readme = readText(README_PATH);
  return readme.includes(`# ${data.name}`) && readme.includes(`\`${data.status}\``);
}

module.exports = {
  ROOT,
  YAML_PATH,
  MANIFEST_PATH,
  README_PATH,
  AGENTS_PATH,
  ISSUE_TRACKER_PATH,
  DOMAIN_PATH,
  HANDOFF_PATH,
  exists,
  ensureDir,
  writeText,
  readText,
  loadManifest,
  loadProjectInit,
  validateProjectInit,
  yamlLooksFilled,
  detectGitHubRemote,
  skillInstalled,
  resolveSkillsRepo,
  isPlaceholderRepo,
  generateReadme,
  stubProjectInitYaml,
  githubIssueTrackerDoc,
  localIssueTrackerDoc,
  domainDoc,
  ensureAgentsMd,
  writeIfAllowed,
  tryInstallSkill,
  readmeLooksSynced,
  skillsHome,
};
