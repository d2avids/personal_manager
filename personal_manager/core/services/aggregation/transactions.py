from datetime import datetime

from django.db.models import QuerySet
from django.utils import timezone

from core.dto.transactions import TransactionsByPeriod, TransactionRecord, AggregatedTransactionsResult
from core.services.aggregation.base import BaseTransactionsAggregation
from core.services.periodizers import PeriodType, LabelsByPeriodRow, LabelsByPeriod, LabelsByPeriodRegistry
from finances.models import Transaction

tz = timezone.get_current_timezone()


class AggregatedTransactionsService(BaseTransactionsAggregation):
    def __init__(
            self,
            is_income: bool,
            user_id: int,
            currency: str | None = None,
            start_date: datetime | str | None = None,
            end_date: datetime | str | None = None,
            period_type: PeriodType = 'quarter',
    ) -> None:
        self.period_type = period_type
        self._labels_generator: LabelsByPeriod = LabelsByPeriodRegistry.get(period_type)
        super().__init__(
            is_income,
            user_id,
            currency,
            start_date,
            end_date
        )

    def get(self) -> AggregatedTransactionsResult:
        labels_by_period_rows = self._labels_generator.generate_labels_from_period(self.start_date, self.end_date)

        transactions = Transaction.objects.filter(
            user_id=self._user_id,
            transaction_datetime__range=(self.start_date, self.end_date),
            is_income=self.is_income,
        ).order_by('transaction_datetime')

        transactions_per_period = self._merge_labels_and_transactions(transactions, labels_by_period_rows)
        self.converter_class.convert_transactions_per_period(
            transactions_bucket=transactions_per_period,
            to_cur=self.currency
        )
        return AggregatedTransactionsResult(
            transactions_per_period=transactions_per_period,
            currency=self.currency
        )

    @staticmethod
    def _merge_labels_and_transactions(
            transactions: QuerySet,
            labels: list[LabelsByPeriodRow],
    ) -> list[TransactionsByPeriod]:
        transactions_iter = iter(transactions)
        try:
            current: Transaction = next(transactions_iter)
        except StopIteration:
            return [
                TransactionsByPeriod(period=label.label, transactions=[])
                for label in labels
            ]

        result: list[TransactionsByPeriod] = []

        for label in labels:
            period_transactions: list[TransactionRecord] = []
            while current.transaction_datetime < label.end_date:
                period_transactions.append(current.to_dto())
                try:
                    current = next(transactions_iter)
                except StopIteration:
                    result.append(
                        TransactionsByPeriod(
                            period=label.label,
                            transactions=period_transactions,
                        )
                    )
                    result.extend(
                        TransactionsByPeriod(period=lbl.label, transactions=[])
                        for lbl in labels[len(result):]
                    )
                    return result

            result.append(
                TransactionsByPeriod(
                    period=label.label,
                    transactions=period_transactions,
                )
            )

        return result
