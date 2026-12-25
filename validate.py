"""Validate routes, generated page, approved design hooks, and inactive NDC."""
from __future__ import annotations
import json, re
from pathlib import Path
from render_site import today_cairo
ROOT=Path(__file__).resolve().parent
routes=json.loads((ROOT/'routes.json').read_text(encoding='utf-8'))['routes']
page=(ROOT/'index.html').read_text(encoding='utf-8')
intake=(ROOT/'request.html').read_text(encoding='utf-8')
assert routes, 'no routes'
keys=set()
for i,r in enumerate(routes):
    for k in ('origin','destination','travel_date','passengers','reading_date','source_url'):
        assert k in r, f'missing {k}: {r.get("name")}'
    key=(r['origin'],r['destination'],r['travel_date'],r.get('flight_number',''),r.get('name',''))
    assert key not in keys, f'duplicate route {key}'
    keys.add(key)
assert len(re.findall(r'<article class="route">',page)) == len(routes), 'HTML card count mismatch'
assert page.count('class="cancel-route"') == len(routes), 'cancel action count mismatch'
assert 'class="flight-info"' in page, 'flight number render hook missing'
assert 'source_url' in intake and 'flight_number' in intake, 'intake fields missing'
assert 'لن يُفتح تلقائيًا' in intake, 'Flyin no-auto-open notice missing'
assert 'Source:' not in page and 'المصدر:' not in page and 'reading_source' not in page, 'source label leaked onto cards'
assert page.count('class="reading-date"') == len(routes), 'prominent price-reading date missing from a route card'
assert 'تاريخ قراءة السعر' in page, 'explicit price-reading label missing'
expired_count = sum(1 for r in routes if r['travel_date'] < today_cairo())
assert page.count('class="expired-badge"') == expired_count, 'past trips lack an expired marker'
print(f'OK: {len(routes)} routes; matching cards/cancel controls; flight-number and source_url intake; source labels absent')
