"""Build a portable market dashboard with Python 3.10+."""
import csv
import json
import math
import statistics
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def read(name):
    with (ROOT / 'data' / name).open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def validate(rows, fields):
    previous = None
    if len(rows) < 2:
        raise ValueError('At least two months required')
    for row in rows:
        date = datetime.strptime(row['month'], '%Y-%m')
        serial = date.year * 12 + date.month
        if date.strftime('%Y-%m') != row['month'] or (previous and serial != previous + 1):
            raise ValueError('Expected consecutive unique YYYY-MM months')
        previous = serial
        for field in fields:
            value = float(row[field])
            if not math.isfinite(value) or value <= 0:
                raise ValueError(f'Positive finite {field} required for this model')


def analyze(prices, stocks):
    validate(prices, ['aeco', 'henry'])
    validate(stocks, ['thousand_m3'])
    if len(prices) < 7:
        raise ValueError('Six returns require seven prices')
    result = []
    histories = {'aeco': [], 'henry': []}
    for i, row in enumerate(prices):
        point = {'month': row['month']}
        for key, history in histories.items():
            value = float(row[key])
            prev = result[-1][key] if i else value
            point[key] = value
            point['d_' + key] = round(value - prev, 8)
            if i:
                history.append(math.log(value / prev))
            for window in (3, 6, 12):
                point[key + str(window)] = (
                    statistics.stdev(history[-window:]) * math.sqrt(12) * 100
                    if i >= window else None
                )
        point['basis'] = round(point['aeco'] - point['henry'], 8)
        result.append(point)
    return {'prices': result, 'storage': [
        {'month': r['month'], 'bcm': float(r['thousand_m3']) / 1e6}
        for r in stocks
    ]}


def portfolio(rows, aeco=10000, henry=-10000):
    equity = peak = 0
    for i, row in enumerate(rows):
        pnl = round(aeco * row['d_aeco'] + henry * row['d_henry'], 2) if i else 0
        equity = round(equity + pnl, 2)
        peak = max(peak, equity)
        yield dict(row, pnl=pnl, cumulative=equity, drawdown=round(equity-peak, 2))


if __name__ == '__main__':
    data = analyze(read('prices.csv'), read('storage.csv'))
    html = (ROOT / 'template.html').read_text(encoding='utf8')
    (ROOT / 'index.html').write_text(html.replace('__DATA__', json.dumps(data)), encoding='utf8')
    ledger = list(portfolio(data['prices']))
    with (ROOT / 'ledger.csv').open('w', newline='', encoding='utf8') as f:
        writer = csv.DictWriter(f, fieldnames=ledger[0])
        writer.writeheader()
        writer.writerows(ledger)
    print(ledger[-1])
