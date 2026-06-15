# End-to-end scenario tests for the Credit Card Interest Calculator.

import unittest
from decimal import Decimal
from src.card_type import CardType
from src.credit_card import CreditCard
from src.wallet import Wallet
from src.person import Person
from src.interest_calculator_service import InterestCalculatorService

def _card(name: str, card_type: CardType, balance: str = "100.00") -> CreditCard:
    return CreditCard(name=name, card_type=card_type, balance=Decimal(balance))

class TestScenario1_OnePersonOneWalletThreeCards(unittest.TestCase):
    # 1 person | 1 wallet | 3 cards (Visa, Mastercard, Discover) | $100 each.

    def setUp(self):
        wallet = Wallet("Main Wallet")
        wallet.add_card(_card("Visa Card",       CardType.VISA))
        wallet.add_card(_card("Mastercard Card", CardType.MASTERCARD))
        wallet.add_card(_card("Discover Card",   CardType.DISCOVER))

        self.person = Person("Alice")
        self.person.add_wallet(wallet)
        self.service = InterestCalculatorService()

    def test_total_interest_for_person(self):
        report = self.service.report_for_person(self.person)
        self.assertEqual(report.total_interest, Decimal("16.00"))

    def test_visa_card_interest(self):
        report = self.service.report_for_person(self.person)
        card_reports = report.wallet_reports[0].card_reports
        visa = next(r for r in card_reports if r.card_type == "Visa")
        self.assertEqual(visa.interest, Decimal("10.00"))

    def test_mastercard_card_interest(self):
        report = self.service.report_for_person(self.person)
        card_reports = report.wallet_reports[0].card_reports
        mc = next(r for r in card_reports if r.card_type == "Mastercard")
        self.assertEqual(mc.interest, Decimal("5.00"))

    def test_discover_card_interest(self):
        report = self.service.report_for_person(self.person)
        card_reports = report.wallet_reports[0].card_reports
        disc = next(r for r in card_reports if r.card_type == "Discover")
        self.assertEqual(disc.interest, Decimal("1.00"))

    def test_report_contains_correct_person_name(self):
        report = self.service.report_for_person(self.person)
        self.assertEqual(report.person_name, "Alice")

class TestScenario2_OnePersonTwoWallets(unittest.TestCase):
    # 1 person | 2 wallets.
    # Wallet 1: Visa ($100) + Discover ($100)
    # Wallet 2: Mastercard ($100)

    def setUp(self):
        wallet1 = Wallet("Wallet 1")
        wallet1.add_card(_card("Visa Card",    CardType.VISA))
        wallet1.add_card(_card("Discover Card", CardType.DISCOVER))

        wallet2 = Wallet("Wallet 2")
        wallet2.add_card(_card("Mastercard Card", CardType.MASTERCARD))

        self.person = Person("Bob")
        self.person.add_wallet(wallet1)
        self.person.add_wallet(wallet2)
        self.service = InterestCalculatorService()

    def test_total_interest_for_person(self):
        report = self.service.report_for_person(self.person)
        self.assertEqual(report.total_interest, Decimal("16.00"))

    def test_wallet1_interest(self):
        report = self.service.report_for_person(self.person)
        wallet1_report = next(r for r in report.wallet_reports if r.wallet_name == "Wallet 1")
        self.assertEqual(wallet1_report.total_interest, Decimal("11.00"))

    def test_wallet2_interest(self):
        report = self.service.report_for_person(self.person)
        wallet2_report = next(r for r in report.wallet_reports if r.wallet_name == "Wallet 2")
        self.assertEqual(wallet2_report.total_interest, Decimal("5.00"))

    def test_report_contains_two_wallet_reports(self):
        report = self.service.report_for_person(self.person)
        self.assertEqual(len(report.wallet_reports), 2)

class TestScenario3_TwoPeopleOneWalletEach(unittest.TestCase):
    # Person 1: wallet with Mastercard + Visa ($100 each)
    # Person 2: wallet with Visa + Mastercard ($100 each)

    def setUp(self):
        wallet1 = Wallet("Person 1 Wallet")
        wallet1.add_card(_card("Mastercard", CardType.MASTERCARD))
        wallet1.add_card(_card("Visa",       CardType.VISA))

        wallet2 = Wallet("Person 2 Wallet")
        wallet2.add_card(_card("Visa",       CardType.VISA))
        wallet2.add_card(_card("Mastercard", CardType.MASTERCARD))

        self.person1 = Person("Person 1")
        self.person1.add_wallet(wallet1)

        self.person2 = Person("Person 2")
        self.person2.add_wallet(wallet2)

        self.service = InterestCalculatorService()

    def test_person1_total_interest(self):
        report = self.service.report_for_person(self.person1)
        self.assertEqual(report.total_interest, Decimal("15.00"))

    def test_person2_total_interest(self):
        report = self.service.report_for_person(self.person2)
        self.assertEqual(report.total_interest, Decimal("15.00"))

    def test_person1_wallet_interest(self):
        report = self.service.report_for_person(self.person1)
        self.assertEqual(report.wallet_reports[0].total_interest, Decimal("15.00"))

    def test_person2_wallet_interest(self):
        report = self.service.report_for_person(self.person2)
        self.assertEqual(report.wallet_reports[0].total_interest, Decimal("15.00"))

    def test_batch_report_covers_both_people(self):
        reports = self.service.report_for_people([self.person1, self.person2])
        self.assertEqual(len(reports), 2)
        totals = {r.person_name: r.total_interest for r in reports}
        self.assertEqual(totals["Person 1"], Decimal("15.00"))
        self.assertEqual(totals["Person 2"], Decimal("15.00"))

if __name__ == "__main__":
    unittest.main()
