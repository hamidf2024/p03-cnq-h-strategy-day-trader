"""
Stage 20: download the new kinds of information (owner-run, in the Mac's own Terminal, from the project folder).

    python3 src/stage20_download_new_info.py            everything below
    python3 src/stage20_download_new_info.py news       news only (asks for the Alpaca key and secret, as before)
    python3 src/stage20_download_new_info.py options    options-market data only (no key needed)
    python3 src/stage20_download_new_info.py selftest   checks the paging code with made-up responses (no network)

Claude's sessions cannot reach these sites (the network allow-list blocks them), so the first live run is the owner's.

NEWS (Alpaca news API, Benzinga feed, free with the same keys as the price data)
  Every headline and summary tagged CNQ, SU, CVE, IMO, XOM, CVX, USO or XLE from 2020-07-27 to 2026-11-20,
  with its timestamp -> data/raw/news/alpaca_news_2020_2026.csv
  Analyst actions (upgrades, downgrades, price-target changes, initiations) are read from these headlines,
  because no free source of analyst-estimate history exists.
OPTIONS MARKET (Cboe, public files, no key)
  Daily closing levels of the Cboe volatility indexes built from option prices:
    OVX  crude-oil volatility (options on USO)     VIX  S&P 500 volatility     GVZ  gold volatility
    VXXLE  energy-sector volatility (options on XLE), if Cboe still publishes its history
  -> data/raw/peers/<NAME>_daily_cboe.csv
  Daily put/call ratios (total, equity, index) from Cboe's daily market statistics, one request per trading day
  (about 1,600 requests, a few minutes) -> data/raw/peers/putcall_daily_cboe.csv. If Cboe has changed that
  service, the script says so and carries on.
CNQ's own option prices (implied volatility, skew) have no free history before 2024 (Alpaca's options history
starts in February 2024, inside the test years), so they cannot be used for training.

All files stay in data/raw/ (ignored by git): never committed or published, one copy only.
"""
import csv, json, os, sys, time, urllib.parse, urllib.request
from datetime import date, timedelta

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stage13_download_peer_oil_data as D13

NEWS_URL = 'https://data.alpaca.markets/v1beta1/news'
NEWS_SYMBOLS = ['CNQ', 'SU', 'CVE', 'IMO', 'XOM', 'CVX', 'USO', 'XLE']
START, END = '2020-07-27', '2026-11-20'
CBOE_IDX = 'https://cdn.cboe.com/api/global/us_indices/daily_prices/{}_History.csv'
CBOE_PC = 'https://cdn.cboe.com/data/us/options/market_statistics/daily/{}_daily_options'


def news(fetch=None, out_dir='data/raw/news'):
    fetch = fetch or D13.http_json
    if fetch is D13.http_json:
        D13.get_keys()
    headers = {'APCA-API-KEY-ID': os.environ.get('APCA_API_KEY_ID', ''), 'APCA-API-SECRET-KEY': os.environ.get('APCA_API_SECRET_KEY', '')}
    rows, token, pages = [], None, 0
    while True:
        q = {'symbols': ','.join(NEWS_SYMBOLS), 'start': START + 'T00:00:00Z', 'end': END + 'T23:59:59Z', 'limit': 50, 'sort': 'asc',
             'include_content': 'false', 'exclude_contentless': 'false'}
        if token:
            q['page_token'] = token
        try:
            data = fetch(NEWS_URL + '?' + urllib.parse.urlencode(q), headers)
        except Exception as e:                       # noqa: BLE001
            sys.exit(D13.explain_http_error(e, 'news'))
        for n in data.get('news') or []:
            rows.append(dict(id=n.get('id'), created_at=n.get('created_at'), updated_at=n.get('updated_at'), source=n.get('source'),
                             author=n.get('author'), symbols=' '.join(n.get('symbols') or []), headline=(n.get('headline') or '').replace('\n', ' '),
                             summary=(n.get('summary') or '').replace('\n', ' '), url=n.get('url')))
        token = data.get('next_page_token'); pages += 1
        if pages % 20 == 0:
            print(f'  news: {len(rows)} items so far ({rows[-1]["created_at"][:10] if rows else ""})', flush=True)
        if not token:
            break
        if fetch is D13.http_json:
            time.sleep(0.35)
    os.makedirs(out_dir, exist_ok=True); f = os.path.join(out_dir, 'alpaca_news_2020_2026.csv')
    with open(f, 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]) if rows else ['id']); w.writeheader(); w.writerows(rows)
    print(f'news: {len(rows)} items in {pages} pages -> {f}')
    return rows


def _get(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (research download)'})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read().decode('utf-8', errors='replace')


def options(out_dir='data/raw/peers'):
    os.makedirs(out_dir, exist_ok=True)
    for name in ('OVX', 'VIX', 'GVZ', 'VXXLE'):
        try:
            txt = _get(CBOE_IDX.format(name)); f = os.path.join(out_dir, f'{name}_daily_cboe.csv')
            open(f, 'w').write(txt); print(f'options: {name} {txt.count(chr(10))} rows -> {f}')
        except Exception as e:                       # noqa: BLE001
            print(f'options: {name} not available ({e}); carrying on')
    rows, misses = [], 0
    d, end = date.fromisoformat(START), date.fromisoformat(END)
    while d <= end:
        if d.weekday() < 5:
            try:
                j = json.loads(_get(CBOE_PC.format(d.isoformat())))
                r = {'date': d.isoformat()}
                for item in j.get('ratios', []):
                    r[item.get('name', '').strip().lower().replace(' ', '_').replace('/', '_')] = item.get('value')
                rows.append(r); misses = 0
            except Exception:                        # noqa: BLE001  (holidays return nothing)
                misses += 1
                if misses > 15 and not rows:
                    print('options: Cboe put/call service did not answer for 15 days in a row; skipping put/call ratios'); break
            if len(rows) and len(rows) % 200 == 0:
                print(f'  put/call: {len(rows)} days ({d})', flush=True)
            time.sleep(0.15)
        d += timedelta(days=1)
    if rows:
        keys = sorted({k for r in rows for k in r}, key=lambda k: (k != 'date', k)); f = os.path.join(out_dir, 'putcall_daily_cboe.csv')
        with open(f, 'w', newline='') as fh:
            w = csv.DictWriter(fh, fieldnames=keys); w.writeheader(); w.writerows(rows)
        print(f'options: put/call ratios for {len(rows)} days -> {f}')


def selftest():
    pages = [{'news': [{'id': 1, 'created_at': '2021-01-04T14:00:00Z', 'headline': 'CNQ upgraded', 'symbols': ['CNQ']}], 'next_page_token': 'a'},
             {'news': [{'id': 2, 'created_at': '2021-01-05T14:00:00Z', 'headline': 'Oil falls', 'symbols': ['USO', 'XLE']}], 'next_page_token': None}]
    calls = []

    def fake(url, headers):
        calls.append(url); return pages[len(calls) - 1]
    import tempfile
    rows = news(fake, tempfile.mkdtemp())
    assert len(rows) == 2 and 'page_token=a' in calls[1] and rows[1]['symbols'] == 'USO XLE'
    print('selftest passed')


if __name__ == '__main__':
    what = sys.argv[1] if len(sys.argv) > 1 else 'all'
    if what == 'selftest':
        selftest()
    else:
        if what in ('all', 'news'):
            news()
        if what in ('all', 'options'):
            options()
