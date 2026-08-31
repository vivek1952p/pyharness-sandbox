# harness-observer

**A skill that discovers your project's harness, then watches how well it works.**

Most projects accumulate a pile of things that shape or check what an
agent (or a human) produces: skill files, `AGENTS.md`/`CLAUDE.md`
instructions, OpenSpec or speckit-style specs, ESLint/type-checker configs,
CI gates, pre-commit hooks, a "Conventions" section buried in a README.
Nobody has a single list of all of it, and it doesn't get better on its
own — a rule that's wrong, missing, or ignored stays that way until someone
happens to notice and happens to fix it.

`harness-observer` is that noticing, formalised. It scans a project for
every one of those components (without being told what to look for),
classifies each one with a generic framework so a spec file and a Claude
skill and an ESLint rule are all reasoned about the same way, and logs
what it sees going right or wrong as work happens. Periodically it turns
the accumulated log into concrete, staged proposals — never applying
anything itself. You review and apply what's useful.

## The core idea

**Discover, don't assume.** Point it at a brand-new project and it doesn't
need to be told "this project uses OpenSpec" or "check the ESLint config"
— it scans, using a registry of known signatures
(`references/discovery-patterns.md`), and builds its own inventory.

**Classify generically, not tool-by-tool.** Whatever it finds gets run
through four questions (`references/classification-framework.md`): is it
a *guide* (read and followed) or a *sensor* (checks output and produces a
signal)? Does it act *feedforward* (before output exists) or *feedback*
(after)? Is checking it *computational* (deterministic — a linter) or
*inferential* (judgment-based — a prose convention)? What's it actually
regulating — maintainability, architecture fitness, or behavior? This is
what lets one skill reason about a Claude skill, an OpenSpec change file,
a `tsconfig.json`, and a GitHub Copilot agent file without separate
per-tool logic.

**Self-extending.** The first time it meets a harness shape it doesn't
recognise, it doesn't guess blindly — it checks whether the artifact
constrains or checks output in a repeatable way, classifies it if so, and
proposes adding the signature to the shared registry so every future
project benefits too (`references/unknown-pattern-handling.md`).

**Never auto-applies.** The only thing this skill ever writes to your
actual project's harness is a proposal file. It never edits a lint config,
a CI YAML, a spec, or a skill directly — you review every staged proposal
and apply it yourself.

## What's in this bundle

```
harness-observer/
├── README.md                          ← this file
├── SKILL.md                           ← the core loop; always loaded
└── references/
    ├── discovery-patterns.md          ← the signature registry (grows over time)
    ├── classification-framework.md    ← the guide/sensor lens
    ├── review-process.md              ← the periodic review procedure
    ├── unknown-pattern-handling.md    ← what to do with something new
    ├── environments.md                ← setup, activation, no-filesystem mode
    └── log-mechanics.md               ← numbering, concurrency safety, templates
```

`SKILL.md` plus these six reference files is the whole skill. `SKILL.md`
itself stays deliberately short — it's the concept and the process; the
low-level mechanics (numbering, concurrency safety, file templates) live in
`log-mechanics.md` and only get loaded the moment they're actually needed,
so a session that never logs anything never pays for them. Nothing else is
required — everything the skill produces about a specific project
(inventory, logs, proposals) is created fresh inside that project the
first time the skill runs there.

## Installing it

This skill isn't installed anywhere yet — it's just source files in this
folder. To actually use it with Claude Code, copy the whole
`harness-observer/` folder (keeping the `references/` subfolder intact)
into a skills directory Claude Code reads:

- **User-level** (available in every project on this machine):
  `~/.claude/skills/harness-observer/`
- **Project-level** (available only in one project):
  `<project>/.claude/skills/harness-observer/`

Either way, preserve the folder structure — `SKILL.md` at the top,
`references/` beside it with all six files.

### Making it fire reliably

A skill's `description` alone isn't a reliable trigger — Claude can miss
it when focused on a task. For it to actually run at the start of every
session, add an instruction to the project's `CLAUDE.md` / `AGENTS.md`.
The exact snippet to add is in `references/environments.md`; the short
version — **approval-gated by default**, so it asks before spending any
tokens:

```
At the start of any task-oriented session, ask "Run harness-observer for
this session?" before invoking it. Only proceed if the user confirms.
```

Answer no (or don't respond) and the skill skips the scan and reference
loads entirely for that session — near-zero cost. Answer yes and it runs
normally. It asks again next session either way.

If you'd rather never be asked and just want it running every session
unattended, use the **automatic** variant instead — see "Activation
Modes" in `references/environments.md`.

The skill itself will notice if no activation instruction is present the
first time it runs in a project and offer to add the approval-gated
snippet — you don't have to do this by hand, but it won't happen until the
skill is actually installed somewhere Claude Code loads it from.

## What happens the first time it runs in a project

1. It resolves the project's stable root (not an ephemeral git worktree or
   temp clone) and creates, if missing:
   ```
   harness-inventory.md
   harness-observations/
     log.md
     principles.md
     archive.md
     last-review-date.txt
   harness-updates/
     proposed/
     applied/
   ```
2. It scans the project — filenames and folder shapes first, then reads
   the content of anything that matches a known signature — and writes
   `harness-inventory.md`: every skill, agent config, spec file, sensor,
   and doc-embedded rule it found, each classified.
3. From then on, it watches the session for corrections, gaps, dead or
   noisy sensors, and confirmations, and logs them to
   `harness-observations/log.md` as they happen — silently, without
   interrupting the work.
4. At the end of the session (or earlier, if something needs your input
   or a sensor is actively misfiring), it surfaces a short grouped summary
   of what it logged.

Nothing about your actual project changes on its own. `harness-inventory.md`
and `harness-observations/` are the skill's own notes.

## How review works

Reviews (`references/review-process.md`) turn the accumulated log into
action: they cross-check every open observation against a fresh scan of
the project, cross-check against any principles the project has
accumulated, and draft one proposal per actionable item. This can run two
ways:

- **On request or as a 7-day fallback**, offered as a one-line prompt at
  session start if the log has a backlog — never forced.
- **On a schedule**, if you set one up (the skill will offer to, and will
  check first whether your scheduler can actually reach the project's
  files before suggesting it).

Either way, review only ever *stages* proposals. Applying one — actually
editing the lint config, updating the skill, adding the CI check — is
always a manual step you take afterward.

## A note on scope

Not every finding needs to travel. An observation can be:

- **project-specific vs. generalizable** (`Scope`) — does the lesson only
  matter here, or would it hold in any project? Generalizable findings
  about a *new kind of harness component* are candidates for the shared
  `discovery-patterns.md` registry.
- **narrow vs. applies broadly** (`Applies broadly`) — does the lesson
  only concern one component, or several components in *this* project?
  Broad findings within a project get promoted to that project's own
  `harness-observations/principles.md`.

These are independent — a lesson can be specific to one project but still
apply to many components within it, or vice versa.

## Safety properties, summarised

- Discovery only reads; it never modifies a file while scanning.
- The only file this skill ever writes directly to your harness is
  nothing — proposals are the only output, and they land in
  `harness-updates/proposed/`, never in the actual component.
- `harness-inventory.md`, `harness-observations/log.md`, and
  `harness-observations/principles.md` are the skill's *own* notes, not
  part of your project's harness — those it does write directly, with
  concurrency-safe append/mutation rules so parallel sessions can't
  silently clobber each other's entries.
- Nothing is ever auto-applied, in interactive or scheduled mode, at any
  confidence level.
