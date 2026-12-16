from datetime import datetime

from django.db.models import QuerySet

from core.dto.transactions import TransactionBucket, AggregatedTransactionsByProjectResult, TransactionsByProject
from core.services.aggregation.base import BaseTransactionsAggregation
from finances.models import Transaction, Project


class TransactionsByProjectsService(BaseTransactionsAggregation):
    def __init__(
            self,
            is_income: bool,
            user_id: int,
            currency: str | None = None,
            start_date: datetime | str | None = None,
            end_date: datetime | str | None = None,
    ) -> None:
        super().__init__(
            is_income,
            user_id,
            currency,
            start_date,
            end_date
        )

    def get_aggregated_transactions_by_projects(self) -> AggregatedTransactionsByProjectResult:
        print(f'{self.start_date=}')
        print(f'{self.end_date=}')
        transactions = Transaction.objects.select_related('project').filter(
            user_id=self._user_id,
            transaction_datetime__range=(self.start_date, self.end_date),
            is_income=self.is_income,
        )
        print(transactions.filter(project_id=12))
        transactions_bucket = self._to_transaction_bucket(transactions)
        self.converter_class.convert_transactions_per_period(
            transactions_bucket=transactions_bucket,
            to_cur=self.currency
        )
        return self._aggregate_transactions_by_projects(transactions_bucket)

    @staticmethod
    def _to_transaction_bucket(transactions: QuerySet[Transaction]) -> TransactionBucket:
        return TransactionBucket(transactions=[transaction.to_dto() for transaction in transactions])

    def _aggregate_transactions_by_projects(
            self,
            transactions_bucket: TransactionBucket
    ) -> AggregatedTransactionsByProjectResult:
        projects = Project.objects.filter(user_id=self._user_id)
        transactions_by_projects_map = {
            project.id: TransactionsByProject(
                transactions=[],
                project_id=project.id,
                project_name=project.name
            )
            for project in projects
        }

        for transaction in transactions_bucket.transactions:
            if transaction.project_id is None:
                continue
            transactions_by_projects_map[transaction.project_id].transactions.append(transaction)

        return AggregatedTransactionsByProjectResult(
            transactions_by_projects=list(transactions_by_projects_map.values()),
            currency=self.currency
        )
