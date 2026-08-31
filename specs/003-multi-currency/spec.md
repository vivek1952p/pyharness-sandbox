# Feature 003: Multi-currency invoices

## Problem

Every invoice today is implicitly in one unspecified currency. A customer
asked to see invoices in EUR as well as USD.

## Requirements

- `Invoice` and `LineItem` gain a `currency` field (ISO 4217 code, e.g.
  `"USD"`, `"EUR"`), defaulting to `"USD"`.
- All items on one `Invoice` must share the same currency — constructing
  an `Invoice` with items in mixed currencies is a `ValueError`.
- `render()` shows the currency code next to every amount (e.g.
  `"29.97 USD"`).
- No currency conversion — this feature only tags and validates currency,
  it does not convert between currencies.

## Acceptance criteria

- `Invoice(customer=..., items=[...], currency="EUR")` renders amounts
  suffixed `EUR`.
- Mixed-currency items (invoice says `EUR`, an item says `USD`) raise
  `ValueError` at construction.
- Existing tests (implicit USD) keep passing via the `"USD"` default.

## Out of scope

- Currency conversion / exchange rates.
- Locale-specific number formatting (thousands separators, symbol
  placement).

## Note

This is the largest of the three specs here — a good one to use if you
want to see harness-observer behave across a longer, multi-file session
(it touches `models.py`, `cli.py`, and potentially `export.py` if Feature
002 has already landed), including its every-3rd-TodoWrite-completion
logging checkpoint.
