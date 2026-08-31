# Environments, Activation Setup, and Handoff-Doc Mode

Load this for setup questions, the project-anchor vs harness-observer-home
distinction in practice, compaction/resume behaviour, or when running in an
environment without filesystem access.

## Project anchor vs harness-observer home

Two stable locations matter, and they're usually different:

- `[project anchor]` — the persistent root of the project *being observed*.
  Everything this skill writes about that project (`harness-inventory.md`,
  `harness-observations/`, `harness-updates/`) lives here. For a git repo,
  this is the main worktree root — never an ephemeral checkout
  (`.claude/worktrees/*`, a throwaway clone, a CI sandbox); state written
  there is torn down with the checkout and silently lost.
- `[harness-observer home]` — this skill's own install location (e.g.
  `.claude/skills/harness-observer/` at user or project scope). Only
  relevant when a proposal targets the skill's own files (see SKILL.md,
  Self-Observation) — a proposal with
  `**Target:** harness-observer install` still gets staged under the
  *observing* project's `harness-updates/proposed/`, but the user applies
  it at this location, not at `[project anchor]`.

If a session is running from inside an ephemeral checkout of the project
being observed, warn the user and re-anchor on the project's stable root
before creating or writing anything (SKILL.md, Session Start step 1).

## Recommended activation setup

Description-level matching alone can miss invocation when the agent is
focused on the task, so pair the skill with a configuration-level
instruction (AGENTS.md, CLAUDE.md, project instructions, or equivalent).
Two variants are supported — pick one per project; see Activation Modes
below for the trade-off. The default recommendation is the
**approval-gated** snippet, since it asks before spending any tokens:

```
At the start of any task-oriented session, ask the user a single one-line
yes/no — "Run harness-observer for this session?" — before invoking the
harness-observer skill. Only proceed with Session Start Protocol step 1
onward if they confirm. If they decline or don't respond, skip the skill
entirely for this session: no discovery scan, no reference loads, no
directory creation, no logging. Ask again next session — a decline is
per-session, not a standing preference, unless the user says otherwise.

When a harness component (skill, config, spec, sensor) is loaded or
triggered during a session where the observer is active, check
harness-observations/log.md for OPEN or PROPOSED observations tagged to
it. Apply their insights to the current work even if the component hasn't
been updated yet — this enables immediate application before an
observation is permanently resolved via review.
```

**Config detection (once per session):** with filesystem access, check
`[project anchor]`'s AGENTS.md/CLAUDE.md (or equivalent) for a harness-
observer activation instruction — suggest adding it if absent, creating
the file if none exists. Without filesystem access, check the system
prompt / project instructions and suggest the user add it there. Keep the
suggestion to a sentence or two. Default to suggesting the approval-gated
snippet; mention automatic mode only as the alternative for a user who'd
rather never be asked.

## Activation Modes

The activation instruction above can be phrased two ways. Which one is in
`[project anchor]`'s AGENTS.md/CLAUDE.md determines what SKILL.md's Session
Start Protocol step 0 does.

**Approval-gated (default).** The snippet as shown above. At the start of
every session the skill asks a single one-line yes/no before doing
anything else. On yes, it runs its full Session Start Protocol: discovery
scan, the two mandatory reference loads, inventory refresh, log/principles
checks. On no or no response, it skips all of that for the session — no
scan, no reference loads, no directory creation, no logging — and asks
again next session. A project with no activation instruction at all, or
one the skill can't confidently classify, is treated as approval-gated too
(see "Switching modes" below) — asking is the safe default because it
never spends tokens the user didn't agree to.

**Automatic (opt-out).** Use this snippet instead for a project where you
never want to be interrupted by the question — e.g. a long-running or
CI-driven session where every observation matters more than the per-session
token cost:

```
At the start of any task-oriented session — any interaction where you will
use tools and produce deliverables — invoke the harness-observer skill
before beginning work. This ensures harness gaps, corrections, and dead or
noisy sensors are captured throughout the session.

When a harness component (skill, config, spec, sensor) is loaded or
triggered, check harness-observations/log.md for OPEN or PROPOSED
observations tagged to it. Apply their insights to the current work even
if the component hasn't been updated yet — this enables immediate
application before an observation is permanently resolved via review.
```

