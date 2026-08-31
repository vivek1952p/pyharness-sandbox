# Comprehensive Review (scheduled or fallback)

Cross-checks all OPEN observations against the current `harness-inventory.md`
and `principles.md`, drafts staged proposals for everything actionable, and
never applies anything — see the Non-negotiable below. Two modes:

- **Scheduled autonomous review (preferred):** a recurring task via the
  platform's scheduler. Runs without the user present and stages every
  actionable observation as a proposal, same as an interactive run — the
  only difference is nothing is presented for live approval mid-run.
- **In-session 7-day fallback:** pending at session start when BOTH are
  true: no scheduled review is registered (or none succeeded in 7+ days),
  AND `harness-observations/last-review-date.txt` contains `never` or a
  date more than 7 days old (a missing file is recreated with `never` — see
  SKILL.md Session Start steps 2 and 5; the file's value is authoritative).
  In an interactive session a pending fallback surfaces as a one-line offer
  and runs only if the user opts in (SKILL.md, Session Start step 5) — it
  never gates the user's task.

**Non-negotiable: this review never applies a proposal to a harness
component, in any mode.** Autonomous review differs from interactive review
only in *when a human looks at the output*, never in *what gets written to
the harness*. Staging is the entire writable action available to either
mode. (This is a deliberate departure from single-artifact-type observers
that may auto-apply small additive edits — most components here are
external tooling under change control the user doesn't control
unilaterally, so the blast radius of a wrong auto-edit is much higher than
editing a self-contained instruction file.)

**Reachability — where does scheduled work actually run?** Scheduled mode
requires the scheduling agent's execution environment to read and write
`[project anchor]`. Persistence and execution context are independent
axes: knowing where the state lives is not enough — check whether the
scheduler runs somewhere that can reach it. Three regimes:

1. **Local machine, local scheduler** (cron, Windows Task Scheduler, a
   terminal-resident loop on the same machine as the project): works, but
   the user must keep the local agent runnable and the scheduler must be
   able to invoke it against `[project anchor]`.
2. **Local-only filesystem with a cloud/remote scheduler** (e.g. a hosted
   routine that runs on infrastructure other than this machine): scheduled
   mode is physically broken — the remote agent cannot read
   `harness-observations/` or write `harness-updates/proposed/` on this
   machine. Do not register a routine against a purely local project.
   Recommend a recurring reminder plus a manual "run the harness review"
   trigger in a local session, or moving the project's observation state
   into something the remote scheduler can reach (e.g. a git repo it can
   clone).
3. **Shared/networked filesystem reachable by both** (a repo the scheduler
   clones fresh each run, or a mounted shared folder): scheduled mode works
   as described, provided the scheduler's checkout is treated as
   ephemeral for everything except `[project anchor]`'s own tracked state
   (see SKILL.md's ephemeral-checkout warning).

## Escalation (affects presentation, never whether something is applied)

Since nothing is ever auto-applied, "escalation" here means: does this
proposal get flagged as needing the user's attention first, or does it sit
in `harness-updates/proposed/` as routine backlog? Flag as **needs
attention** when: (1) the observation proposes a NEW harness component
(scope/tool choice needs the user); (2) it removes or substantially
restructures an existing component; (3) it self-flags uncertainty ("not
sure if…", "worth discussing…"); (4) two observations conflict; (5) it
touches a component classified `Behavior` category with security or
correctness stakes. A scheduled run should still stage every actionable
item, flagged or not — a review that stages nothing is just a report
generator.

## Steps

**Step 1 — load.** Archive entries resolved in *previous* sessions (see
Archival on Write, SKILL.md). Read `harness-observations/log.md`.

Build the work queue from the structural identifiers, not from a status
filter. The actionable set is: **status is literally OPEN, OR the
observation has no Status line at all.** (PROPOSED entries are already
in-flight — surface their proposal's status but don't re-bundle them.)

1. Enumerate all `### Observation N:` headers first — the authoritative
   list.
2. For each header, classify status by looking for a `**Status:**` line in
   its body. Treat missing/blank/any non-ACTIONED/non-DECLINED/non-
   PROPOSED status as OPEN.
3. Never derive the work queue from `grep '**Status:** OPEN'` alone — a
   grep on an optional field silently drops every statusless entry, and
   the review then confidently reports a clean log while untriaged
   observations sit skipped.

**Reconciliation guard:** assert `count(### Observation headers) ==
count(status-classified entries)` before proceeding — this checks *your own
pass*, not a property of the file: its job is to catch a header you skipped
or lost track of while manually working through a long log, which is a real
failure mode for this step even though every header that *was* reached gets
some status by step 2's fallback rule. Re-enumerate the headers and diff
against what you actually classified; a mismatch means re-walk the list and
find the one you missed — surface and triage it (as OPEN, unless it turns
out to genuinely carry a different status you misread) rather than
proceeding as if the log were fully accounted for.

Also read `harness-observations/principles.md`. If there are no actionable
observations and no outstanding principles: report "no open observations
or outstanding principles", update the timestamp, and stop.

**Step 0 — recommend scheduled setup (fallback mode only).** Deliberately
sequenced here, after Step 1's short-circuit above, not before it — a
brand-new install with nothing logged yet must never get a setup prompt
before it's done any work. (Kept the "Step 0" label since it's a setup
concern orthogonal to the numbered 1–8 review flow, not a stage within it —
but it never runs before Step 1 in practice.) Both files named in this step
(`scheduled-review-decline.txt`, `scheduler-registered.txt`) are created
lazily, here, the first time this step actually runs — they are not part of
the Session Start file set (SKILL.md, Session Start Protocol step 2) and
their absence before a first review is normal, not a missing-install
signal. Check `harness-observations/scheduled-review-decline.txt`: if
under 30 days old and the fallback isn't firing repeatedly, skip. Check for
a registered scheduled task (scheduler presence or
`harness-observations/scheduler-registered.txt`); if found, skip. Before
offering, check reachability (regimes above): if the platform's scheduler
runs where it cannot reach `[project anchor]` (regime 2), do NOT offer
registration — recommend the reminder-plus-manual-trigger pattern instead
and skip the rest of this step. Otherwise offer to set one up. Yes →
register via the platform scheduler, name it `harness-review`, then verify
the registration actually succeeded (the scheduler lists the task, or the
platform confirmed creation) BEFORE writing today's date to
`scheduler-registered.txt`. If registration fails or can't be verified, do
NOT write the marker — it would permanently suppress the fallback while no
review ever runs; tell the user and leave the fallback active. No → write
today's date to `scheduled-review-decline.txt` (suppresses for 30 days;
repeated fallback firings within the window re-surface the offer). No
scheduler available in this environment → skip silently.

**Step 2 — refresh the inventory.** Re-run the discovery scan
(references/discovery-patterns.md + references/classification-framework.md)
against `[project anchor]` — don't reuse a stale `harness-inventory.md`;
the harness may have changed since observations accumulated. This is this
skill's equivalent of "inventory skills": there's no fixed registry to
consult, discovery itself produces it.

**Step 3 — cross-check observations.** Evaluate every actionable
observation against the refreshed inventory — not just the component named
in its header; a Principle often generalises to siblings (e.g. a
noisy-sensor lesson about one ESLint rule may apply to a similarly
configured rule elsewhere). Build component → [relevant observations].

Also group by **Root cause**, independent of the component grouping above.
Two observations against different components can share one root cause
(e.g. a stale CI base image producing both a flaky-test correction and an
unrelated-looking lint-sensor complaint) — component grouping alone would
draft two disconnected proposals and miss that fixing one root cause
resolves both. When a shared root cause spans components, still draft one
proposal per component (Step 5), but name the shared cause in each
proposal's `Problem` field and cross-reference the sibling proposal by
slug, so applying one doesn't leave the other's symptom unexplained — if
the sibling hasn't been drafted yet in this pass, decide both proposals'
slugs before writing either body (Step 5's slug-collision check still
applies to each independently), so the cross-reference is accurate on
first write rather than needing a follow-up edit.

**Step 4 — cross-check principles, and propagate new ones.** Flag every
inventory component that doesn't yet comply with each active principle in
`principles.md`. Separately, scan the actionable observations from Step 3
for any marked `**Applies broadly:** yes`, or where grouping by pattern
in Step 3 reveals a Principle written for one component that plainly holds
for several — these are candidates for promotion. Follow **Principle
Propagation** in SKILL.md: write the promotion directly to `principles.md`
(it's this skill's own state, not a harness component, so it's exempt from
the staging-only rule below) and list every newly promoted principle in
the Step 8 summary. Re-read `principles.md` live immediately before
writing, same as any other mutation to accumulated state.

**Step 5 — draft proposals.** Before bundling, re-read
`harness-observations/log.md` live one more time — a concurrent session (or a
scheduled run overlapping an interactive one) may have already staged a
proposal for the same observation since Step 1's snapshot; skip anything
already `PROPOSED`/`ACTIONED`/`DECLINED` in the live file rather than
double-bundling it. Then, for each component (or gap) with actionable
items, draft one proposal per **How to Log** in SKILL.md's spirit — one
proposal, one file, one clear ask:

```markdown
# <short title>

**Target:** <inventory component name and location> | <"new component" for a gap> | <"harness-observer install" for a self-observation>
**Problem:** <what the log entries show, referencing entry numbers/dates>
**Root cause:** <the shared underlying cause from the linked observations' Root cause fields — not a restatement of Problem. If observations disagree or lack one (pre-schema-2 entries), say so rather than inventing one.>
**Proposed change:** <the actual copy-pasteable fix — see requirements below>
**Evidence:** <observation numbers and dates that support this>
**Confidence:** high | medium | low
**Needs attention:** <yes + which escalation reason, or no>
```

**When two observations conflict** (escalation trigger 4): don't silently
pick a side, and don't draft two competing proposals for the same
component. Draft one proposal presenting both readings and the tradeoff,
citing both observations' evidence, and let `**Proposed change:**` say "one
of the following, needs a decision" followed by the options — flagged
`**Needs attention:** yes — conflicting observations`. The user's choice
becomes the actual change once they apply it.

Save to `harness-updates/proposed/<short-slug>.md`. If a file with that
slug already exists (another observation about the same component, or a
concurrent session), disambiguate the slug rather than overwriting — check
`harness-updates/proposed/` and `harness-updates/applied/` for the name
before writing. One proposal per file — don't bundle unrelated changes;
the user should be able to accept/reject each independently.

**`Proposed change` must be copy-pasteable, for every component type — not
just sensors.** A proposal the user has to translate into an actual edit
themselves is half-finished; the drafting work belongs to this skill, only
the act of writing it into the harness does not. Concretely, by component
kind:

- **Sensor (config/code)** — the exact snippet to add/change (e.g. an
  ESLint rule, a CI job step, a pre-commit hook entry), verbatim.
- **Guide (prose)** — the exact wording change: either a unified-diff-style
  `- old line` / `+ new line` pair, or, for a new section, the full section
  text ready to paste in. Never describe a wording fix only in the abstract
  ("clarify the rule about X") — write the clarified sentence itself.
- **New component (a gap)** — a complete draft of the artifact itself (a
  full config block, a full guide section/paragraph, a full new SKILL.md-
  style file), not just a description of what it should cover. If the gap
  calls for something too large to draft responsibly in a proposal (e.g. a
  whole new CI pipeline), draft the smallest concrete starting point (one
  job/check) and say explicitly that it's a starting point, not the full
  scope.
- **Registry addition** (`discovery-patterns.md`) — per
  references/unknown-pattern-handling.md, the literal section/entry text to
  append.

In every case, this skill still never writes the drafted text into the
actual component file — only into the proposal. Do not write it into the
actual config/guide/component file yourself.

**Step 6 — mark PROPOSED.** Update each bundled observation's status:
`PROPOSED (YYYY-MM-DD) — bundled into harness-updates/proposed/<slug>.md`.
The date is load-bearing for archival timing exactly like ACTIONED/
DECLINED, but PROPOSED entries never archive on their own — only once the
user resolves the proposal (ACTIONED or DECLINED) does the entry become
eligible.

**Step 7 — timestamp.** Write today's date to
`harness-observations/last-review-date.txt`.

**Step 8 — deliver and summarise.** Present:

```
## Harness Review Complete — [date]

Proposals staged ([N] observations, [N] principles promoted):

**[component or "new: <name>"]** — [1-sentence problem]; observations #[N], #[N]
  → harness-updates/proposed/[slug].md [flagged: needs attention, if applicable]

### Skipped (needs manual review)
[items with reasons]
```

Wait for the user to acknowledge before other work. When the user later
applies a proposal (themselves, since this skill never applies one), move
its file from `proposed/` to `applied/` and update the linked observations'
status to `ACTIONED (YYYY-MM-DD) — [what was applied]`. If declined,
delete the proposal file (or move it to `applied/` with a `DECLINED` note
if worth remembering why, to avoid re-proposing the same thing) and mark
the linked observations `DECLINED (YYYY-MM-DD) — [reason]`.

`harness-updates/applied/` is a historical record, not working state — let
it accumulate; it costs nothing but disk and its own history has value
(what changed, when, why). Only prune it if the user asks.

## Constraints

- Don't modify observation entries beyond their status field.
- Don't create a new harness component directly in the project during a
  review — draft it in full inside the proposal file (Step 5) and let the
  user apply it themselves. "Don't build it yourself" means don't write it
  into the project; it doesn't mean leave the drafting work undone.
- Unsure how to turn an observation into a concrete proposal → skip it and
  say so in the summary rather than guessing.
- Treat project-specific observations with the same rigour as generalizable
  ones — scope affects whether something is *also* proposed for
  `discovery-patterns.md`, not how carefully it's handled.
