# Feature 002: Export an invoice to JSON

## Problem

`invoice_cli` can only print a human-readable invoice. Downstream tooling
(e.g. an accounting system) needs a machine-readable export.

## Requirements

- New function `to_json(invoice: Invoice) -> str` in a new module
  `src/invoice_cli/export.py`.
- Output includes `customer`, and for each item: `description`,
  `quantity`, `unit_price`, `total`; plus the invoice `total`.
- Money values must serialize as JSON strings (e.g. `"9.99"`), never as
  JSON numbers — a JSON float would reintroduce the precision problem
  `Decimal` exists to avoid (see docs/adr/0001-use-decimal-for-money.md).
- New CLI flag: `invoice_cli --format json` prints the JSON export instead
  of the human-readable render.

## Acceptance criteria

- `to_json(invoice)` returns valid JSON (round-trips through
  `json.loads`).
- Every money field in the parsed JSON is a `str`, not a `float`/`int`.
- `python -m invoice_cli.cli --format json` produces the JSON export on
  stdout.

## Out of scope

- Reading invoices back in from JSON (import).
- Any other export format (CSV, PDF).
