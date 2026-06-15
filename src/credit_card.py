# CreditCard domain model.
#
# Holds a card's identifying info, balance, and the strategy used to
# compute its monthly interest.
from decimal import Decimal
from src.card_type import CardType, InterestRateStrategy, get_interest_rate_strategy
from decimal import Decimal

class CreditCard:
    # Represents a single credit card with a balance and an interest rate strategy.
    def __init__(
        self,
        name: str,
        card_type: CardType,
        balance: Decimal,
        strategy: InterestRateStrategy | None = None,
    ) -> None:
        if balance < Decimal("0"):
            raise ValueError("Balance cannot be negative.")
        self._name = name
        self._card_type = card_type
        self._balance = balance
        self._strategy = strategy or get_interest_rate_strategy(card_type)

    @property
    def name(self) -> str:
        return self._name

    @property
    def card_type(self) -> CardType:
        return self._card_type

    @property
    def balance(self) -> Decimal:
        return self._balance

    # Return balance × monthly rate (simple interest, one month only).
    def calculate_monthly_interest(self) -> Decimal:
        return self._balance * self._strategy.monthly_rate()

    def __repr__(self) -> str:
        return (
            f"CreditCard(name={self._name!r}, "
            f"type={self._card_type.value}, "
            f"balance={self._balance})"
        )
