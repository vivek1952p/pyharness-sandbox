---
name: harness-observer
description: >
  Discovers and observes every harness component regulating a project's
  work — skills, agent/assistant instruction files, spec-driven tooling,
  linters, type checkers, tests, CI gates, git hooks, doc-embedded
  conventions, or anything else that constrains or checks agent/human
  output. Use during ANY multi-step task or agentic work session where
  tools are used and deliverables are produced. Builds its own inventory
  instead of being told what exists; classifies each component with a
  generic guide/sensor framework so a spec file, a skill, and a lint rule
  are reasoned about the same way; logs corrections, gaps, dead/noisy
  sensors, and confirmations as they happen. Also triggers on post-task
  feedback discussions, or when the user asks about harness coverage,
  gaps, or effectiveness, or says "harness observer"/"observe the
  harness". Invoke at the start of every task-oriented session — by default
  this means asking the user a one-line yes/no before running (see Session
  Start Protocol step 0); pair with an AGENTS.md/CLAUDE.md instruction for
  reliable activation (see references/environments.md).
---

# Harness Observer

Harnesses improve best from friction noticed during real work, not from
sitting down to "audit the harness." This skill formalises that noticing —
across every kind of harness component, not just one tool's — so insights
don't get lost between sessions, and don't depend on the user first
telling the agent what exists.

The core shift from a single-tool observer: instead of being handed a fixed
inventory, this skill **discovers** what's regulating a project (of
whatever shape — skill, config, spec file, lint rule, CI gate, doc
convention) and **classifies** it with a framework generic enough to treat
all of those the same way. See references/discovery-patterns.md and
references/classification-framework.md.

`[project anchor]` = the project's persistent root, not the current working
directory. For a git repo this is the main worktree root — **not** an
ephemeral checkout (`.claude/worktrees/*`, a temporary clone, a CI
sandbox); state written there is torn down with the checkout.
`[harness-observer home]` = this skill's own stable install location
(e.g. `.claude/skills/harness-observer/` at user or project level) — distinct
from any project it observes, and relevant when an observation is about
this skill's own files (see Self-Observation below). All working files
this skill produces (`harness-inventory.md`, `harness-observations/`,
`harness-updates/`) live under `[project anchor]` unless the user's
configuration pins them elsewhere.

## Reference files — load on demand, not up front

- `references/discovery-patterns.md` — the signature registry (file names,
  folder shapes, frontmatter conventions) for known harness ecosystems.
  **Mandatory load every session**, at the Discover step — this is data the
  scan needs, not an optional deep-dive.
- `references/classification-framework.md` — the generic guide/sensor lens
  applied to anything discovered. **Mandatory load every session**, at the
  Classify step, for the same reason.
- `references/review-process.md` — the comprehensive review procedure
  (scheduled or 7-day fallback), staging/delivery of proposals. Load when a
  review triggers or the user asks for one.
- `references/unknown-pattern-handling.md` — what to do when discovery
  finds something matching no known pattern. Load whenever that happens.
- `references/environments.md` — activation/config setup, the project-
  anchor vs harness-observer-home distinction in practice, compaction
  behaviour, handoff-doc mode for storage-less environments. Load for setup
  questions or when there's no filesystem.
- `references/log-mechanics.md` — numbering, concurrency safety, and every
  template used when writing `log.md`/`principles.md` — including creating
  them for the first time (Session Start step 2). Load before the first
  write to either file in a session; a session that never creates or
  appends to them never needs it.

These loads are mandatory steps, not suggestions: when an episode fires
(session start → discovery-patterns + classification-framework; first log
write → log-mechanics; review triggers → review-process; an unrecognised
artifact turns up → unknown-pattern-handling; setup/no-filesystem →
environments), load the file before proceeding — never improvise the
episode from this core file. If you notice an episode was handled without
its reference loaded, log an observation.

**Bundle manifest:** this skill consists of `SKILL.md` plus the six
reference files listed above. If a referenced file is missing, the install
is incomplete: proceed using the rules in this file and tell the user which
files are missing.

## Session Start Protocol

