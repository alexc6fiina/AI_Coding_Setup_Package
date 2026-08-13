import sys

import lib


def main():
    errors = []
    warnings = []

    print("Validating project init…")

    if not lib.exists(lib.AGENTS_PATH):
        errors.append("Missing AGENTS.md — run python scripts/init.py")

    if not lib.exists(lib.ISSUE_TRACKER_PATH):
        errors.append("Missing docs/agents/issue-tracker.md — run python scripts/init.py")

    if not lib.exists(lib.DOMAIN_PATH):
        errors.append("Missing docs/agents/domain.md — run python scripts/init.py")

    if not lib.exists(lib.HANDOFF_PATH):
        warnings.append("Missing docs/agents/handoff.md (handoff contract for /project-init)")

    loaded = lib.load_project_init()
    if not loaded["ok"]:
        errors.append(loaded["error"])
    else:
        schema_errors = lib.validate_project_init(loaded["data"])
        errors.extend(schema_errors)

        if loaded["data"].get("status") == "ready-for-planning" and len(schema_errors) == 0:
            if not lib.readme_looks_synced(loaded["data"]):
                warnings.append(
                    "README.md may be out of sync with project-init.yaml — run /project-init or python scripts/sync_readme.py"
                )

    manifest = None
    try:
        manifest = lib.load_manifest()
    except OSError as err:
        errors.append(f"Cannot read skills-manifest.json: {err}")
    except ValueError as err:
        errors.append(f"Cannot read skills-manifest.json: {err}")

    if manifest:
        skills_repo = lib.resolve_skills_repo(manifest)
        core = manifest["core"] if isinstance(manifest.get("core"), list) else []
        missing = [skill for skill in core if not lib.skill_installed(skill)]

        if lib.is_placeholder_repo(skills_repo):
            if missing:
                warnings.append(
                    f"Skills repo not published yet ({skills_repo or 'unset'}); missing globally: {', '.join(missing)}. "
                    "Set SKILLS_REPO_URL and re-run python scripts/init.py. Schema/docs validation can still pass."
                )
        elif missing:
            errors.append(
                f"Missing pinned skills in {lib.skills_home()}: {', '.join(missing)}. Run python scripts/init.py"
            )

    for warning in warnings:
        print(f"⚠ {warning}", file=sys.stderr)

    if errors:
        print("", file=sys.stderr)
        print("Validation failed:", file=sys.stderr)
        for err in errors:
            print(f"  ✗ {err}", file=sys.stderr)
        sys.exit(1)

    print("✓ project-init.yaml schema OK")
    print("✓ Agent docs present (AGENTS.md, docs/agents/*)")
    if manifest and not lib.is_placeholder_repo(lib.resolve_skills_repo(manifest)):
        print("✓ Pinned core skills installed")
    else:
        print("· Skills pin check skipped or warned (placeholder / partial install)")
    print("")
    print("Validation passed.")

    if loaded["ok"] and loaded["data"].get("status") != "ready-for-planning":
        print(
            f'Note: status is "{loaded["data"].get("status")}". /project-init should set status to ready-for-planning after a successful validate.'
        )


if __name__ == "__main__":
    main()
