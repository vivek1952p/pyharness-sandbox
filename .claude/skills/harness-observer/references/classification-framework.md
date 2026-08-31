# Classification Framework

Once discovery finds an artifact, classify it with these four questions,
regardless of which tool produced it. The same lens applies to a Claude
skill, an OpenSpec change file, an ESLint rule, and a paragraph in
CONTRIBUTING.md — classify by what the artifact *does*, not by its origin
ecosystem.

## 1. Guide or Sensor?

- **Guide** — shapes behavior by being read and followed *before* or *during*
  the work. Prose instructions, conventions, specs, style guides. No
  mechanism forces compliance; it relies on the reader (human or agent)
  choosing to follow it.
- **Sensor** — checks work *against* a rule and produces a signal (pass/fail,
  warning, diff, review comment). Linters, type checkers, tests, CI gates,
  pre-commit hooks.

Some artifacts are both: a spec file that's also checked by a CI step that
verifies the spec was updated is a guide with an attached sensor — record
both halves.

## 2. Feedforward or Feedback?

- **Feedforward** — acts before output is produced, shaping it in advance
  (a skill's instructions read before starting work, a spec consulted before
  coding, an editor's autoformat-on-save).
- **Feedback** — acts after output exists, catching or correcting it (a
  failing test, a lint error on save, a PR review comment, a CI gate
  blocking merge).

Guides are usually feedforward; sensors are usually feedback — but not
always. A sensor that runs continuously in an editor (real-time type
checking) is feedback delivered fast enough to function like feedforward.
Classify by *when in the workflow* the signal actually lands, not by the
tool category alone.

## 3. Computational or Inferential?

- **Computational** — deterministic, mechanical evaluation. Same input,
  same output, no judgment involved. Linters, type checkers, test suites,
  CI pass/fail, schema validation.
- **Inferential** — requires judgment to apply. Prose guides read by an LLM
  or human, code review comments, an agent's own self-check against a
  principle, anything where "does this satisfy the rule?" isn't a pure
  function of the input.

This axis matters for reliability: computational sensors are trustworthy
signals (a dead/noisy computational sensor is a config bug, fixable
directly). Inferential guides degrade with model drift, ambiguous wording,
or being buried in a long file — a "dead" inferential guide often means
"nobody read it" or "it was ambiguous," which is a different kind of fix
(rewrite/relocate) than a dead computational sensor (reconfigure/re-wire).

## 4. Regulation category

What aspect of the work is this artifact actually regulating? Pick the
closest fit; note if it spans more than one:

- **Maintainability** — code style, formatting, naming, documentation
  completeness, dependency hygiene. Doesn't change what the code *does*,
  changes how easy it is to keep doing it.
- **Architecture fitness** — structural constraints: layering rules, module
  boundaries, allowed dependencies between packages, performance/scale
  budgets, spec conformance. Changes whether the *shape* of a change is
  acceptable.
- **Behavior** — correctness, safety, security, business-logic rules,
  accessibility, functional requirements. Changes whether the *outcome* is
  acceptable.

## Worked examples

| Artifact | Guide/Sensor | Feedforward/Feedback | Comp/Inferential | Category |
|---|---|---|---|---|
| `SKILL.md` instructions | Guide | Feedforward | Inferential | varies by skill content |
| `AGENTS.md` conventions | Guide | Feedforward | Inferential | usually Maintainability |
| `.eslintrc` rule | Sensor | Feedback (fast, near-feedforward in editor) | Computational | Maintainability |
| `tsconfig.json` strict mode | Sensor | Feedback (near-feedforward in editor) | Computational | Behavior (type safety) |
| OpenSpec `spec.md` | Guide | Feedforward | Inferential | Architecture fitness |
| CI job running spec-conformance check | Sensor | Feedback | Computational | Architecture fitness |
| `.pre-commit-config.yaml` hook | Sensor | Feedback (pre-push, still before merge) | Computational | varies by hook |
| CONTRIBUTING.md "rules" section | Guide | Feedforward | Inferential | Maintainability (usually) |
| PR template checklist | Guide + weak Sensor | Feedforward, checked at Feedback time | Inferential | varies by checklist items |
| axe-core accessibility scan (as in ADA Harness) | Sensor | Feedback | Computational | Behavior (accessibility) |

## Applying this during discovery

For every inventory row, record all four dimensions. Two artifacts that
look similar on the surface (two markdown files) can be classified totally
differently once run through these questions — that's the point: it lets
the observer reason about them the same way without needing tool-specific
logic.

Record all four dimensions for every inventory row. The two places that
hold this data use different shapes for it, deliberately, and citing one as
if it matched the other's format is a mistake: `harness-inventory.md`'s
table (references/discovery-patterns.md) stores them as four separate
columns — Guide/Sensor, Feedforward/Feedback, Comp/Inferential, Category —
one per question above, since that's what makes the table sortable/scannable.
An observation's `**Classification:**` field (SKILL.md, log entries) instead
collapses the same four values into one compact string, e.g.
`Guide · Feedforward · Inferential · Behavior`. Same four dimensions, two
representations for two different purposes — don't try to make the table
match the string format or vice versa.

## Relation to an observation's Scope field

Classification is about what the artifact *is*; an observation's `Scope`
(SKILL.md — `project-specific` vs `generalizable`) is about whether what
was *learned* about it travels. The two are independent: a
`project-specific` observation can be about a computational sensor just as easily
as an inferential guide. As a rough prior — not a rule — observations about
a component's *classification itself* (e.g. "this file type is
mis-classified as a guide when it's really a sensor") tend to be
generalizable, since the same tool shape recurs across projects; while
observations about *content* (e.g. "this guide's wording confused the
agent about X") tend to be project-specific, since the wording is local
even when the tool shape is common. Judge each case on the actual
Principle, not this heuristic alone.

Don't conflate this with the separate `Applies broadly` field (SKILL.md,
Principle Propagation) — that axis is about generalising across components
*within one project* (feeds `principles.md`), independent of whether the
observation also generalises *across projects* (`Scope`, feeds
`discovery-patterns.md`). An observation can be either, both, or neither.
