---
name: changelog-entry
description: >
  Adds a one-line entry to CHANGELOG.md under "## Unreleased" whenever a
  feature from specs/ is implemented. Use after finishing the tasks in a
  specs/*/tasks.md file, or after any user-visible change to invoice-cli's
  behavior or CLI output.
---

# Changelog Entry

Whenever a feature spec under `specs/` is implemented (its `tasks.md`
checklist is complete, or the user says the feature is done), add one line
to `CHANGELOG.md` under the `## Unreleased` heading:

```
- <what changed, user-facing, present tense> (specs/<feature-folder>/)
```

Rules:
- One line per feature, not one per commit or per file changed.
- Describe the user-visible effect ("invoices support percentage
  discounts"), not the implementation ("added discount field to
  LineItem").
- If `## Unreleased` doesn't exist yet at the top of `CHANGELOG.md`,
  create it.
- Don't invent a version number or date — that happens at release time,
  which this skill doesn't handle.
