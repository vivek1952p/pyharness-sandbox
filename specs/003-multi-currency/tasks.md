# Tasks: Multi-currency invoices

- [ ] Add `currency` field to `LineItem` and `Invoice`
- [ ] Validate matching currency across all items in `__post_init__`
- [ ] Update `render()` to show the currency code
- [ ] Update `export.py`'s `to_json` if Feature 002 has landed
- [ ] Add tests for: default USD, explicit EUR, mixed-currency
      `ValueError`
- [ ] Run `ruff check .`, `mypy src`, `pytest`
- [ ] Add a CHANGELOG.md entry
