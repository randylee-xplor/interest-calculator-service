# Person domain model.
#
# The top-level aggregate: a person owns wallets, and their total interest
# is the sum of interest across all wallets they hold.

from decimal import Decimal
from src.wallet import Wallet


class Person:
    # A person who owns one or more wallets.
    def __init__(self, name: str) -> None:
        self._name = name
        self._wallets: list[Wallet] = []

    def add_wallet(self, wallet: Wallet) -> None:
        self._wallets.append(wallet)

    @property
    def name(self) -> str:
        return self._name

    @property
    def wallets(self) -> list[Wallet]:
        return list(self._wallets)

    def calculate_total_interest(self) -> Decimal:
        # Sum of interest across all wallets owned by this person.
        return sum(
            (wallet.calculate_total_interest() for wallet in self._wallets),
            Decimal("0"),
        )

    def __repr__(self) -> str:
        return f"Person(name={self._name!r}, wallets={self._wallets})"
