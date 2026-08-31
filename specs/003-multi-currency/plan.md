# Plan: Multi-currency invoices

1. Add `currency: str = "USD"` to both `LineItem` and `Invoice` in
   `src/invoice_cli/models.py`.
2. Validate in `Invoice.__post_init__`: every item's `currency` must
   equal the invoice's `currency`, else `ValueError`.
3. Update `render()` in `src/invoice_cli/cli.py` to suffix each amount
   with the currency code.
4. If Feature 002 (JSON export) has already landed, update
   `src/invoice_cli/export.py` to include `currency` in the JSON output
   too — don't let the two features drift out of sync.
5. Extend `tests/test_models.py` (and `tests/test_export.py` if present)
   for the acceptance criteria.
6. Follow the money-conventions skill: currency is a plain `str` (an ISO
   code, not a monetary amount), only the amounts themselves stay
   `Decimal`.
