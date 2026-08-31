# Plan: Percentage discounts

1. Add `discount_rate: Decimal` field to `LineItem` in
   `src/invoice_cli/models.py`, defaulting to `Decimal("0")`.
2. Validate the rate in `__post_init__` (dataclass), raising `ValueError`
   outside `[0, 1]`.
3. Update `LineItem.total` to apply the discount.
4. Update `render()` in `src/invoice_cli/cli.py` to show a `(-10%)`
   suffix when `discount_rate > 0`.
5. Add/extend tests in `tests/test_models.py` covering the acceptance
   criteria.
6. Follow the money-conventions skill: `discount_rate` is a `Decimal`,
   never a `float`.

No changes needed to CI, lint config, or the pre-commit hook for this
feature — it's pure application logic.
