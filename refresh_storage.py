"""Optionally replace snapshot with national monthly closing inventories."""
import csv
import io
import urllib.request
import zipfile
from dashboard import ROOT, read, validate

URL = 'https://www150.statcan.gc.ca/n1/tbl/csv/25100086-eng.zip'


def extract(records, start):
    rows = [dict(month=r['REF_DATE'], thousand_m3=r['VALUE']) for r in records
            if r['GEO'] == 'Canada' and r['REF_DATE'] >= start
            and 'Closing inventory, storage' in r.values()
            and 'cubic metres' in r['UOM'].lower()
            and r['SCALAR_FACTOR'].lower() == 'thousands']
    rows.sort(key=lambda r: r['month'])
    validate(rows, ['thousand_m3'])
    return rows


if __name__ == '__main__':
    with urllib.request.urlopen(URL, timeout=60) as response:
        archive = zipfile.ZipFile(io.BytesIO(response.read()))
    with archive.open('25100086.csv') as source:
        rows = extract(csv.DictReader(io.TextIOWrapper(source, encoding='utf-8-sig')),
                       read('prices.csv')[0]['month'])
    target = ROOT / 'data/storage.csv'
    if rows[-1]['month'] < read('storage.csv')[-1]['month']:
        raise ValueError('Older data rejected')
    temp = target.with_suffix('.tmp')
    with temp.open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)
    temp.replace(target)
    print('Updated through', rows[-1]['month'], '— run python dashboard.py')
