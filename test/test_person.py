# Unit tests for the Person model.

import unittest
from decimal import Decimal
from src.card_type import CardType
from src.credit_card import CreditCard
from src.wallet import Wallet
from src.person import Person

def _wallet_with_visa(name: str) -> Wallet:
    wallet = Wallet(name)
    wallet.add_card(CreditCard("Visa", CardType.VISA, Decimal("100.00")))
    return wallet

class TestPerson(unittest.TestCase):

    def test_person_with_no_wallets_has_zero_interest(self):
        person = Person("Alice")
        self.assertEqual(person.calculate_total_interest(), Decimal("0"))

    def test_person_with_one_wallet(self):
        person = Person("Alice")
        person.add_wallet(_wallet_with_visa("Wallet 1"))
        self.assertEqual(person.calculate_total_interest(), Decimal("10.00"))

    def test_person_total_sums_across_wallets(self):
        person = Person("Alice")
        person.add_wallet(_wallet_with_visa("Wallet 1"))
        person.add_wallet(_wallet_with_visa("Wallet 2"))
        self.assertEqual(person.calculate_total_interest(), Decimal("20.00"))

    def test_wallets_property_returns_copy(self):
        person = Person("Alice")
        person.add_wallet(_wallet_with_visa("Wallet 1"))
        wallets = person.wallets
        wallets.clear()
        self.assertEqual(len(person.wallets), 1)

    def test_person_name_is_accessible(self):
        person = Person("Bob")
        self.assertEqual(person.name, "Bob")

if __name__ == "__main__":
    unittest.main()
