import decimal
import logging

import requests

from django.conf import settings
from core.dto.transactions import TransactionsByPeriod, TransactionRecord, TransactionBucket

logger = logging.getLogger(__name__)


class ConversionError(Exception):
    """To raise when source endpoint returns rate of 0.0."""


class CurrencyConverterService:
    SOURCE_ENDPOINT = (
        f"{settings.CURRENCIES_CONVERTER_BASE_API_URL}"
        f"{settings.CURRENCIES_CONVERTER_GET_RATES_ENDPOINT}"
    )
    MAX_RATES_PER_REQUEST = settings.CURRENCIES_CONVERTER_MAX_RATES_PER_REQUEST
    REQUEST_TIMEOUT = settings.CURRENCIES_CONVERTER_TIMEOUT

    @staticmethod
    def _build_conversion_request_body(
        to_convert: list[TransactionRecord],
        to_cur: str
    ) -> list[dict]:
        return [
            {
                'fromCur': tx.currency,
                'toCur': to_cur,
                'date': tx.date.date().isoformat(),
            }
            for tx in to_convert
        ]

    @classmethod
    def convert_transactions_per_period(
        cls,
        transactions_bucket: list[TransactionBucket] | TransactionBucket,
        to_cur: str
    ) -> None:
        """
        Modifies transactions_bucket converting transactions with different currencies
        to a single to_cur, batching requests if needed.
        """
        to_convert: list[TransactionRecord] = []

        if isinstance(transactions_bucket, list):
            for period in transactions_bucket:
                for tx in period.transactions:
                    if tx.currency != to_cur:
                        to_convert.append(tx)
        else:
            for tx in transactions_bucket.transactions:
                if tx.currency != to_cur:
                    to_convert.append(tx)

        if not to_convert:
            return

        chunk_size = cls.MAX_RATES_PER_REQUEST
        for i in range(0, len(to_convert), chunk_size):
            chunk = to_convert[i : i + chunk_size]
            body = cls._build_conversion_request_body(chunk, to_cur)

            response = requests.post(
                url=cls.SOURCE_ENDPOINT,
                json=body,
                headers={
                    settings.CURRENCIES_CONVERTER_API_KEY_HEADER: settings.CURRENCIES_CONVERTER_API_KEY
                },
                timeout=cls.REQUEST_TIMEOUT,
            )
            response.raise_for_status()
            rates = response.json()

            for tx, converted in zip(chunk, rates):
                raw_rate = converted.get('rate')
                conversion_rate = decimal.Decimal(str(raw_rate)) if raw_rate is not None else None
                if not conversion_rate:
                    msg = (
                        f"Could not convert from {converted.get('fromCur')} "
                        f"to {converted.get('toCur')} on {converted.get('date')}"
                    )
                    logger.error(msg)
                    raise ConversionError(msg)

                tx.currency = to_cur
                tx.amount = tx.amount * conversion_rate
