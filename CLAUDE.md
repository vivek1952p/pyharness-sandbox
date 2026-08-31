# invoice-cli — agent instructions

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

## Project conventions

- Money is always `decimal.Decimal`, never `float`. See
  docs/adr/0001-use-decimal-for-money.md. Not currently enforced by lint.
- Type hints are required on public functions in `src/`; `mypy --strict`
  runs in CI only, not in the pre-commit hook.
- One test file per module under `tests/`.
