# Unknown Pattern Handling

Discovery will occasionally turn up something that doesn't match any
signature in [discovery-patterns.md](discovery-patterns.md) but still looks
harness-like. This is expected — the registry is seeded, not exhaustive —
and is how it grows.

## The test

Ask: **does this constrain or check agent/human output in a repeatable
way?**

- Repeatable means it would apply the same way to the next person or agent
  who touches this project, not a one-off note in a commit message or a
  Slack thread.
- Constrain/check means it either shapes what gets produced (a guide) or
  evaluates what was produced (a sensor) — per
  [classification-framework.md](classification-framework.md).

If yes → treat it as a harness component:

1. Classify it with the four questions in classification-framework.md, same
   as any known pattern.
2. Add it to `harness-inventory.md` with `Registry pattern: unknown-pattern`
   rather than a section reference, so it's visible that no established
   signature matched.
3. Log an observation (SKILL.md format) with `**Trigger:** unknown-pattern`
   and `**Registry pattern:** unknown-pattern`, describing the signature
   found (file name / folder shape / frontmatter convention) and its
   classification.
4. **Generalize before proposing a registry addition.**
   `discovery-patterns.md` is shared across every project this skill
   observes, not scoped to the current one — the same discipline
   task-observer applies to confidentiality applies here to genericity:
   before writing the proposed
   registry entry, strip anything project-specific (exact paths beyond the
   general folder shape, project/client names, internal terminology) so
   the signature reads as "this shape means this kind of component"
   regardless of which project it's found in next. Mark the observation
   `**Scope:** generalizable` only once this pass is done; if the pattern
   genuinely doesn't generalize (a one-off, project-specific convention),
   mark it `project-specific` and add it to `harness-inventory.md` without
   proposing a registry change.
5. For a generalizable pattern, stage the registry addition as a proposal
   in `harness-updates/proposed/` — a short file naming the new/extended
   section, the signature, and the confirming project (by short label, not
   full path) — like any other change. Because `discovery-patterns.md`
   lives at `[harness-observer home]`, not the observed project (SKILL.md,
   Self-Observation), the proposal carries
   `**Target:** harness-observer install`, same as any other
   self-observation — so the user knows to apply it to the skill's own
   install rather than to this project. Don't
   edit `discovery-patterns.md` directly mid-session; that file only
   changes when the user applies a staged proposal, same as any other
   harness component.

If unclear → **don't guess**. Log it as a low-confidence observation in
`harness-observations/log.md` (SKILL.md format) describing what was found
and why it's ambiguous, and leave it out of the inventory until a later
pass (or the user) resolves the ambiguity. A wrong classification silently
baked into the inventory is worse than an open question.

## Common ambiguous cases

- **A README with scattered conventions, no dedicated section.** Usually
  still counts as a guide if the conventions are specific and actionable
  ("all API routes must return camelCase") rather than general project
  description. Low confidence if it's mixed in with unrelated prose.
- **A script that "just happens" to enforce something** (e.g. a build
  script that fails if a naming convention is violated, but that's a side
  effect rather than its stated purpose). Counts as a sensor if the failure
  is real and repeatable, regardless of whether it was designed as one.
- **A config file with no obvious enforcement mechanism** (e.g. a
  `.editorconfig` in a repo where no editor plugin is confirmed to read it).
  Log as low-confidence — it's a guide in intent but may not actually be
  wired to anything.
