# Unit tests for interest rate strategies and the factory.

import unittest
from decimal import Decimal
from src.card_type import (
    CardType,
    VisaInterestRateStrategy,
    MastercardInterestRateStrategy,
    DiscoverInterestRateStrategy,
    get_interest_rate_strategy,
)

class TestInterestRateStrategies(unittest.TestCase):

    def test_visa_monthly_rate_is_10_percent(self):
        strategy = VisaInterestRateStrategy()
        self.assertEqual(strategy.monthly_rate(), Decimal("0.10"))

    def test_mastercard_monthly_rate_is_5_percent(self):
        strategy = MastercardInterestRateStrategy()
        self.assertEqual(strategy.monthly_rate(), Decimal("0.05"))

    def test_discover_monthly_rate_is_1_percent(self):
        strategy = DiscoverInterestRateStrategy()
        self.assertEqual(strategy.monthly_rate(), Decimal("0.01"))

class TestInterestRateStrategyFactory(unittest.TestCase):

    def test_factory_returns_visa_strategy(self):
        strategy = get_interest_rate_strategy(CardType.VISA)
        self.assertIsInstance(strategy, VisaInterestRateStrategy)

    def test_factory_returns_mastercard_strategy(self):
        strategy = get_interest_rate_strategy(CardType.MASTERCARD)
        self.assertIsInstance(strategy, MastercardInterestRateStrategy)

    def test_factory_returns_discover_strategy(self):
        strategy = get_interest_rate_strategy(CardType.DISCOVER)
        self.assertIsInstance(strategy, DiscoverInterestRateStrategy)

    def test_factory_raises_for_unknown_type(self):
        #Ensure adding a new CardType without a strategy is caught early
        fake_type = object()
        with self.assertRaises((ValueError, AttributeError, KeyError)):
            get_interest_rate_strategy(fake_type)

if __name__ == "__main__":
    unittest.main()
