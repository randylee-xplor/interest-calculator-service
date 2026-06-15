# InterestCalculatorService

# Application service responsible for generating structured interest reports
# for people, wallets, and cards.

from dataclasses import dataclass, field
from decimal import Decimal
from src.person import Person
from src.wallet import Wallet
from src.credit_card import CreditCard

@dataclass
class CardInterestReport:
    card_name: str
    card_type: str
    balance: Decimal
    interest: Decimal

@dataclass
class WalletInterestReport:
    wallet_name: str
    total_interest: Decimal
    card_reports: list[CardInterestReport] = field(default_factory=list)

@dataclass
class PersonInterestReport:
    person_name: str
    total_interest: Decimal
    wallet_reports: list[WalletInterestReport] = field(default_factory=list)

class InterestCalculatorService:

    def report_for_person(self, person: Person) -> PersonInterestReport:
        # Full report: total interest + per-wallet + per-card breakdown.
        wallet_reports = [self._wallet_report(w) for w in person.wallets]
        return PersonInterestReport(
            person_name=person.name,
            total_interest=person.calculate_total_interest(),
            wallet_reports=wallet_reports,
        )

    def report_for_people(self, people: list[Person]) -> list[PersonInterestReport]:
        return [self.report_for_person(p) for p in people]

    def _wallet_report(self, wallet: Wallet) -> WalletInterestReport:
        card_reports = [self._card_report(c) for c in wallet.cards]
        return WalletInterestReport(
            wallet_name=wallet.name,
            total_interest=wallet.calculate_total_interest(),
            card_reports=card_reports,
        )

    def _card_report(self, card: CreditCard) -> CardInterestReport:
        return CardInterestReport(
            card_name=card.name,
            card_type=card.card_type.value,
            balance=card.balance,
            interest=card.calculate_monthly_interest(),
        )
