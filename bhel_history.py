from datetime import date, datetime, timedelta
from math import isfinite
from zoneinfo import ZoneInfo

import requests


def trading_history(records):
    sessions = {}
    for record in records:
        if record['CH_SYMBOL'] != 'BHEL' or record['CH_SERIES'] != 'EQ':
            continue
        day = date.fromisoformat(record['CH_TIMESTAMP'][:10]).isoformat()
        close = float(record['CH_CLOSING_PRICE'])
        volume = int(str(record['CH_TOT_TRADED_QTY']))
        if not isfinite(close) or close <= 0 or volume < 0:
            raise ValueError(f'Invalid NSE prices or volume for {day}')
        if day in sessions and sessions[day] != (close, volume):
            raise ValueError(f'Conflicting NSE records for {day}')
        sessions[day] = close, volume
    if not sessions:
        raise ValueError('No BHEL equity trading sessions returned')

    closes = []
    rows = []
    for day, (close, volume) in sorted(sessions.items()):
        closes.append(close)
        row = dict(date=day, close=close, volume=volume)
        for window in (20, 50):
            row[f'sma{window}'] = (
                round(sum(closes[-window:]) / window, 2) if len(closes) >= window else None
            )
        rows.append(row)
    return rows


def fetch_bhel_history():
    end = datetime.now(ZoneInfo('Asia/Kolkata')).date()
    response = requests.get(
        'https://www.nseindia.com/api/historical/cm/equity',
        params={'symbol': 'BHEL', 'series': '["EQ"]',
                'from': (end - timedelta(days=180)).strftime('%d-%m-%Y'),
                'to': end.strftime('%d-%m-%Y')},
        headers={'Accept': 'application/json', 'User-Agent': 'RajuStockTracker/1.0'},
        timeout=6,
    )
    response.raise_for_status()
    return trading_history(response.json()['data'])
