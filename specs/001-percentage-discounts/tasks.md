# Tasks: Percentage discounts

- [ ] Add `discount_rate` field to `LineItem` with validation
- [ ] Update `LineItem.total` to apply the discount
- [ ] Update `render()` to display the discount
- [ ] Add tests for: discounted total, no-discount regression, invalid
      rate raises `ValueError`, mixed discounted/non-discounted invoice
      total
- [ ] Run `ruff check .`, `mypy src`, `pytest`
- [ ] Add a CHANGELOG.md entry (see changelog-entry skill)