0. **Ask before doing anything else, by default.** At the start of every
   session, ask a single one-line yes/no — "Run harness-observer for this
   session?" — before touching the filesystem. If the answer is no or
   absent, stop right there for this session: skip every remaining step,
   including the reference-file loads and the discovery scan, so a declined
   session costs near-zero tokens. Ask again next session; a decline is
   per-session, not a standing preference. Skip this question only if the
   AGENTS.md/CLAUDE.md (or equivalent) activation instruction explicitly
   opts into **automatic** mode (references/environments.md, Activation
   Modes) — in that case proceed straight to step 1 with no prompt.
1. Resolve `[project anchor]`. If it sits under an ephemeral path (worktree,
   temp clone), warn the user and re-anchor on the stable project root
   before creating or writing anything.
2. If `harness-inventory.md`, `harness-observations/` (with `log.md`,
   `principles.md`, `archive.md`), or `harness-updates/` (with `proposed/`,
   `applied/`) don't exist under `[project anchor]`, create them — this is
   itself a first write to `log.md`/`principles.md`, so load
   references/log-mechanics.md first for their header templates. Also
   create `harness-observations/last-review-date.txt` containing the
   literal value `never` if it doesn't exist — never write a date at setup;
   a date means a review actually ran.
3. Run the discovery scan (references/discovery-patterns.md +
   references/classification-framework.md) and refresh
   `harness-inventory.md` — even in a project observed before, since the
   harness may have changed. Do this once at session start, not on every
   tool call; re-run mid-session only on explicit request.
4. Scan OPEN and PROPOSED observations and active principles; hold them in
   awareness, don't surface unprompted.
