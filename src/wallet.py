# Wallet domain model.
#
# A wallet is a named container for credit cards belonging to a person.
# Interest is aggregated across all cards it holds.

from decimal import Decimal
from src.credit_card import CreditCard


class Wallet:
    # A named collection of credit cards.

    def __init__(self, name: str) -> None:
        self._name = name
        self._cards: list[CreditCard] = []

    def add_card(self, card: CreditCard) -> None:
        self._cards.append(card)

    @property
    def name(self) -> str:
        return self._name

    @property
    def cards(self) -> list[CreditCard]:
        return list(self._cards)

    def calculate_total_interest(self) -> Decimal:
        # Sum of monthly interest across all cards in this wallet.
        return sum(
            (card.calculate_monthly_interest() for card in self._cards),
            Decimal("0"),
        )

    def __repr__(self) -> str:
        return f"Wallet(name={self._name!r}, cards={self._cards})"
