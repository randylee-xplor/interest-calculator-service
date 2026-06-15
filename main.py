# Entry point for the three required challenge scenarios.

from decimal import Decimal
from src.card_type import CardType
from src.credit_card import CreditCard
from src.wallet import Wallet
from src.person import Person
from src.interest_calculator_service import InterestCalculatorService, PersonInterestReport

def _card(name: str, card_type: CardType, balance: str = "100.00") -> CreditCard:
    return CreditCard(name=name, card_type=card_type, balance=Decimal(balance))

def _print_report(report: PersonInterestReport) -> None:
    print(f"\n  Person : {report.person_name}")
    print(f"  Total  : ${report.total_interest:.2f}")
    for wr in report.wallet_reports:
        print(f"    Wallet '{wr.wallet_name}' : ${wr.total_interest:.2f}")
        for cr in wr.card_reports:
            print(f"      {cr.card_name:<20} ({cr.card_type:<12}) "
                  f"balance=${cr.balance:.2f}  interest=${cr.interest:.2f}")

service = InterestCalculatorService()

def scenario_1() -> None:
    # 1 person · 1 wallet · 3 cards (Visa, Mastercard, Discover) · $100 each
    # Reports: total interest for the person + interest per card
    # Expected: Visa $10 + Mastercard $5 + Discover $1 = $16.00 total
    print("Scenario 1 — 1 person, 1 wallet, 3 cards")

    wallet = Wallet("Main Wallet")
    wallet.add_card(_card("Visa Card",       CardType.VISA))
    wallet.add_card(_card("Mastercard Card", CardType.MASTERCARD))
    wallet.add_card(_card("Discover Card",   CardType.DISCOVER))

    person = Person("Alice")
    person.add_wallet(wallet)

    _print_report(service.report_for_person(person))


def scenario_2() -> None:
    # 1 person · 2 wallets · $100 per card
    # Reports: total interest for the person + interest per wallet
    # Wallet 1: Visa ($10) + Discover ($1) = $11.00
    # Wallet 2: Mastercard ($5)
    # Expected total: $16.00
    print("Scenario 2 — 1 person, 2 wallets")

    wallet1 = Wallet("Wallet 1")
    wallet1.add_card(_card("Visa Card",     CardType.VISA))
    wallet1.add_card(_card("Discover Card", CardType.DISCOVER))

    wallet2 = Wallet("Wallet 2")
    wallet2.add_card(_card("Mastercard Card", CardType.MASTERCARD))

    person = Person("Bob")
    person.add_wallet(wallet1)
    person.add_wallet(wallet2)

    _print_report(service.report_for_person(person))


def scenario_3() -> None:
    # 2 people · 1 wallet each · Mastercard + Visa ($100 each)
    # Reports: total interest per person
    # Expected: $15.00 each (Mastercard $5 + Visa $10)
    print("Scenario 3 — 2 people, 1 wallet each")

    wallet1 = Wallet("Person 1 Wallet")
    wallet1.add_card(_card("Mastercard", CardType.MASTERCARD))
    wallet1.add_card(_card("Visa",       CardType.VISA))

    wallet2 = Wallet("Person 2 Wallet")
    wallet2.add_card(_card("Visa",       CardType.VISA))
    wallet2.add_card(_card("Mastercard", CardType.MASTERCARD))

    person1 = Person("Person 1")
    person1.add_wallet(wallet1)

    person2 = Person("Person 2")
    person2.add_wallet(wallet2)

    reports = service.report_for_people([person1, person2])
    for report in reports:
        _print_report(report)


if __name__ == "__main__":
    scenario_1()
    scenario_2()
    scenario_3()
    print()
