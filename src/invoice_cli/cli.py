from decimal import Decimal

from invoice_cli.models import Invoice, LineItem


def render(invoice: Invoice) -> str:
    lines = [f"Invoice for {invoice.customer}", "-" * 30]
    for item in invoice.items:
        lines.append(f"{item.description:<20} {item.total:>8}")
    lines.append("-" * 30)
    lines.append(f"{'TOTAL':<20} {invoice.total:>8}")
    return "\n".join(lines)


def main() -> None:
    invoice = Invoice(
        customer="Acme Co",
        items=[
            LineItem("Widget", 3, Decimal("9.99")),
            LineItem("Gadget", 1, Decimal("29.50")),
        ],
    )
    print(render(invoice))


if __name__ == "__main__":
    main()