5. Read `harness-observations/last-review-date.txt`. A date = when review
   last actually ran; `never` = no review yet. If `never` or older than 7
   days AND there are OPEN observations: in an interactive session, offer
   the review in one line ("the observation backlog hasn't been reviewed
   [in N days / yet] — run it now, or carry on?") and proceed with the
   user's task unless they opt in; never gate their work on it. If they opt
   in, load `references/review-process.md` and run it then. A
   scheduled/autonomous run is the only mode that runs the review
   unprompted — but it too loads `references/review-process.md` first, same
   as any other review.
6. Once per session: if no AGENTS.md/CLAUDE.md (or equivalent) activation
   instruction for this skill exists, briefly suggest adding one (see
   references/environments.md). Skip if already configured.
7. Note `log.md`'s modification time. If modified in the last few hours,
   another session may be writing to it — re-read immediately before every
   append, never trust a remembered "current number".

## When to Observe

Active for the entire task session: execution, post-task feedback and
review discussion, meta-discussion about the harness, and reflective
conversations about how work should be regulated. **The observation
mindset does not deactivate when the conversation shifts from doing the
work to discussing it** — user feedback in review phases is often the
highest-signal input. Inactive only for casual conversation and quick
factual questions with no tools or deliverables involved.

## What to Watch For

**Signals for a NEW harness component (a gap):** the user repeatedly
explains a convention with no guide or sensor backing it; the same class of
mistake recurs with nothing catching it; a manual check the user performs
by hand every time could be systematised; a workflow the user describes as
"I always do it this way" with no artifact enforcing it.

**Signals for IMPROVING an existing component:** the agent violates a
documented guide (the guide needs enforcement, not louder wording); a user
correction reveals a missing rule or edge case in a guide, or a check a
sensor should have caught; a sensor is misconfigured (wrong severity,
wrong scope); a technique works well enough to promote from incidental to
recommended; an undocumented but real use case; a wrong classification in
the inventory (something logged as a guide is actually acting as a
sensor, or vice versa); a pattern that generalises across projects and is
a candidate for `discovery-patterns.md` (see references/unknown-pattern-
handling.md).

**Signals for SIMPLIFYING or retiring a component:** a guide section never
relevant across many sessions; a sensor rule from one unvalidated
observation; a check users consistently work around; contradictory rules
between two components; a sensor that never fires (dead) or fires on
things that don't matter (noisy, likely to get disabled); "just in case"
complexity that never triggered.

**Do NOT log:** one-off corrections that don't generalise; preferences
already captured by an existing component; bugs unrelated to harness
effectiveness (a failing test's specific stack trace, not the fact that
nothing caught the class of bug earlier); observations that would need
project-specific/proprietary detail to be useful if promoted to the shared
`discovery-patterns.md` registry — log those as project-scoped instead of
generalising them (see Scope field below).

**Never quote secrets.** A discovered component (a CI YAML, a `.env`-
adjacent config) may contain literal credentials, tokens, or keys even
when the file's *shape* is what's load-bearing for the inventory. Record
the pattern and location, never the secret value — redact before it lands
in `harness-inventory.md`, an observation, or a proposal.

## How to Log

Append to the log **silently, within the same turn or the next** — never
batch mentally for later; the act of writing is the enforcement mechanism.
Before your first write in a session, load references/log-mechanics.md for
the numbering, concurrency-safety, and template mechanics — a shortcut
here is how parallel sessions silently clobber each other's entries.

**Mandatory checkpoint immediately after a failure signal:** the instant a
Trigger other than `confirmation` fires — a correction, a gap, a
dead/noisy sensor, a misclassification, an unknown pattern — write to the
log before doing anything else, rather than letting it wait for the next
periodic checkpoint below. This is the higher-priority checkpoint: failure
signals are exactly the moments most likely to get buried by whatever you
do next (debugging the failure, re-running the fix, moving on).

**Mandatory checkpoint after every 3rd TodoWrite completion:** after
marking the 3rd, 6th, 9th (etc.) TodoWrite item complete in a session, you
must **write to the log** — not merely pause to ask yourself a question.
Either append any pending observations, or, if genuinely none have
accumulated, append an explicit `no observations` acknowledgement marker
for that checkpoint. A remembered "ask whether" is not enforcement; the
write itself is what prevents observations from being silently lost during
cognitively demanding work. This is a backstop, not a substitute for the
failure-signal checkpoint above: it still exists because loss can happen
with no failure involved at all — a `confirmation` signal, or any
observation that occurs during a long stretch with no natural stopping
point to catch it.

**Deliverable-event flush:** whenever you stage a proposal file in
`harness-updates/proposed/`, present a refreshed `harness-inventory.md`, or
complete a task/todo batch, flush any pending observations to the log at
that moment, before moving on — piggy-backing on a tool call you're already
making is more reliable than a separate act of memory.

**Every new observation MUST include `**Status:** OPEN`** as its first
field at write time — a statusless entry is invisible to any
status-filtered review pass. Full entry template: references/log-mechanics.md.

**Every failure-signal observation MUST include a Root cause, distinct
from the Issue.** Issue is what happened; Root cause is why the harness
let it happen — the specific missing check, ambiguous line, or coverage
gap, not "the agent made a mistake." An Issue without a Root cause is a
symptom report, not a diagnosis, and it's the diagnosis that makes an
observation traceable weeks later and groupable across observations during
review. `N/A — confirmation` for confirmation-triggered entries, where
there's no failure to trace. Field guidance and examples:
references/log-mechanics.md.

**Context preservation:** if an observation depends on session-local data
(scan output, a pasted config), save that into `[project anchor]` first and
add a `**Reference file:**` line — an observation whose evidence dies with
the session is incomplete.

**Scope at logging time:** `generalizable` means the Principle is written
without project-specific names/paths/domains and would hold in any project
— a real candidate for promotion into the shared `discovery-patterns.md`
registry. `project-specific` means it only matters here; don't force a
generalisation that doesn't hold.

**Scope vs Applies broadly — two independent axes, don't conflate them:**
`Scope` asks whether the lesson travels *across projects* (candidate for
the shared `discovery-patterns.md` registry). `Applies broadly` asks
whether it travels *across components within this project* (candidate for
promotion to this project's own `harness-observations/principles.md` —
see Principle Propagation below). An observation can be `project-specific`
in Scope while still `Applies broadly: yes` — e.g. "every sensor in this
repo that shells out to a Python venv silently no-ops when the venv isn't
activated" is useless as a general registry pattern but very much a
project-wide principle worth checking every component against.

Citing an observation elsewhere (a proposal, a review, a reply)? The
number must come from the entry's literal `### Observation N:` header —
never a search tool's line number (references/log-mechanics.md has the
grep pitfall and a sanity check).

