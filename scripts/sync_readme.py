import sys

import lib


def main():
    loaded = lib.load_project_init()
    if not loaded["ok"]:
        print(loaded["error"], file=sys.stderr)
        sys.exit(1)

    lib.write_text(lib.README_PATH, lib.generate_readme(loaded["data"]))
    print("✓ README.md regenerated from project-init.yaml")


if __name__ == "__main__":
    main()
