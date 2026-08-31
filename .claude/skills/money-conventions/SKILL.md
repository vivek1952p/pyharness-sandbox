---
name: money-conventions
description: >
  Enforces this project's money-handling convention: all monetary values
  use decimal.Decimal, never float. Use whenever writing or reviewing code
  that represents prices, totals, discounts, taxes, or any currency amount
  in invoice-cli. See docs/adr/0001-use-decimal-for-money.md for the
  rationale.
---

# Money Conventions

`invoice-cli` represents every monetary value as `decimal.Decimal`. This is
a project rule, not a suggestion — floating point silently loses precision
on currency math, and nothing in CI currently catches a `float` used for
money (see docs/adr/0001-use-decimal-for-money.md).

## When writing code

- Any new field, parameter, or return value representing money (price,
  total, discount, tax, balance) must be typed `Decimal`, never `float`
  or bare `int` divided by 100.
- Construct `Decimal` from a string literal (`Decimal("9.99")`), never
  from a float literal (`Decimal(9.99)`) — the latter inherits float
  imprecision at construction time.
- Percentage/rate values (e.g. a discount rate) should also be `Decimal`
  so multiplication stays exact.

## When reviewing code

- Grep for `float` in any diff touching `src/invoice_cli/`. A `float`
  near a money-shaped variable name (`price`, `total`, `amount`, `cost`,
  `discount`, `tax`) is a violation, not a style nit.
- If you find one, fix it before finishing the task — don't just leave a
  comment for later.

## Known gap

This rule is currently enforced only by this skill and by a reviewer's
attention — there is no ruff/mypy rule that flags `float` in a money
context. If you notice this rule getting missed anyway, that's exactly
the kind of gap harness-observer should log.
