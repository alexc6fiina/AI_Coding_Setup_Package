import sys

import lib


def main():
    loaded = lib.load_project_init()
    if not loaded["ok"]:
        print(loaded["error"], file=sys.stderr)
        sys.exit(1)

    lib.write_text(lib.README_PATH, lib.generate_readme(loaded["data"]))
    print("✓ README.md regenerated from project-init.yaml")
    rules_result = lib.sync_agent_rules(loaded["data"])
    if rules_result["action"] == "wrote":
        print("✓ .cursor/rules/project.mdc and .github/copilot-instructions.md synced from agent_rules")
    else:
        print("· Skipped editor rule files (agent_rules empty)")


if __name__ == "__main__":
    main()
