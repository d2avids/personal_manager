from datetime import datetime, timedelta, date

from django.utils import timezone

from core.services.currency_converter import CurrencyConverterService

from core.services.periodizers import PeriodType, LabelsByPeriod, LabelsByPeriodRegistry
from users.models import User

tz = timezone.get_current_timezone()


class BaseTransactionsAggregation:
    DATE_FORMAT: str = '%Y-%m-%d'
    converter_class = CurrencyConverterService

    def __init__(
            self,
            is_income: bool,
            user_id: int,
            currency: str | None = None,
            start_date: datetime | str | None = None,
            end_date: datetime | str | None = None,
    ) -> None:
        self.is_income = is_income

        self._user_id = user_id
        self._user = User.objects.get(id=user_id)

        self.currency = currency if currency else self._user.currency

        self.start_date = self._parse_date(
            start_date,
            default=timezone.now() - timedelta(days=365),
            time_zone=tz,
            name='start_date',
        )
        self.end_date = self._parse_date(
            end_date,
            default=timezone.now(),
            time_zone=tz,
            name='end_date',
        )

    def _parse_date(
            self,
            value: str | date | datetime | None,
            default: datetime,
            time_zone: timezone.timezone,
            name: str
    ) -> datetime:
        if value is None:
            return default

        if isinstance(value, str):
            try:
                naive = datetime.strptime(value, self.DATE_FORMAT)
            except ValueError as exc:
                raise ValueError({name: f'Invalid date string "{value}": {exc}'})
        elif isinstance(value, date) and not isinstance(value, datetime):
            naive = datetime.combine(value, datetime.min.time())
        elif isinstance(value, datetime):
            if value.tzinfo:
                return value.astimezone(time_zone)
            naive = value.replace(tzinfo=None)
        else:
            raise ValueError({name: f'Unsupported type: {type(value).__name__}'})

        return timezone.make_aware(naive, time_zone)
