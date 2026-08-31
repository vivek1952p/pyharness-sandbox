# Feature 001: Percentage discounts on line items

## Problem

`LineItem` has no way to represent a discount. Sales wants to knock a
percentage off individual items (e.g. "10% off this widget") and see it
reflected in the rendered invoice.

## Requirements

- `LineItem` gains an optional `discount_rate` (0 to 1, e.g. `0.10` for
  10% off). Default: no discount.
- `LineItem.total` reflects the discount: `unit_price * quantity * (1 -
  discount_rate)`.
- `render()` shows the discount percentage next to a discounted line, and
  still shows the correct total.
- Discount rate must be between 0 and 1 inclusive; anything else is a
  `ValueError` at construction time.

## Acceptance criteria

- A `LineItem` with `discount_rate=Decimal("0.10")`, `unit_price=Decimal("10.00")`,
  `quantity=2` has `total == Decimal("18.00")`.
- A `LineItem` with no discount behaves exactly as before (no regression).
- Constructing with `discount_rate=Decimal("1.5")` raises `ValueError`.
- `Invoice.total` still sums correctly when some items are discounted and
  some aren't.

## Out of scope

- Discounts applied at the invoice level (whole-invoice percentage off).
- Discount codes / coupons.
