'use strict';

const path = require('path');
const lib = require('./lib');

function parseArgs(argv) {
  return {
    force: argv.includes('--force'),
    skipSkills: argv.includes('--skip-skills'),
  };
}

function main() {
  const { force, skipSkills } = parseArgs(process.argv.slice(2));
  const log = [];
  const push = (msg) => {
    log.push(msg);
    console.log(msg);
  };

  push('Project init — scaffolding agent infrastructure…');
  if (force) push('(--force: may overwrite scaffold files)');

  lib.ensureDir(path.join(lib.ROOT, 'docs', 'agents'));
  lib.ensureDir(path.join(lib.ROOT, 'docs', 'adr'));
  push('✓ Ensured docs/agents/ and docs/adr/');

  const isGitHub = lib.detectGitHubRemote();
  if (!isGitHub) {
    lib.ensureDir(path.join(lib.ROOT, '.scratch'));
    push('✓ Ensured .scratch/ (local markdown issue tracker)');
  }

  const trackerDoc = isGitHub ? lib.githubIssueTrackerDoc() : lib.localIssueTrackerDoc();
  const trackerSummary = isGitHub
    ? 'Issues live in GitHub Issues (`gh` CLI).'
    : 'Issues live as local markdown under `.scratch/`.';

  const trackerResult = lib.writeIfAllowed(
    lib.ISSUE_TRACKER_PATH,
    trackerDoc,
    force,
    'docs/agents/issue-tracker.md'
  );
  push(
    trackerResult.action === 'skipped'
      ? `· Skipped ${trackerResult.label} (exists; use --force to overwrite)`
      : `✓ Wrote ${trackerResult.label} (${isGitHub ? 'GitHub' : 'local markdown'})`
  );

  const domainResult = lib.writeIfAllowed(lib.DOMAIN_PATH, lib.domainDoc(), force, 'docs/agents/domain.md');
  push(
    domainResult.action === 'skipped'
      ? `· Skipped ${domainResult.label} (exists; use --force to overwrite)`
      : `✓ Wrote ${domainResult.label}`
  );

  const agentsAction = lib.ensureAgentsMd(force, trackerSummary);
  push(`✓ AGENTS.md ${agentsAction}`);

  if (!lib.exists(lib.YAML_PATH)) {
    lib.writeText(lib.YAML_PATH, lib.stubProjectInitYaml());
    push('✓ Created stub project-init.yaml');
  } else {
    const loaded = lib.loadProjectInit();
    if (loaded.ok && lib.yamlLooksFilled(loaded.data) && force) {
      push('· project-init.yaml looks filled — not overwriting even with --force (edit manually or delete first)');
    } else if (loaded.ok && lib.yamlLooksFilled(loaded.data)) {
      push('· Kept existing project-init.yaml (already has values)');
    } else if (force) {
      lib.writeText(lib.YAML_PATH, lib.stubProjectInitYaml());
      push('✓ Reset stub project-init.yaml (--force, was empty)');
    } else {
      push('· Kept project-init.yaml stub');
    }
  }

  if (!lib.exists(lib.README_PATH) || force) {
    const loaded = lib.loadProjectInit();
    const data = loaded.ok ? loaded.data : { status: 'init', tech_stack: 'TBD' };
    lib.writeText(lib.README_PATH, lib.generateReadme(data));
    push(force ? '✓ Synced README.md from project-init.yaml' : '✓ Wrote README.md');
  } else {
    push('· Skipped README.md (exists; use --force or npm run sync-readme)');
  }

  if (!lib.exists(lib.HANDOFF_PATH)) {
    push('· Note: docs/agents/handoff.md should be present in the template (skill handoff contract)');
  }

  // Skill installs
  const manifest = lib.loadManifest();
  const skillsRepo = lib.resolveSkillsRepo(manifest);
  const core = Array.isArray(manifest.core) ? manifest.core : [];

  push('');
  push('Skills (global ~/.agents/skills)…');

  if (skipSkills) {
    push('· Skipped skill installs (--skip-skills)');
  } else if (lib.isPlaceholderRepo(skillsRepo)) {
    push(`· Skills repo is a placeholder (${skillsRepo || 'unset'}).`);
    push('  Set SKILLS_REPO_URL=owner/repo (or edit skills-manifest.json) when your skills repo is published.');
    push('  Scaffold continues without failing.');
    for (const skill of core) {
      const present = lib.skillInstalled(skill);
      push(`  - ${skill}: ${present ? 'already installed locally' : 'not installed (repo unavailable)'}`);
    }
  } else {
    for (const skill of core) {
      if (lib.skillInstalled(skill)) {
        push(`  ✓ ${skill} (already installed)`);
        continue;
      }
      push(`  → Installing ${skillsRepo}@${skill}…`);
      const result = lib.tryInstallSkill(skillsRepo, skill);
      if (result.ok || lib.skillInstalled(skill)) {
        push(`  ✓ ${skill} installed`);
      } else {
        push(`  ✗ ${skill} failed to install (continuing).`);
        if (result.stderr) push(`    ${result.stderr.split('\n')[0]}`);
        push('    Scaffold is still usable; fix SKILLS_REPO_URL / publish skills, then re-run npm run init.');
      }
    }
  }

  push('');
  push('Next steps:');
  push('  1. Recommended (once per machine): npx skills@latest add mattpocock/skills -g');
  push('     In this template, skip /setup-matt-pocock-skills — see docs/agents/skill-setup.md');
  push('  2. Open this repo in your agent');
  push('  3. Run /project-init to fill project-init.yaml and sync the README');
  push('  4. Run npm run validate');
  push('  5. When status is ready-for-planning, run /feature-planning');
}

main();
