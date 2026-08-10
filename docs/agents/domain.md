# Domain Docs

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
