#!/usr/bin/env python3
"""Patch flight-card data in place, preserving the approved HTML/CSS template."""
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ROUTES_PATH = ROOT / 'routes.json'
PAGE_PATH = ROOT / 'index.html'

def route_key(route):
    return (route.get('origin','').strip().upper(), route.get('destination','').strip().upper(), route.get('travel_date','').strip(), route.get('flight_number','').strip().upper())

def add_route(doc, route):
    key = route_key(route)
    if not all(key[:3]):
        raise ValueError('origin, destination, travel_date required')
    if any(route_key(r) == key for r in doc['routes']):
        return False
    doc['routes'].append(route)
    return True

def cancel_route(doc, route):
    key = route_key(route)
    old = len(doc['routes'])
    doc['routes'] = [r for r in doc['routes'] if route_key(r) != key]
    return len(doc['routes']) != old

def safe(value):
    return html.escape(str(value or ''), quote=True)

def make_card(route):
    name = safe(route.get('name') or f"{route['origin']} - {route['destination']}")
    price = route.get('price')
    fare = 'غير متاح' if price is None else f"{int(price):,} <small>ج.م</small>"
    total = ' • الإجمالي لستة مسافرين' if route.get('fare_note') == 'الإجمالي لستة مسافرين' else ''
    flight = safe(route.get('flight_number',''))
    airline = safe(route.get('airline','شركة الطيران غير محددة'))
    return (f'<article class="route"><div class="route-line"><h3 class="route-name">{name}</h3>'
            f'<strong class="fare" dir="ltr">{fare}</strong></div><div class="details">'
            f'<span>موعد السفر · {safe(route.get("travel_date_label") or route["travel_date"])}{total}</span>'
            f'<span class="flight-info" hidden data-airline="{airline}" data-flight-number="{flight}"></span>'
            f'<span>آخر قراءة · {safe(route.get("reading_date") or "غير متاح")}</span></div>'
            f'<div class="route-actions"><button class="cancel-route" type="button" data-origin="{safe(route["origin"])}" '
            f'data-destination="{safe(route["destination"])}" data-date="{safe(route["travel_date"])}" '
            f'data-flight-number="{flight}" data-airline="{airline}">إلغاء التتبع</button>'
            f'<small class="cancel-status" aria-live="polite"></small></div></article>')

def patch_card(card, route):
    # Preserve the approved card structure and change only route/date/price data fields.
    name = route.get('name') or f"{route['origin']} - {route['destination']}"
    card = re.sub(r'(<h3 class="route-name">).*?(</h3>)', lambda m:m.group(1)+safe(name)+m.group(2), card, count=1, flags=re.S)
    price = route.get('price')
    fare = 'غير متاح' if price is None else f"{int(price):,} <small>ج.م</small>"
    card = re.sub(r'(<strong class="fare"[^>]*>).*?(</strong>)', lambda m:m.group(1)+fare+m.group(2), card, count=1, flags=re.S)
    card = re.sub(r'(<span>موعد السفر · ).*?(</span>)', lambda m:m.group(1)+safe(route.get('travel_date_label') or route['travel_date'])+(' • الإجمالي لستة مسافرين' if route.get('fare_note')=='الإجمالي لستة مسافرين' else '')+m.group(2), card, count=1, flags=re.S)
    card = re.sub(r'(<span>آخر قراءة · ).*?(</span>)', lambda m:m.group(1)+safe(route.get('reading_date') or 'غير متاح')+m.group(2), card, count=1, flags=re.S)
    return card

def build():
    doc = json.loads(ROUTES_PATH.read_text())
    page = PAGE_PATH.read_text()
    matches = list(re.finditer(r'<article class="route">.*?</article>', page, re.S))
    by_key = {route_key(route):route for route in doc['routes']}
    cards = {}
    for match in matches:
        original = match.group(0)
        button = re.search(r'<button class="cancel-route"([^>]*)>', original)
        attrs = dict(re.findall(r'([\w-]+)="([^"]*)"', button.group(1))) if button else {}
        key = (attrs.get('data-origin','').upper(),attrs.get('data-destination','').upper(),attrs.get('data-date',''),attrs.get('data-flight-number','').upper())
        route = by_key.get(key)
        if route is not None:
            cards[key] = patch_card(original,route)
    rendered = []
    for route in doc['routes']:
        key=route_key(route)
        rendered.append(cards.get(key) or make_card(route))
    grid_match = re.search(r'(<div class="grid">)(.*?)(</div></section></main>)', page, re.S)
    if not grid_match: raise ValueError('route grid boundary not found in approved template')
    page = page[:grid_match.start()] + grid_match.group(1) + ''.join(rendered) + grid_match.group(3) + page[grid_match.end():]
    PAGE_PATH.write_text(page)
    print(f"Patched {len(rendered)} route cards in existing template; no source calls made.")

if __name__ == '__main__':
    build()
