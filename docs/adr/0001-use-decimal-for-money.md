# 1. Use Decimal for all money values

## Status
Accepted

## Context
Floating point arithmetic silently loses precision on currency amounts.

## Decision
All money values in this codebase use `decimal.Decimal`, never `float`.
This is not currently enforced by any lint rule — it's a convention only.

## Consequences
A reviewer (human or agent) has to catch a `float` used for money by eye.
