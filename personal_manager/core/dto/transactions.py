from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from typing import Protocol


@dataclass
class TransactionRecord:
    currency: str
    date: datetime
    amount: Decimal
    project_id: int | None


@dataclass
class TransactionBucket:
    transactions: list[TransactionRecord]

    @property
    def transactions_sum(self):
        return sum(transaction_row.amount for transaction_row in self.transactions)


@dataclass
class TransactionsByPeriod(TransactionBucket):
    period: str


@dataclass
class TransactionsByProject(TransactionBucket):
    project_id: str
    project_name: str


class AggregatedResult(Protocol):
    @property
    def labels(self) -> list[str]:
        ...

    @property
    def sums(self) -> list[int]:
        ...


@dataclass
class AggregatedTransactionsResult:
    transactions_per_period: list[TransactionsByPeriod]
    currency: str

    @property
    def labels(self) -> list[str]:
        return [transaction_by_period.period for transaction_by_period in self.transactions_per_period]

    @property
    def sums(self) -> list[int]:
        return [transaction_by_period.transactions_sum for transaction_by_period in self.transactions_per_period]


@dataclass
class AggregatedTransactionsByProjectResult:
    transactions_by_projects: list[TransactionsByProject]
    currency: str

    @property
    def labels(self) -> list[str]:
        return [transactions_by_project.project_name for transactions_by_project in self.transactions_by_projects]

    @property
    def sums(self) -> list[int]:
        return [transactions_by_project.transactions_sum for transactions_by_project in self.transactions_by_projects]
