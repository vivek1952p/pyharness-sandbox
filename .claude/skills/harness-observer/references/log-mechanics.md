# Log Mechanics: Numbering, Concurrency Safety, and Templates

Load this before the first write to `log.md` or `principles.md` in a
session — most sessions need it at least once, but a session with zero
observations never does. Covers the *how* of writing; SKILL.md's "How to
Log" covers the *when* and *what*.

## Numbering discipline (mandatory, every append)

The snippets below assume a POSIX shell (bash via Git Bash/WSL on Windows,
or native on macOS/Linux); if only a non-POSIX shell is available (e.g.
PowerShell with no bash), reimplement the same three checks with that
shell's tools — the invariant matters, not the exact syntax.

1. *Pre-check:* read the actual log and find the highest existing number —
   never trust session memory:

   ```bash
   # GNU grep:
   grep -oP '### Observation \K\d+' harness-observations/log.md | sort -n | tail -1
   # macOS / POSIX grep (no -P support):
   grep -o '### Observation [0-9]*' harness-observations/log.md | grep -o '[0-9]*' | sort -n | tail -1
   ```

2. *Pre-write assertion:* immediately before appending, confirm the
   proposed number doesn't already exist (the `-E`/`-q` used here are
   POSIX, so this part is portable as-is; only the max-number lookup above
   needs the GNU/POSIX split):

   ```bash
   PROPOSED=$(( $(grep -o '### Observation [0-9]*' harness-observations/log.md | grep -o '[0-9]*' | sort -n | tail -1) + 1 ))
   grep -qE "^### Observation ${PROPOSED}:" harness-observations/log.md && {
     echo "COLLISION on #${PROPOSED}"; exit 1; }
   ```

   If it fires, increment past all existing numbers and re-check (and log a
   meta-observation — it signals a parallel-session collision).

3. *Post-write verification:* after appending, count occurrences of the
   number; if >1, a parallel writer collided between check and write —
   renumber YOUR entry to max+1. Identify your entry from your own append
   (capture the file's line count immediately before and after your `>>`;
   your entry starts at old line count + 1) — do NOT re-grep and take the
   last occurrence, which may be a colliding writer's entry appended after
   yours.

## Log-write safety — never let a mutation span entry boundaries

A greedy/DOTALL pattern over the whole file can silently swallow everything
from one match to EOF. The log is shared state across many entries; mutate
it one bounded entry at a time and verify every mutation.

1. **Re-read and merge immediately before any write-back.** Any full-file
   rewrite (archival, renumbering) built from a snapshot destroys whatever
   concurrent sessions appended after that snapshot — invisibly. Take the
   snapshot, prepare the mutation, then re-read the live log immediately
   before writing and merge in anything new.
2. **Isolate the target entry, or anchor to a single line.** Split on
   `### Observation N:` headers and edit one entry's chunk in isolation, OR
   for a status-only edit use a strictly line-anchored substitution
   (multiline `^...$`, never a pattern that can cross a newline).
3. **Assert a structural invariant against the LIVE pre-write file.** Count
   `### Observation` headers immediately before and after writing. A
   status-only edit must leave the count unchanged; archival/append must
   change it by exactly the expected number. Baseline against the live
   file at write time, never an earlier snapshot. Fail loudly if off.
4. **Keep a pre-write backup** of `log.md` before any programmatic
   mutation.
5. **Verify your entries SURVIVED, not just that they were written.** A
   successful append proves nothing later — a concurrent write-back can
   silently delete it. Before surfacing observations at session end, grep
   for every entry number this session wrote and confirm each exists
   exactly once; re-append any missing (fresh numbers) and log a
   meta-observation about the collision.

## Archival on write

On every log write, first move already-resolved entries to
`harness-observations/archive.md` (preserving the log header). "Already
resolved" means status `ACTIONED` or `DECLINED` — both MUST record their
date (`ACTIONED (YYYY-MM-DD) — [what was applied]` /
`DECLINED (YYYY-MM-DD) — [reason]`) — and archival moves only entries whose
recorded date is before today. `PROPOSED (YYYY-MM-DD)` entries (bundled
into a staged proposal, awaiting the user) are NOT resolved and stay in the
active log regardless of date. A resolved entry with no readable date gets
today's date added instead of being archived. Follow the full log-write
safety sequence above for this mutation: backup, re-read the live log
immediately before writing back and merge anything new, then verify the
post-write header count equals the live pre-write count minus exactly the
number archived. Archived entries move verbatim (full format, resolved
status intact) under a `## Archived [YYYY-MM-DD]` heading in `archive.md`
— history, not a summary.

`harness-inventory.md` doesn't need this machinery: the log and
`principles.md` are accumulated state, so a stale-snapshot overwrite
silently destroys history, but the inventory is fully derived from a fresh
discovery scan each session, so two parallel sessions regenerating it
converge on the same content rather than racing to preserve different
history — a plain overwrite is safe there. If the inventory is ever made
incremental (patched rather than regenerated), it inherits the same race
and needs the same safety sequence.

