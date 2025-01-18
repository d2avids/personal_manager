from datetime import datetime, timedelta
from decimal import Decimal
from typing import List, Tuple, Generator

from django.db.models import Sum, QuerySet
from django.db.models.functions import TruncMonth, TruncWeek, TruncQuarter
from rest_framework.exceptions import ValidationError

from core.services.base import ServiceRepository
from finances.models import Transaction


class AggregatedTransactionsService(ServiceRepository):
    DATE_FORMAT: str = '%Y-%m-%d'

    def __init__(
            self,
            is_income: bool,
            user_id: int,
            currency: str = 'USD',
            start_date: str = None,
            end_date: str = None,
            group_by: str = 'quarter',
    ) -> None:
        self.is_income = is_income
        self.group_by: str = group_by
        try:
            if start_date:
                self.start_date: datetime = datetime.strptime(start_date, self.DATE_FORMAT)
            else:
                self.start_date: datetime = datetime.today() - timedelta(days=365)
            if end_date:
                self.end_date: datetime = datetime.strptime(end_date, self.DATE_FORMAT)
            else:
                self.end_date: datetime = datetime.today()
        except ValueError as exc:
            raise ValidationError({'error': f'Invalid date: {exc}'})
        self.user_id: int = user_id

    @staticmethod
    def _merge_results(
            generated_keys: List[str],
            sums: QuerySet,
            key_field: str,
            time_unit: str
    ) -> List[
        Tuple[
            str, List[
                Tuple[str, Decimal]
            ]
        ]
    ]:
        """
        Merge actual sums with generated keys and currencies, filling missing values with 0.

        Parameters:
        - generated_keys: List of all generated keys (e.g., Q1'24, Jan'24, etc.)
        - sums: Query results with keys, currencies, and totals
        - key_field: Field name in `sums` used for keys (e.g., 'quarter', 'month', etc.)
        - time_unit: The unit being processed ('month', 'week', or 'quarter')

        Returns:
        - List of tuples [(key, [(currency, total), ...])]
        """
        totals = {}

        for res in sums:
            key = res[key_field]
            currency = res['currency']
            if time_unit == 'month':
                formatted_key = f"{key.strftime('%b')}'{key.year % 100}"
            elif time_unit == 'week':
                formatted_key = f"Week {key.isocalendar()[1]}'{key.year % 100}"
            elif time_unit == 'quarter':
                quarter: int = ((key.month - 1) // 3) + 1
                formatted_key = f"Q{quarter}'{key.year % 100}"
            else:
                raise ValueError(f"Unsupported time unit: {time_unit}")

            if formatted_key not in totals:
                totals[formatted_key] = []

            totals[formatted_key].append((currency, res['total']))

        return [
            (key, totals.get(key, [])) for key in generated_keys
        ]

    def _generate_weeks(self, include_year: bool = False) -> Generator[datetime, None, None]:
        current: datetime = self.start_date
        while current <= self.end_date:
            yield current if include_year else current.strftime('Week %U')
            current += timedelta(weeks=1)

    def _generate_months(self, include_year: bool = False) -> Generator[datetime, None, None]:
        current: datetime = self.start_date.replace(day=1)
        while current <= self.end_date:
            yield current if include_year else current.strftime('%b')
            current = (current + timedelta(days=31)).replace(day=1)

    def _generate_quarters(self, include_year: bool = False) -> Generator[datetime, None, None]:
        current: datetime = self.start_date.replace(day=1, month=(self.start_date.month - 1) // 3 * 3 + 1)
        while current <= self.end_date:
            yield current if include_year else f"Q{((current.month - 1) // 3) + 1}"
            current = (current + timedelta(days=92)).replace(day=1)

    def _trunc_by_period(self, trunc_function, time_unit: str) -> List[
        Tuple[
            str, List[
                Tuple[str, Decimal]
            ]
        ]
    ]:
        sums: QuerySet = (
            Transaction.objects.filter(
                user_id=self.user_id,
                transaction_datetime__range=(self.start_date, self.end_date),
                is_income=self.is_income,
            )
            .annotate(period=trunc_function('transaction_datetime'))
            .values('period', 'currency')
            .annotate(total=Sum('amount'))
            .order_by('period', 'currency')
        )

        if time_unit == 'month':
            generated_keys: List[str] = [
                f"{date.strftime('%b')}'{date.strftime('%y')}"
                for date in self._generate_months(include_year=True)
            ]
        elif time_unit == 'week':
            generated_keys: List[str] = [
                f"Week {date.isocalendar()[1]}'{date.year % 100}"
                for date in self._generate_weeks(include_year=True)
            ]
        elif time_unit == 'quarter':
            generated_keys: List[str] = [
                f"Q{((date.month - 1) // 3) + 1}'{date.year % 100}"
                for date in self._generate_quarters(include_year=True)
            ]
        else:
            raise ValueError(f"Unsupported time unit: {time_unit}")

        return self._merge_results(generated_keys, sums, key_field='period', time_unit=time_unit)

    def _trunc_by_month(self) -> List[
        Tuple[
            str, List[
                Tuple[str, Decimal]
            ]
        ]
    ]:
        return self._trunc_by_period(TruncMonth, time_unit='month')

    def _trunc_by_week(self) -> List[
        Tuple[
            str, List[
                Tuple[str, Decimal]
            ]
        ]
    ]:
        return self._trunc_by_period(TruncWeek, time_unit='week')

    def _trunc_by_quarter(self) -> List[
        Tuple[
            str, List[
                Tuple[str, Decimal]
            ]
        ]
    ]:
        return self._trunc_by_period(TruncQuarter, time_unit='quarter')

    def convert_currencies(
            self,
            result_with_curs: List[
                Tuple[
                    str, List[
                        Tuple[str, Decimal]
                    ]
                ]
            ]
    ) -> List[
        Tuple[
            str, Decimal
        ]
    ]:
        converted_result = []
        for period in result_with_curs:
            converted_sum = 0
            for unconverted_sum in period[1]:
                currency, currency_sum = unconverted_sum[0], unconverted_sum[1]
                # <-- conversion -->
                converted_sum += currency_sum
            converted_result.append((period[0], converted_sum))
        return converted_result

    def get(self) -> Tuple[tuple, tuple]:
        match self.group_by:
            case 'week':
                result = self._trunc_by_week()
            case 'month':
                result = self._trunc_by_month()
            case 'quarter':
                result = self._trunc_by_quarter()
            case _:
                raise ValidationError({'error': f'Invalid group: {self.group_by}'})

        converted_result = self.convert_currencies(result)
        labels, data = zip(*converted_result) if converted_result else ([], [])
        return labels, data
