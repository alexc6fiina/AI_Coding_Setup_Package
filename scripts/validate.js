'use strict';

const lib = require('./lib');

function main() {
  const errors = [];
  const warnings = [];

  console.log('Validating project init…');

  if (!lib.exists(lib.AGENTS_PATH)) {
    errors.push('Missing AGENTS.md — run npm run init');
  }

  if (!lib.exists(lib.ISSUE_TRACKER_PATH)) {
    errors.push('Missing docs/agents/issue-tracker.md — run npm run init');
  }

  if (!lib.exists(lib.DOMAIN_PATH)) {
    errors.push('Missing docs/agents/domain.md — run npm run init');
  }

  if (!lib.exists(lib.HANDOFF_PATH)) {
    warnings.push('Missing docs/agents/handoff.md (handoff contract for /project-init)');
  }

  const loaded = lib.loadProjectInit();
  if (!loaded.ok) {
    errors.push(loaded.error);
  } else {
    const schemaErrors = lib.validateProjectInit(loaded.data);
    errors.push(...schemaErrors);

    if (loaded.data.status === 'ready-for-planning' && schemaErrors.length === 0) {
      if (!lib.readmeLooksSynced(loaded.data)) {
        warnings.push(
          'README.md may be out of sync with project-init.yaml — run /project-init or npm run sync-readme'
        );
      }
    }
  }

  let manifest;
  try {
    manifest = lib.loadManifest();
  } catch (err) {
    errors.push(`Cannot read skills-manifest.json: ${err.message}`);
    manifest = null;
  }

  if (manifest) {
    const skillsRepo = lib.resolveSkillsRepo(manifest);
    const core = Array.isArray(manifest.core) ? manifest.core : [];
    const missing = core.filter((skill) => !lib.skillInstalled(skill));

    if (lib.isPlaceholderRepo(skillsRepo)) {
      if (missing.length > 0) {
        warnings.push(
          `Skills repo not published yet (${skillsRepo || 'unset'}); missing globally: ${missing.join(', ')}. ` +
            'Set SKILLS_REPO_URL and re-run npm run init. Schema/docs validation can still pass.'
        );
      }
    } else if (missing.length > 0) {
      errors.push(
        `Missing pinned skills in ${lib.skillsHome()}: ${missing.join(', ')}. Run npm run init`
      );
    }
  }

  for (const warning of warnings) {
    console.warn(`⚠ ${warning}`);
  }

  if (errors.length > 0) {
    console.error('');
    console.error('Validation failed:');
    for (const err of errors) {
      console.error(`  ✗ ${err}`);
    }
    process.exit(1);
  }

  console.log('✓ project-init.yaml schema OK');
  console.log('✓ Agent docs present (AGENTS.md, docs/agents/*)');
  if (manifest && !lib.isPlaceholderRepo(lib.resolveSkillsRepo(manifest))) {
    console.log('✓ Pinned core skills installed');
  } else {
    console.log('· Skills pin check skipped or warned (placeholder / partial install)');
  }
  console.log('');
  console.log('Validation passed.');

  if (loaded.ok && loaded.data.status !== 'ready-for-planning') {
    console.log(
      `Note: status is "${loaded.data.status}". /project-init should set status to ready-for-planning after a successful validate.`
    );
  }
}

main();
