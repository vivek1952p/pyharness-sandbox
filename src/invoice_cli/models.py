from dataclasses import dataclass
from decimal import Decimal


@dataclass
class LineItem:
    description: str
    quantity: int
    unit_price: Decimal

    @property
    def total(self) -> Decimal:
        return self.unit_price * self.quantity


@dataclass
class Invoice:
    customer: str
    items: list[LineItem]

    @property
    def total(self) -> Decimal:
        return sum((item.total for item in self.items), Decimal("0"))
