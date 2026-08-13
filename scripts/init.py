import argparse
import sys

import lib


def parse_args(argv):
    parser = argparse.ArgumentParser(description="Scaffold agent infrastructure and install pinned skills.")
    parser.add_argument("--force", action="store_true", help="Overwrite scaffold files")
    parser.add_argument("--skip-skills", action="store_true", help="Skip skill installs")
    return parser.parse_args(argv)


def main(argv=None):
    args = parse_args(sys.argv[1:] if argv is None else argv)
    force = args.force
    skip_skills = args.skip_skills
    log = []

    def push(msg):
        log.append(msg)
        print(msg)

    push("Project init — scaffolding agent infrastructure…")
    if force:
        push("(--force: may overwrite scaffold files)")

    lib.ensure_dir(lib.ROOT / "docs" / "agents")
    lib.ensure_dir(lib.ROOT / "docs" / "adr")
    push("✓ Ensured docs/agents/ and docs/adr/")

    is_github = lib.detect_github_remote()
    if not is_github:
        lib.ensure_dir(lib.ROOT / ".scratch")
        push("✓ Ensured .scratch/ (local markdown issue tracker)")

    tracker_doc = lib.github_issue_tracker_doc() if is_github else lib.local_issue_tracker_doc()
    tracker_summary = (
        "Issues live in GitHub Issues (`gh` CLI)."
        if is_github
        else "Issues live as local markdown under `.scratch/`."
    )

    tracker_result = lib.write_if_allowed(
        lib.ISSUE_TRACKER_PATH,
        tracker_doc,
        force,
        "docs/agents/issue-tracker.md",
    )
    if tracker_result["action"] == "skipped":
        push(f"· Skipped {tracker_result['label']} (exists; use --force to overwrite)")
    else:
        kind = "GitHub" if is_github else "local markdown"
        push(f"✓ Wrote {tracker_result['label']} ({kind})")

    domain_result = lib.write_if_allowed(
        lib.DOMAIN_PATH, lib.domain_doc(), force, "docs/agents/domain.md"
    )
    if domain_result["action"] == "skipped":
        push(f"· Skipped {domain_result['label']} (exists; use --force to overwrite)")
    else:
        push(f"✓ Wrote {domain_result['label']}")

    agents_action = lib.ensure_agents_md(force, tracker_summary)
    push(f"✓ AGENTS.md {agents_action}")

    if not lib.exists(lib.YAML_PATH):
        lib.write_text(lib.YAML_PATH, lib.stub_project_init_yaml())
        push("✓ Created stub project-init.yaml")
    else:
        loaded = lib.load_project_init()
        if loaded["ok"] and lib.yaml_looks_filled(loaded["data"]) and force:
            push(
                "· project-init.yaml looks filled — not overwriting even with --force (edit manually or delete first)"
            )
        elif loaded["ok"] and lib.yaml_looks_filled(loaded["data"]):
            push("· Kept existing project-init.yaml (already has values)")
        elif force:
            lib.write_text(lib.YAML_PATH, lib.stub_project_init_yaml())
            push("✓ Reset stub project-init.yaml (--force, was empty)")
        else:
            push("· Kept project-init.yaml stub")

    if not lib.exists(lib.README_PATH) or force:
        loaded = lib.load_project_init()
        data = loaded["data"] if loaded["ok"] else {"status": "init", "tech_stack": "TBD"}
        lib.write_text(lib.README_PATH, lib.generate_readme(data))
        push("✓ Synced README.md from project-init.yaml" if force else "✓ Wrote README.md")
        rules_result = lib.sync_agent_rules(data)
        if rules_result["action"] == "wrote":
            push("✓ Synced .cursor/rules/project.mdc and .github/copilot-instructions.md")
        else:
            push("· Skipped editor rule files (agent_rules empty)")
    else:
        push("· Skipped README.md (exists; use --force or python scripts/sync_readme.py)")

    if not lib.exists(lib.HANDOFF_PATH):
        push("· Note: docs/agents/handoff.md should be present in the template (skill handoff contract)")

    manifest = lib.load_manifest()
    skills_repo = lib.resolve_skills_repo(manifest)
    core = manifest["core"] if isinstance(manifest.get("core"), list) else []

    push("")
    push("Skills (global ~/.agents/skills)…")

    if skip_skills:
        push("· Skipped skill installs (--skip-skills)")
    elif lib.is_placeholder_repo(skills_repo):
        push(f"· Skills repo is a placeholder ({skills_repo or 'unset'}).")
        push(
            "  Set SKILLS_REPO_URL=owner/repo (or edit skills-manifest.json) when your skills repo is published."
        )
        push("  Scaffold continues without failing.")
        for skill in core:
            present = lib.skill_installed(skill)
            status = "already installed locally" if present else "not installed (repo unavailable)"
            push(f"  - {skill}: {status}")
    else:
        for skill in core:
            if lib.skill_installed(skill):
                push(f"  ✓ {skill} (already installed)")
                continue
            push(f"  → Installing {skills_repo}@{skill}…")
            result = lib.try_install_skill(skills_repo, skill)
            if result["ok"] or lib.skill_installed(skill):
                push(f"  ✓ {skill} installed")
            else:
                push(f"  ✗ {skill} failed to install (continuing).")
                if result["stderr"]:
                    push(f"    {result['stderr'].splitlines()[0]}")
                push(
                    "    Scaffold is still usable; fix SKILLS_REPO_URL / publish skills, then re-run python scripts/init.py."
                )

    push("")
    push("Next steps:")
    push("  1. Recommended (once per machine): npx skills@latest add mattpocock/skills -g")
    push("     In this template, skip /setup-matt-pocock-skills — see docs/agents/skill-setup.md")
    push("  2. Open this repo in your agent")
    push("  3. Run /project-init to fill project-init.yaml and sync the README")
    push("  4. Run python scripts/validate.py")
    push("  5. When status is ready-for-planning, run /feature-planning")


if __name__ == "__main__":
    main()
