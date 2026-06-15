# Unit tests for the Wallet model.

import unittest
from decimal import Decimal
from src.card_type import CardType
from src.credit_card import CreditCard
from src.wallet import Wallet

def _card(card_type: CardType, balance: str = "100.00") -> CreditCard:
    return CreditCard(
        name=f"{card_type.value} card",
        card_type=card_type,
        balance=Decimal(balance),
    )

class TestWallet(unittest.TestCase):

    def test_empty_wallet_has_zero_interest(self):
        wallet = Wallet("Empty Wallet")
        self.assertEqual(wallet.calculate_total_interest(), Decimal("0"))

    def test_single_card_interest(self):
        wallet = Wallet("Wallet")
        wallet.add_card(_card(CardType.VISA))
        self.assertEqual(wallet.calculate_total_interest(), Decimal("10.00"))

    def test_multiple_cards_interest_is_summed(self):
        wallet = Wallet("Wallet")
        wallet.add_card(_card(CardType.VISA))
        wallet.add_card(_card(CardType.MASTERCARD))
        wallet.add_card(_card(CardType.DISCOVER))
        self.assertEqual(wallet.calculate_total_interest(), Decimal("16.00"))

    def test_cards_property_returns_copy(self):
        wallet = Wallet("Wallet")
        wallet.add_card(_card(CardType.VISA))
        cards = wallet.cards
        cards.clear()
        self.assertEqual(len(wallet.cards), 1)

    def test_wallet_name_is_accessible(self):
        wallet = Wallet("My Wallet")
        self.assertEqual(wallet.name, "My Wallet")

if __name__ == "__main__":
    unittest.main()
