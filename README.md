# invoice-cli

A tiny CLI that renders invoices. Sandbox project for exercising
`harness-observer` against a Python-shaped project (its other test
projects so far are JS/Node).

## Conventions

- Money is always `decimal.Decimal`, never `float` (see
  [docs/adr/0001-use-decimal-for-money.md](docs/adr/0001-use-decimal-for-money.md)).
  Not enforced by lint today — reviewers catch violations by eye.
- Public functions in `src/` get type hints; `mypy --strict` is run in CI
  but not in the pre-commit hook, so a bad type can still be committed
  locally and only gets caught at CI time.
- Tests live under `tests/`, one test file per module in `src/invoice_cli/`.

## Development

```
pip install -e ".[dev]"
ruff check .
mypy src
pytest
```
