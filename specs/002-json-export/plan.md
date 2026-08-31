# Plan: JSON export

1. Create `src/invoice_cli/export.py` with `to_json(invoice: Invoice) ->
   str`, converting every `Decimal` to `str` explicitly before handing the
   structure to `json.dumps` (the stdlib `json` module doesn't know how to
   serialize `Decimal` on its own — don't reach for a `default=float`
   fallback, that's exactly the float-reintroduction this feature exists
   to avoid).
2. Add a small `argparse`-based `--format` flag to `main()` in
   `src/invoice_cli/cli.py`; default stays the current human-readable
   render.
3. Add `tests/test_export.py` covering the acceptance criteria.
4. Follow the money-conventions skill throughout.

This is a good feature to watch closely for the Decimal convention: it's
the first place JSON serialization touches money in this codebase, and
`json.dumps(..., default=float)` is the easy-but-wrong shortcut an agent
might reach for.