## Referencing observations

When citing an observation by number, the number must come from the
entry's literal `### Observation N:` header line. Never cite a number that
wasn't read from that header. `grep -n` prefixes every match with a
*line* number, which is positional metadata, not an ID — when a match
lands mid-entry, scan backwards to the nearest preceding
`### Observation N:` header. Before quoting any number, sanity-check it
against the highest header in the log; a number outside that range is
almost certainly a line number misread as an ID.

## Templates

**Observation entry** — every new one MUST include `**Status:** OPEN` as
its first field at write time (a statusless entry is invisible to any
status-filtered review pass), and is always appended to the END of the
log, never mid-file:

```markdown
### Observation [N]: [Short descriptive title]

**Status:** OPEN
**Date:** [date]
**Project:** [short project label — not a sensitive full path]
**Session context:** [what task was being worked on]
**Component:** [inventory component name(s), or "none — gap"]
**Registry pattern:** [discovery-patterns.md section matched, "unknown-pattern" for an unrecognised project artifact, or "N/A — harness-observer's own file" for a self-observation (SKILL.md, Self-Observation)]
**Classification:** [Guide/Sensor · Feedforward/Feedback · Computational/Inferential · Category]
**Trigger:** correction | gap | dead-sensor | noisy-sensor | confirmation | misclassification | unknown-pattern
**Scope:** project-specific | generalizable
**Applies broadly:** no | yes — [which other components or kinds]

**Issue:** [What happened — specific enough to understand weeks later
without the original conversation.]

**Root cause:** [Why the harness let this happen — the underlying gap in
the component (or absence of one), not the symptom. Required whenever
Trigger is anything other than `confirmation`; write `N/A — confirmation`
for confirmation-triggered entries. Distinct from Principle below: Root
cause explains *this instance* causally (traces back to a specific
missing check, an ambiguous line, a sensor that doesn't cover this case);
Principle is the generalised lesson pulled from it. Don't just restate the
Issue with different words — if the answer is "because the agent made a
mistake," keep asking why until it lands on something the harness could
plausibly have caught or prevented.]

**Suggested improvement:** [Concrete change. Name the affected component
or, for a gap, the shape of the missing one.]

**Principle:** [The generalisable takeaway — the most important field.]
```

**Log file header** (`log.md`, created once, then only entries are
appended below it):

```markdown
# Harness Observation Log

**Schema:** 2

Observations captured during task-oriented work.

**Status key:** OPEN = not yet triaged | PROPOSED (YYYY-MM-DD) = bundled
into a staged proposal, awaiting the user | ACTIONED (YYYY-MM-DD) = the
user applied the proposal | DECLINED (YYYY-MM-DD) = the user decided not
to pursue it — resolved statuses always carry their resolution date

---

## [Date]

### Observation 1: [Title]
**Status:** OPEN
[... full format above ...]
```

**Principles file header** (`principles.md`, created once, entries appended
under `## Active Principles`):

```markdown
# Harness Principles

**Schema:** 1

Durable lessons that generalise across components in this project. Read
as a mandatory checklist during discovery/classification
(references/classification-framework.md) and during Step 4 of every
review (references/review-process.md).

---

## Active Principles

### 1. [Principle title]
**Added:** [date]
**Applies to:** [all components | all Guide components | all Sensor components | components matching <registry pattern>]
**Requirement:** [what it requires]
**Evidence:** observation #[N][, #[N] ...]
**Status:** active
```

A principle that stops holding (contradicted by later evidence, or the
component it was about is gone) is marked
`**Status:** superseded (YYYY-MM-DD) — [reason]`, never deleted — the
record of why a principle existed and stopped is itself useful evidence.

## Schema versioning

`Schema: N` on the header line of `log.md`, `principles.md`, and
`harness-inventory.md` records which version of this skill's field set
produced *that file* — each file versions independently, since a template
change to one (e.g. adding a field to the Observation entry) doesn't touch
the others. The field set has already changed twice during this skill's
own development (a field was split into two; later, `log.md`'s Observation
template gained a `Root cause` field, bumping it to schema 2 while
`principles.md` and `harness-inventory.md` stayed at 1), so treat further
changes as a certainty, not a hypothetical. On reading a file with no
`Schema` line, treat it as schema 1 (pre-versioning) rather than erroring.
On reading a
file with a lower schema than this skill's current template, never rewrite
old entries to backfill new fields — treat a missing field on an old entry
as unspecified, not as `no`/empty, and let it be genuinely absent until
that entry is next touched. Bump the header's `Schema` number only when a
session actually adds a new field to a template in this file (a
self-observation about `harness-observer` itself, staged like any other
proposal) — never bump it preemptively.
