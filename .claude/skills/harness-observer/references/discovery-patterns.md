# Discovery Patterns

A registry of signatures that harness components leave behind, grouped by
the tool ecosystem that typically produces them. Discovery means scanning
the current project for these signatures — not asking the user what exists.

This registry is meant to grow. When [unknown-pattern-handling.md](unknown-pattern-handling.md)
confirms a genuinely new pattern, append it to the relevant section (or add
a new section) with an entry noting when and where it was first confirmed.
Treat every pattern below as a starting signature to check, not an
exhaustive filter — a project can have components that partially match or
combine several patterns.

For each pattern: check the signature, then read enough of the matched
file(s) to confirm it's actually load-bearing (constrains or checks
agent/human output) before adding it to the inventory. A file that merely
*mentions* a convention in passing is not the same as one that *enforces*
or *instructs* it.

**Two-pass scan, for cost and scale.** Pass 1 is filename/path pattern
matching only — cheap, no content reads, walk the tree respecting
`.gitignore`. Pass 2 reads full content only for files that matched a
signature in Pass 1, to confirm load-bearing-ness and extract
classification detail. Never read the full contents of every file in the
project looking for prose-embedded rules — that doesn't scale past a small
repo. The one deliberate exception is README.md / CONTRIBUTING.md-style
files (§5), which are read in full since a "Conventions" section has no
reliable filename signature to pre-filter on; keep that exception narrow.

**Monorepos / multi-package projects.** A nested `CLAUDE.md`, `.eslintrc`,
or `openspec/` folder inside one package is a real, separately-scoped
component, not a duplicate of a root-level one — record each with its own
`Location`, and don't assume root-level components apply repo-wide if a
package overrides them.

---

## 1. Skill files

- `SKILL.md` anywhere in the tree, especially under `.claude/skills/*/`,
  `skills/*/`, or a plugin's `skills/` folder.
- Frontmatter with `name:` and `description:` fields, often followed by a
  `references/` sibling folder of supporting docs loaded on demand.
- Sibling `scripts/`, `assets/`, or `templates/` folders referenced from the
  SKILL.md body.

## 2. Agent / assistant instruction files

- Root or nested `CLAUDE.md`, `AGENTS.md`, `.cursorrules`, `.cursor/rules/*`,
  `.github/copilot-instructions.md`, `.windsurfrules`, `.clinerules`,
  `GEMINI.md`, or similar `*-instructions.md` / `*.rules` files.
- Usually free-form prose: conventions, "always do X", "never do Y",
  architectural constraints, tone/style guidance.
- May be scoped to a subdirectory (nested `CLAUDE.md` in a package) rather
  than only at the repo root — check nested folders, not just root.

## 2a. Editor/assistant custom agent files

- `.github/agents/*.agent.md` (GitHub Copilot Agent Mode) — frontmatter with
  `name:`, `description:`, `tools:` (a list of enabled tool categories),
  followed by prose instructions structured as phases/rules for a specific
  workflow (not general repo conventions like AGENTS.md — scoped to one
  task, e.g. "Accessibility Fix Agent"). Distinct from a Claude `SKILL.md`
  in mechanism (Copilot-specific invocation) but functionally the same
  harness role: a guide, usually driving or interpreting the output of a
  sensor elsewhere in the repo.
- Similar per-assistant custom-agent conventions may appear under other
  tool-specific folders as they emerge (e.g. `.cursor/agents/`,
  `.windsurf/agents/`) — check for `*.agent.md` / frontmatter-with-`tools:`
  patterns generally, not just the GitHub Copilot path specifically.

## 3. Spec-driven tooling

- `openspec/` folder (OpenSpec-style change specs).
- `specs/` folder with structured spec files (e.g. speckit-style numbered
  spec/plan/task files, `spec.md` + `plan.md` + `tasks.md` triads).
- `*.spec.md`, `*.adr.md` (architecture decision records), `docs/adr/*`,
  `docs/rfcs/*`.
- These act as guides (and sometimes sensors, if a CI step checks specs are
  present/updated before merge).

## 4. Computational sensors

- Lint/format: `.eslintrc*`, `eslint.config.*`, `.prettierrc*`, `ruff.toml`,
  `.flake8`, `pyproject.toml` `[tool.ruff]`/`[tool.black]` sections,
  `rubocop.yml`.
