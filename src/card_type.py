# Card type definitions and interest rate strategies.
#
# To add a new card type: add a value to CardType, create a strategy class,
# and register it in _STRATEGY_MAP.

from abc import ABC, abstractmethod
from decimal import Decimal
from enum import Enum

class CardType(Enum):
    VISA = "Visa"
    MASTERCARD = "Mastercard"
    DISCOVER = "Discover"

class InterestRateStrategy(ABC):
    @abstractmethod
    def monthly_rate(self) -> Decimal:
        """Return the monthly interest rate as a decimal fraction (e.g. 0.10)."""

class VisaInterestRateStrategy(InterestRateStrategy):
    def monthly_rate(self) -> Decimal:
        return Decimal("0.10")


class MastercardInterestRateStrategy(InterestRateStrategy):
    def monthly_rate(self) -> Decimal:
        return Decimal("0.05")


class DiscoverInterestRateStrategy(InterestRateStrategy):
    def monthly_rate(self) -> Decimal:
        return Decimal("0.01")

# Maps each CardType to its strategy class.
# Looked up at runtime via get_interest_rate_strategy().
_STRATEGY_MAP: dict[CardType, type[InterestRateStrategy]] = {
    CardType.VISA: VisaInterestRateStrategy,
    CardType.MASTERCARD: MastercardInterestRateStrategy,
    CardType.DISCOVER: DiscoverInterestRateStrategy,
}

def get_interest_rate_strategy(card_type: CardType) -> InterestRateStrategy:
    # Return a fresh strategy instance for the given card type.
    # Raises ValueError if card_type has no registered strategy,
    # which guards against adding a new CardType without a matching rate.
    strategy_class = _STRATEGY_MAP.get(card_type)
    if strategy_class is None:
        raise ValueError(f"No interest rate strategy registered for card type: {card_type}")
    return strategy_class()