import ccy
from ccy.core.currency import ccy as CCY


CURRENCIES: dict[str, CCY] = ccy.currencydb()

uzs_currency = CCY(
    code='UZS',
    isonumber='860',
    twoletterscode='UZ',
    order=999,
    name='Uzbekistani Som',
    rounding=4,
    default_country='Uzbekistan',
    fixeddc='Act/365',
    floatdc='Act/365',
    fixedfreq='',
    floatfreq='',
    future='',
    symbol_raw='',
    html=''
)

CURRENCIES['UZS'] = uzs_currency
original_rub = CURRENCIES['RUB']
modified_rub = original_rub._replace(
    symbol_raw=r"\u20BD",
    html="&#8381;"
)
CURRENCIES['RUB'] = modified_rub
