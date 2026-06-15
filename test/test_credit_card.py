# Unit tests for the CreditCard model.

import unittest
from decimal import Decimal
from src.card_type import CardType, InterestRateStrategy
from src.credit_card import CreditCard

class FixedRateStrategy(InterestRateStrategy):
    def __init__(self, rate: str):
        self._rate = Decimal(rate)

    def monthly_rate(self) -> Decimal:
        return self._rate

class TestCreditCard(unittest.TestCase):

    def _make_card(self, balance: str, rate: str) -> CreditCard:
        return CreditCard(
            name="Test Card",
            card_type=CardType.VISA,
            balance=Decimal(balance),
            strategy=FixedRateStrategy(rate),
        )
    
    def test_interest_is_balance_times_rate(self):
        card = self._make_card(balance="100.00", rate="0.10")
        self.assertEqual(card.calculate_monthly_interest(), Decimal("10.00"))

    def test_interest_with_zero_balance_is_zero(self):
        card = self._make_card(balance="0.00", rate="0.10")
        self.assertEqual(card.calculate_monthly_interest(), Decimal("0.00"))

    def test_interest_with_fractional_balance(self):
        card = self._make_card(balance="99.99", rate="0.10")
        self.assertAlmostEqual(
            float(card.calculate_monthly_interest()), 9.999, places=3
        )

    def test_visa_card_uses_10_percent_rate_by_default(self):
        card = CreditCard("Visa Card", CardType.VISA, Decimal("100.00"))
        self.assertEqual(card.calculate_monthly_interest(), Decimal("10.00"))

    def test_mastercard_uses_5_percent_rate_by_default(self):
        card = CreditCard("MC Card", CardType.MASTERCARD, Decimal("100.00"))
        self.assertEqual(card.calculate_monthly_interest(), Decimal("5.00"))

    def test_discover_uses_1_percent_rate_by_default(self):
        card = CreditCard("Disc Card", CardType.DISCOVER, Decimal("100.00"))
        self.assertEqual(card.calculate_monthly_interest(), Decimal("1.00"))

    def test_negative_balance_raises_value_error(self):
        with self.assertRaises(ValueError):
            CreditCard("Bad Card", CardType.VISA, Decimal("-0.01"))

    def test_card_exposes_name(self):
        card = CreditCard("My Visa", CardType.VISA, Decimal("50.00"))
        self.assertEqual(card.name, "My Visa")

    def test_card_exposes_card_type(self):
        card = CreditCard("My Visa", CardType.VISA, Decimal("50.00"))
        self.assertEqual(card.card_type, CardType.VISA)

    def test_card_exposes_balance(self):
        card = CreditCard("My Visa", CardType.VISA, Decimal("50.00"))
        self.assertEqual(card.balance, Decimal("50.00"))

if __name__ == "__main__":
    unittest.main()
