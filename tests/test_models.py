from decimal import Decimal

from invoice_cli.models import Invoice, LineItem


def test_line_item_total() -> None:
    item = LineItem("Widget", 3, Decimal("9.99"))
    assert item.total == Decimal("29.97")


def test_invoice_total() -> None:
    invoice = Invoice(
        customer="Acme Co",
        items=[LineItem("Widget", 3, Decimal("9.99")), LineItem("Gadget", 1, Decimal("29.50"))],
    )
    assert invoice.total == Decimal("59.47")
