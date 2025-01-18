import decimal
from typing import List

from django.conf import settings


class CurrencyConversionRequest:
    def __init__(self, from_currency: str, to_currency: str, period: str):
        self.from_currency = from_currency
        self.to_currency = to_currency
        self.period = period


class CurrenciesConverter:
    def __init__(self, conversion_requests: List[CurrencyConversionRequest]) -> None:
        self.to_convert = conversion_requests

    @staticmethod
    def fetch_exchange_rates(period_currencies: List[CurrencyConversionRequest]) -> List[decimal.Decimal]:
        pass

    def convert(self, amounts: List[decimal.Decimal]) -> List[decimal.Decimal]:
        if not self.to_convert or not amounts:
            raise ValueError('Conversion input lists must not be empty.')

        if len(amounts) != len(self.to_convert):
            raise ValueError('amounts must have same length with to_convert list')

        rates = self.fetch_exchange_rates(self.to_convert)
        return rates
