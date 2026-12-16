from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime, timedelta
from enum import StrEnum
from typing import Callable


class PeriodType(StrEnum):
    WEEK = 'week'
    MONTH = 'month'
    QUARTER = 'quarter'


@dataclass
class LabelsByPeriodRow:
    label: str
    end_date: datetime


class LabelsByPeriod(ABC):
    @staticmethod
    @abstractmethod
    def generate_labels_from_period(start_date: datetime, end_date: datetime) -> list[LabelsByPeriodRow]:
        ...


class LabelsByPeriodRegistry:
    _registry = {}

    @classmethod
    def register(cls, period_type: PeriodType) -> Callable:

        def decorator(labels_by_period_cls: LabelsByPeriod):
            cls._registry[period_type] = labels_by_period_cls
            return labels_by_period_cls

        return decorator

    @classmethod
    def get(cls, period_type: PeriodType) -> LabelsByPeriod:
        if period_type not in cls._registry:
            raise NotImplementedError('Unsupported period type')
        return cls._registry[period_type]


@LabelsByPeriodRegistry.register(PeriodType.WEEK)
class LabelsByWeek(LabelsByPeriod):
    @staticmethod
    def generate_labels_from_period(start_date: datetime, end_date: datetime) -> list[LabelsByPeriodRow]:
        period_labels = []
        current: datetime = start_date
        while current <= end_date:
            period = f'{current.isocalendar()[1]}\'{current.year % 100}'
            current += timedelta(weeks=1)
            period_labels.append(LabelsByPeriodRow(period, current))
        return period_labels


@LabelsByPeriodRegistry.register(PeriodType.MONTH)
class LabelsByMonth(LabelsByPeriod):
    @staticmethod
    def generate_labels_from_period(start_date: datetime, end_date: datetime) -> list[LabelsByPeriodRow]:
        period_labels = []
        current: datetime = start_date.replace(day=1)
        while current <= end_date:
            period = f'{current.strftime("%b")}\'{current.strftime("%y")}'
            current = (current + timedelta(days=31)).replace(day=1)
            period_labels.append(LabelsByPeriodRow(period, current))
        return period_labels


@LabelsByPeriodRegistry.register(PeriodType.QUARTER)
class LabelsByQuarter(LabelsByPeriod):
    @staticmethod
    def generate_labels_from_period(start_date: datetime, end_date: datetime) -> list[LabelsByPeriodRow]:
        period_labels = []
        current: datetime = start_date.replace(day=1, month=(start_date.month - 1) // 3 * 3 + 1)
        while current <= end_date:
            period = f'Q{((current.month - 1) // 3) + 1}\'{current.year % 100}'
            current = (current + timedelta(days=92)).replace(day=1)
            period_labels.append(LabelsByPeriodRow(period, current))
        return period_labels
