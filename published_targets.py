"""Dated third-party targets selected for the watchlist; not live quotes."""

TARGET_COLUMNS = ('Events', 'Brokers', 'Results')
PUBLISHED_TARGETS = {
    'BHEL': {
        'Brokers': {
            'price': 540, 'source': 'Nuvama via The Economic Times', 'date': '2026-10-15',
            'url': 'https://economictimes.indiatimes.com/markets/stocks/news/bhel-shares-fall-4-despite-q2-profit-jumping-119-yoy-should-you-buy-sell-or-hold/articleshow/134957918.cms',
        },
        'Results': {
            'price': 426, 'source': 'Prabhudas Lilladher Q2 review via DSIJ', 'date': '2026-10-14',
            'url': 'https://insights.dsij.in/markets/reports/report-details/bharat-heavy-electricals-ltd/45679',
        },
    },
    'ITC': {
        'Brokers': {
            'price': 310, 'source': 'JPMorgan via Business Today', 'date': '2026-11-03',
            'url': 'https://www.businesstoday.in/markets/stocks/story/itc-share-price-clsa-morgan-stanley-jpmorgan-macquarie-ubs-jefferies-targets-565276-2026-11-03',
        },
        'Results': {
            'price': 300, 'source': 'HDFC Securities Q2 review (Sep 2027 target)', 'date': '2026-11-03',
            'url': 'https://www.hdfcsec.com/hsl.docs/ITC%20-%20Q2FY27%20-%20HSIE-202611030713230980957.pdf',
        },
    },
}


def _record(symbol, price, date, source, url, category=None):
    """Keep the newest selected broker call and its event/results context, if any."""
    entries = PUBLISHED_TARGETS.setdefault(symbol, {})
    target = {'price': price, 'source': source, 'date': date, 'url': url}
    columns = ('Brokers', category) if category else ('Brokers',)
    for column in columns:
        if column not in entries or date > entries[column]['date']:
            entries[column] = target


_record('BHEL', 535, '2026-11-23', 'JM Financial on WBERC sourcing waiver via Business Today',
        'https://www.businesstoday.in/markets/trending-stocks/story/bhel-share-price-target-analysts-see-up-to-40-upside-as-thermal-power-pipeline-expands-569090-2026-11-23', 'Events')
_record('BALRAMCHIN', 874, '2026-11-10', 'Elara Capital on PLA plant commissioning via Mint',
        'https://www.livemint.com/market/stock-market-news/balrampur-chini-mills-shares-over-50-returns-in-1-year-sugar-stock-in-focus-with-new-rs-3100-cr-plant-check-target-11794306339768.html', 'Events')

for symbol, price, date, broker, report in (
    ('CROMPTON', 251, '2026-11-05', 'Geojit', 'crompton-greaves-consumer-electricals-ltd/46063'),
    ('CYIENTDLM', 1320, '2026-10-15', 'Motilal Oswal', 'cyient-dlm-ltd/45699'),
    ('DEVYANI', 155, '2026-11-02', 'Motilal Oswal', 'devyani-international-ltd/46010'),
    ('GMRAIRPORT', 91, '2026-10-30', 'ICICI Securities', 'gmr-airports-ltd/45933'),
    ('GVT&D', 5100, '2026-10-31', 'Motilal Oswal', 'ge-vernova-t-d-india-ltd/45960'),
    ('IDFCFIRSTB', 100, '2026-10-24', 'Motilal Oswal', 'idfc-first-bank-ltd/45828'),
    ('JIOFIN', 300, '2026-10-15', 'Motilal Oswal', 'jio-financial-services-ltd/45709'),
    ('KIMS', 885, '2026-11-06', 'ICICI Securities', 'krishna-institute-of-medical-sciences-ltd/46104'),
):
    _record(symbol, price, date, f'{broker} Q2 review via DSIJ',
            f'https://insights.dsij.in/markets/reports/report-details/{report}', 'Results')

for symbol, price, date, source, url in (
    ('ANTHEM', 1050, '2026-11-04', 'Prabhudas Lilladher',
     'https://plindia.com/ResReport/ANTHEM-4-11-26-PL.pdf'),
    ('ETERNAL', 430, '2026-10-22', 'Jefferies via The Economic Times',
     'https://economictimes.indiatimes.com/markets/stocks/news/eternal-shares-jump-2-after-strong-q2-show-brokerages-see-up-to-34-upside/articleshow/135106738.cms'),
    ('HAPPSTMNDS', 415, '2026-11-04', 'Axis Direct',
     'https://simplehai.axisdirect.in/app/index.php/insights/reports/downloadReport/file/Happiest+Minds+Technologies+Ltd+-+Q2FY27+Result+Update+-+04112026_04-11-2026_10.pdf/type/fundamental'),
    ('HDFCBANK', 970, '2026-10-19', 'JPMorgan via Business Today',
     'https://www.businesstoday.in/markets/stocks/story/hdfc-bank-q2-review-earnings-in-line-with-estimates-brokerages-share-price-targets-562326-2026-10-19'),
    ('HERITGFOOD', 390, '2026-10-17', 'ICICI Securities',
     'https://images.moneycontrol.com/static-mcnews/2026/10/20261019093555_Heritage-Foods-1910026-icici.pdf'),
    ('IEX', 112, '2026-10-30', 'Prabhudas Lilladher',
     'https://plindia.com/ResReport/IEX-30-10-26-PL.pdf'),
    ('INFY', 1050, '2026-10-26', 'JPMorgan via Business Today',
     'https://www.businesstoday.in/markets/stocks/story/infosys-share-price-highest-lowest-targets-post-q2-results-buy-hold-or-sell-563530-2026-10-26'),
    ('ITCHOTELS', 220, '2026-10-27', 'ICICI Securities Retail Research',
     'https://mailcontent.icicidirect.com/mailcontent/idirect_itchotels_q2fy27.pdf'),
):
    _record(symbol, price, date, f'{source} (Q2 review)', url, 'Results')

for symbol, price, date, broker in (
    ('ANTHEM', 1050, '2026-11-24', 'Prabhudas Lilladher'),
    ('HDFCBANK', 960, '2026-11-26', 'Jefferies'),
    ('IDFCFIRSTB', 100, '2026-11-26', 'Jefferies'),
    ('INFY', 950, '2026-11-25', 'Bernstein'),
):
    _record(symbol, price, date, f'{broker} via Stock Analysis',
            f'https://stockanalysis.com/quote/nse/{symbol}/forecast/')