- Type checking: `tsconfig.json` (note `strict` settings specifically —
  strictness level changes what it actually enforces), `mypy.ini`,
  `pyrightconfig.json`.
- Tests: test folders/files (`*.test.*`, `*.spec.*`, `test_*.py`, `__tests__/`)
  and their runner config (`jest.config.*`, `vitest.config.*`, `pytest.ini`).
- CI: `.github/workflows/*.yml`, `.gitlab-ci.yml`, `azure-pipelines.yml`,
  `Jenkinsfile` — read the job steps, not just the filename, to know what's
  actually gated (tests? lint? deploy approval?).
- Git hooks: `.husky/*`, `.pre-commit-config.yaml`, `.git/hooks/*` (rarely
  committed, but check `core.hooksPath` in `.git/config` if set).
- Editor-enforced: `.editorconfig`.

## 5. Doc-embedded rules

- `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md` (rarely load-bearing for agents,
  but check), `CODEOWNERS`, `docs/conventions.md`, or a "Conventions" /
  "Rules" / "Style Guide" section inside an otherwise general `README.md`.
- PR/issue templates: `.github/PULL_REQUEST_TEMPLATE.md`,
  `.github/ISSUE_TEMPLATE/*` — these are guides aimed at humans but often
  encode checklist-style sensors ("Have you run tests? [ ]").

## 6. Config-as-constraint

- `package.json` `engines`, `scripts` that chain checks (e.g. `"precommit":
  "lint && test"`), `overrides`/`resolutions` pinning behavior.
- `Dockerfile` / `docker-compose.yml` when they encode required build/test
  steps rather than just runtime shape.
- Dependency/license policy files: `.npmrc` with registry restrictions,
  `LICENSE-POLICY.md`, `renovate.json` / `dependabot.yml` (automated
  feedback sensors for dependency drift).

---

## How to use this file during discovery

1. Walk the project tree (respecting `.gitignore`) looking for the
   signatures above. Run this at every session start (SKILL.md, Session
   Start Protocol step 3), not just on first contact with a project —
   harness composition changes as the project evolves.
2. For each match, read enough to confirm it's load-bearing, then hand it
   to [classification-framework.md](classification-framework.md).
3. Record or update it as a row in `harness-inventory.md`. Full file shape:

   ```markdown
   # Harness Inventory

   **Schema:** 1

   Built by discovery scans, not fed in. Regenerated in full at the start
   of every session — a plain overwrite is safe here (see SKILL.md,
   Archival on Write, for why the inventory doesn't need log-style
   mutation safety).

   **Last full scan:** [date]

   | Component | Source tool | Registry pattern | Guide/Sensor | Feedforward/Feedback | Comp/Inferential | Category | Location | Last seen |
   |---|---|---|---|---|---|---|---|---|
   | ... | ... | ... | ... | ... | ... | ... | ... | ... |
   ```

   `Registry pattern` names the section above it matched (e.g. "§4
   Computational sensors — ESLint") or `unknown-pattern` if it came through
   [unknown-pattern-handling.md](unknown-pattern-handling.md). A component
   that's since disappeared (file deleted, config removed) should be
   dropped from the table on the next refresh, not left stale — but if its
   absence itself looks like a regression (a sensor that used to exist),
   log that as an observation before removing the row.
4. Anything that looks harness-like but matches no pattern here goes to
   [unknown-pattern-handling.md](unknown-pattern-handling.md).

## Registry changelog

Append new confirmed patterns here with date and originating project (don't
name the project by its full path if sensitive — a short label is enough).

- **2026-08-21** — added §2a `.github/agents/*.agent.md` (GitHub Copilot
  Agent Mode custom agents). Confirmed via a dry-run discovery pass against
  a real local project (Angular e-commerce app with an accessibility-testing
  harness): `.github/agents/accessibility-fix.agent.md` had frontmatter
  (`name`, `description`, `tools`) and a phased workflow driving a separate
  computational sensor (an axe-core/Playwright/UIA accessibility scan
  pipeline). No existing pattern in this file matched it — it isn't
  AGENTS.md-style free prose, and it isn't a Claude SKILL.md. Classified as
  Guide / Feedforward / Inferential / Behavior (accessibility), tightly
  coupled to a Sensor (the scan pipeline) it reads and re-triggers.
