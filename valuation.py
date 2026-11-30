"""Dated valuation inputs: four reported quarters of EPS and a peer P/E benchmark."""

from decimal import Decimal
from urllib.parse import quote as urlquote


def earnings_valuation(quarters, sector_pe, source, pe_as_of='2026-11-27'):
    eps = sum(Decimal(value) for value in quarters)
    multiple = Decimal(sector_pe)
    return {'eps': eps, 'pe': multiple, 'price': eps * multiple, 'pe_source': source,
            'pe_as_of': pe_as_of}


# EPS quarters: Dec 2025, Mar 2026, Jun 2026, Sep 2026 (Screener consolidated).
# GVT&D's four quarters are marked standalone on the consolidated results page.
VALUATIONS = {
    'BHEL': earnings_valuation(
        ('1.12', '3.71', '1.08', '2.36'), '24.44',
        'https://www.livemint.com/market/market-stats/stocks-bharat-heavy-electricals-share-price-nse-bse-s0003073',
    ),
    'ITC': earnings_valuation(
        ('3.94', '4.30', '3.51', '3.33'), '18.80',
        'https://www.cnbctv18.com/market/stocks/itc-ltd-share-price/ITC/',
    ),
}

# Groww "Industry P/E" snapshots, retrieved 30 Nov 2026 (not the company's own P/E).
for symbol, quarters, pe, slug in (
    ('ANTHEM', ('1.65', '3.38', '2.13', '3.75'), '40.97', 'anthem-biosciences-ltd'),
    ('IEX', ('1.34', '1.46', '1.51', '1.56'), '51.19', 'indian-energy-exchange-ltd'),
    ('INFY', ('16.41', '20.96', '19.15', '19.28'), '19.32', 'infosys-ltd'),
    ('IOB', ('0.74', '0.81', '0.89', '1.02'), '13.34', 'indian-overseas-bank'),
    ('KIMS', ('1.33', '1.06', '0.99', '1.79'), '65.71', 'krishna-institute-of-medical-sciences-ltd'),
    ('BAJAJHIND', ('0.12', '1.65', '-0.77', '-0.51'), '19.01', 'bajaj-hindusthan-sugar-ltd'),
    ('BALRAMCHIN', ('5.62', '7.90', '2.09', '4.83'), '19.01', 'balrampur-chini-mills-ltd'),
    ('CROMPTON', ('1.53', '-8.29', '2.18', '1.85'), '46.74', 'crompton-greaves-consumer-electricals-ltd'),
    ('CYIENTDLM', ('1.41', '2.83', '2.05', '4.28'), '48.22', 'cyient-dlm-ltd'),
    ('DEVYANI', ('-0.08', '-0.08', '0.12', '0.00'), '78.55', 'devyani-international-ltd'),
    ('ETERNAL', ('0.11', '0.18', '0.10', '0.13'), '112.75', 'zomato-ltd'),
    ('GMRAIRPORT', ('0.12', '0.29', '0.09', '-0.01'), '34.98', 'gmr-infrastructure-ltd'),
    ('GVT&D', ('11.36', '13.74', '14.18', '16.85'), '52.99', 'ge-td-india-ltd'),
    ('HAPPSTMNDS', ('2.65', '4.02', '4.44', '4.08'), '19.32', 'happiest-minds-technologies-ltd'),
    ('HCL-INSYS', ('-0.30', '-0.40', '-0.51', '-0.45'), '14.68', 'hcl-infosystems-ltd'),
    ('HDFCBANK', ('12.87', '13.22', '12.50', '13.43'), '13.34', 'hdfc-bank-ltd'),
    ('HERITGFOOD', ('3.73', '2.58', '2.69', '3.33'), '37.36', 'heritage-foods-ltd'),
    ('IDFCFIRSTB', ('0.56', '0.38', '1.33', '1.22'), '13.34', 'idfc-bank-ltd'),
    ('ITCHOTELS', ('1.13', '1.52', '0.87', '0.97'), '40.45', 'itc-hotels-ltd-463'),
    ('JIOFIN', ('0.42', '0.43', '1.26', '0.52'), '17.68', 'jio-financial-services-ltd'),
):
    VALUATIONS[symbol] = earnings_valuation(quarters, pe, f'https://groww.in/stocks/{slug}', '2026-11-30')


def scenario_valuation(symbol, quote):
    model = VALUATIONS.get(symbol)
    if model is None:
        reason = ('ETF has no company EPS' if symbol == 'ITBEES'
                  else 'Missing verified earnings or P/E benchmark')
        return {'symbol': symbol, 'currency': 'INR', 'scenarios': None, 'reason': reason}
    market = Decimal(str(quote['last_price'])) if quote is not None else None
    result = {
        'symbol': symbol, 'currency': 'INR', 'eps': float(model['eps']),
        'eps_period_end': '2026-09-30', 'sector_pe': float(model['pe']),
        'eps_source': f'https://www.screener.in/company/{urlquote(symbol, safe="")}/consolidated/#quarters',
        'pe_as_of': model['pe_as_of'], 'pe_source': model['pe_source'],
        'market_price': float(market) if market is not None else None,
        'market_as_of_ist': quote['as_of'] if quote is not None else None,
    }
    if model['eps'] <= 0:
        return dict(result, scenarios=None, reason='Trailing earnings are not positive')
    scenarios = {}
    for name, percent in (('conservative', 80), ('base', 100), ('optimistic', 120)):
        fair = model['price'] * percent / 100
        upside = (fair - market) / market * 100 if market is not None else None
        scenarios[name] = {
            'sector_pe_percent': percent,
            'fair_price': float(round(fair, 2)),
            'upside_pct': float(round(upside, 2)) if upside is not None else None,
        }
    return dict(result, scenarios=scenarios)