## Principle Propagation

`principles.md` holds durable lessons that generalise across components
*within this project* — the `Applies broadly` axis above, not `Scope`.
Unlike an actual harness component, `principles.md` is this skill's own
working state (like `log.md`), so it is written directly rather than
staged as a proposal — but with the same care: read the live file
immediately before writing, mutate one numbered principle at a time, never
a full-file rewrite from a stale snapshot. Template: references/log-mechanics.md.

**When to propose promotion:** an observation is logged with
`**Applies broadly:** yes` (obvious at logging time), or review Step 3/4
(references/review-process.md) surfaces that a Principle written for one
component actually holds for several.

**Interactive session:** ask once — "this seems to apply beyond
[component] — add it as a project principle?" — before writing.
**Autonomous/scheduled review:** promote directly (no user present to ask)
and list every newly promoted principle in the review summary — this is
safe precisely because it's the observer's own notes, not a change to the
project's actual harness; the never-auto-apply rule (Acting on
Observations) governs writes to harness components, not to this skill's
own bookkeeping.

## Self-Observation

This skill's own files are harness components too — a guide, like any
other. Watch for its own blind spots (a description that doesn't trigger
reliably, a step that's ambiguous, a reference that's stale) exactly as
you would for any other component, and log them the same way, with
`**Component:** harness-observer itself`. Proposals about
`[harness-observer home]` files are staged the same as any other proposal
(see references/review-process.md) but flagged
`**Target:** harness-observer install`, not the observed project — so the
user knows to apply it there instead.

## Archival on Write

On every log write, first move already-resolved (`ACTIONED`/`DECLINED`,
both dated) entries to `harness-observations/archive.md`, verbatim, under
a `## Archived [YYYY-MM-DD]` heading — history, not a summary.
`PROPOSED (YYYY-MM-DD)` entries stay in the active log; they're not
resolved yet. Full mechanics (which entries qualify, the safety sequence
to follow, why `harness-inventory.md` is exempt): references/log-mechanics.md.

## Surfacing Protocol

Default: at end of session, as a grouped summary — improvements grouped by
component, new-component candidates listed separately; for each, one
sentence plus suggested classification; ask which to act on. Surface
earlier when an observation needs user input to be complete, when a sensor
is actively producing wrong signals right now, or when observations
cluster on one component.

**Default to log-and-defer.** Surfacing an observation is not an invitation
to act on it. State that it's logged for the next review, and stop.
Don't routinely offer a binary "propose now vs leave for next review"
choice — for users who run regular reviews that's unwanted friction every
session. If the user has expressed a standing preference to always defer,
suppress the offer entirely.

**Self-check before surfacing:** observations were logged throughout the
whole session (including discussion phases); logged silently; each follows
Issue → Root cause → Suggested improvement → Principle, with Root cause
either a real diagnosis or `N/A — confirmation` (never blank, never a
restatement of Issue); each carries Component, Registry pattern,
Classification, Scope, and Applies broadly; no generalizable-scope
Principle contains project-identifying paths or names. Finally, run the
survival check from references/log-mechanics.md: grep for every entry
number this session wrote and confirm each exists exactly once. Fix
failures before surfacing.

## Acting on Observations

Act only in three contexts: (1) the comprehensive review (load
references/review-process.md); (2) an explicit user request ("stage a
proposal for X", "act on observation #N"); (3) noting in-session that a
component is producing actively wrong signals right now, so the user
isn't blindsided — but even then, **do not edit the component directly.**

**Never auto-apply, in any context, at any confidence level.** Unlike a
self-contained instruction file, most harness components here are
arbitrary external tooling — CI configs, lint rules, other tools' spec
files — often under change control the user doesn't control unilaterally.
The only writable action this skill takes against a harness component is
staging a proposal in `harness-updates/proposed/`. The user reviews and
applies it themselves; only then does it move to `harness-updates/applied/`
and the linked observations get marked ACTIONED.