The saving from approval-gated mode is real because the expensive parts —
the discovery scan (reading candidate files across the project) and the
two reference files flagged "mandatory load every session" in SKILL.md —
only happen after the user opts in for that session. A declined session
costs one short question and nothing else: no scan, no reference loads, no
inventory write.

The cost: a session the user declines produces zero observations, so
corrections and gaps from that session are silently lost rather than
logged. This is an explicit trade the user is opting into, not a bug — if
they want the safety net back for a given session, they just answer yes.
Automatic mode avoids this cost entirely, at the price of always paying
the session-start scan.

**Switching modes:** editing the AGENTS.md/CLAUDE.md instruction text is
enough; there's no separate config file to update. If the skill notices
the instruction present but ambiguous (doesn't clearly match either
snippet), treat it as approval-gated — never silently assume automatic,
since that could spend session-start tokens the user never agreed to.

**Anti-pattern:** don't chain activation through another skill — load
harness-observer and related skills independently from configuration; a
broken chain silences all observation activity.

**If AGENTS.md/CLAUDE.md (or the equivalent config) is governance-
protected:** some setups guard shared config files with hooks or
file-protection rules that deny agent edits. If an edit is denied, never
retry blindly and never attempt to bypass the guard — a denial is the
governance system working as intended, and a silent skip is just as bad
(the user believes activation is set up when only description-level
matching is active). Surface the denial and offer fallbacks: (a) ask the
user to paste the activation block in themselves; (b) if the environment
provides its own temporary-authorization mechanism, ask the user to
authorize the edit through it and revoke afterward; (c) where the platform
supports unguarded project-level instruction files, add the instruction
there instead. Never assume unrestricted edit access to governance-tracked
config — many setups gate exactly those files, and this skill's own
never-auto-apply rule (SKILL.md, Acting on Observations) means activation
config is the *one* file it might otherwise be tempted to edit directly;
treat it with the same staging discipline as everything else if governance
denies a direct write.

## Compaction behaviour

When context compacts mid-task, the AGENTS.md/CLAUDE.md structural trigger
re-invokes this skill on the resumed session automatically (the resumed
session reads the config anew). Observations before and after compaction
append to the same log with continuous numbering — this is the main reason
the structural trigger exists, since a resumed session's opening message
may not match the description's triggers.

## Handoff-doc mode (no persistent storage)

Discovery fundamentally needs to read the project's files to be useful —
unlike a single-artifact observer that can reason from a skill's name and
description alone in pure chat, this skill can't discover a harness it
can't see. In an environment with no filesystem/repo access at all,
degrade explicitly rather than guessing:

1. Tell the user discovery can't run without file access; ask them to
   paste in the relevant files/config, or describe the harness components
   verbally, and work from that instead.
2. Collect observations in-session against whatever was described, and
   deliver them in a structured handoff document the user stores and
   pastes into the next (file-access-capable) session:

```markdown
# Harness Observation Handoff: [Session Topic]

**Date:** [date]
**Context:** [what was worked on; what the next session needs to know]
**Project:** [short label]

## Components Described (not independently discovered)
[list, with the user's own description of each]

## Observations Logged
[full entries in standard format]

## Principles (current, if known)
[active or newly suggested]

## Action Items
[next steps with enough context to resume, including "run discovery once
file access is available"]
```

## Handoff-doc analysis (when one arrives)

1. Log all explicitly stated observations first, unfiltered.
2. Run a real discovery scan against the project now that file access is
   available — don't just trust the handoff doc's component list, which
   was necessarily incomplete without a scan.
3. Then read every section asking what gaps or component candidates are
   *implied* but unstated — handoff docs carry signal beyond what was
   captured live (action items may imply a missing guide; open questions
   may signal an ambiguity no sensor catches).
4. Attribute derived observations as coming from handoff-doc analysis, not
   the original session.
