#!/usr/bin/env python3
"""Patch route-card data in index.html using the neighboring routes.json."""
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ROUTES_PATH = ROOT / "routes.json"
PAGE_PATH = ROOT / "index.html"
CARD_RE = re.compile(r'<article class="route">.*?</article>', re.S)
GRID_START = '<div class="grid">'
GRID_END = '</div></section></main>'


def key(route):
    return (str(route.get("origin", "")).strip().upper(),
            str(route.get("destination", "")).strip().upper(),
            str(route.get("travel_date", "")).strip(),
            str(route.get("flight_number", "")).strip().upper())


def escape(value):
    return html.escape(str(value or ""), quote=True)


def set_attr(tag, name, value):
    attr = f'{name}="{escape(value)}"'
    pattern = rf'\b{re.escape(name)}="[^"]*"'
    if re.search(pattern, tag):
        return re.sub(pattern, lambda _m: attr, tag, count=1)
    return tag[:-1] + " " + attr + ">"


def patch_card(card, route):
    """Keep existing card markup; update only its route/data values."""
    name = route.get("name") or f'{route["origin"]} - {route["destination"]}'
    card = re.sub(r'(<h3 class="route-name">).*?(</h3>)',
                  lambda m: m.group(1) + escape(name) + m.group(2), card, count=1, flags=re.S)
    price = route.get("price")
    fare = "غير متاح" if price is None else f'{int(price):,} <small>ج.م</small>'
    card = re.sub(r'(<strong class="fare"[^>]*>).*?(</strong>)',
                  lambda m: m.group(1) + fare + m.group(2), card, count=1, flags=re.S)
    travel = route.get("travel_date_label") or route["travel_date"]
    if route.get("fare_note") == "الإجمالي لستة مسافرين":
        travel += " • الإجمالي لستة مسافرين"
    card = re.sub(r'(<span>موعد السفر · ).*?(</span>)',
                  lambda m: m.group(1) + escape(travel) + m.group(2), card, count=1, flags=re.S)
    reading = route.get("reading_date") or "غير متاح"
    card = re.sub(r'(<span class="reading-date">).*?(</span>)', lambda m: m.group(1) + "تاريخ قراءة السعر · " + escape(reading) + m.group(2), card, count=1)
    airline = route.get("airline") or "شركة الطيران غير محددة"
    flight = route.get("flight_number", "")
    card = re.sub(r'<span class="flight-info"[^>]*></span>',
                  lambda m: set_attr(set_attr(m.group(0), "data-airline", airline), "data-flight-number", flight),
                  card, count=1)
    match = re.search(r'<button class="cancel-route"[^>]*>', card)
    if match:
        button = match.group(0)
        button = set_attr(button, "data-origin", route["origin"])
        button = set_attr(button, "data-destination", route["destination"])
        button = set_attr(button, "data-date", route["travel_date"])
        button = set_attr(button, "data-flight-number", flight)
        button = set_attr(button, "data-airline", airline)
        card = card[:match.start()] + button + card[match.end():]
    return card


def patch_card_region(page, routes):
    start = page.find(GRID_START)
    if start < 0:
        raise ValueError("approved template route-card grid not found")
    content_start = start + len(GRID_START)
    end = page.find(GRID_END, content_start)
    if end < 0:
        raise ValueError("approved template route-card boundary not found")
    region = page[content_start:end]
    existing = list(CARD_RE.finditer(region))
    templates = {}
    for match in existing:
        card = match.group(0)
        button = re.search(r'<button class="cancel-route"([^>]*)>', card)
        attrs = dict(re.findall(r'([\w-]+)="([^"]*)"', button.group(1))) if button else {}
        k = (attrs.get("data-origin", "").upper(), attrs.get("data-destination", "").upper(),
             attrs.get("data-date", ""), attrs.get("data-flight-number", "").upper())
        templates.setdefault(k, []).append(card)
    fallback = existing[0].group(0) if existing else None
    if fallback is None and routes:
        raise ValueError("no existing route card available as approved markup template")
    rendered = []
    for route in routes:
        k = key(route)
        choices = templates.get(k, [])
        scaffold = choices.pop(0) if choices else fallback
        rendered.append(patch_card(scaffold, route))
    return page[:content_start] + "".join(rendered) + page[end:]


def build():
    data = json.loads(ROUTES_PATH.read_text(encoding="utf-8"))
    page = PAGE_PATH.read_text(encoding="utf-8")
    updated = patch_card_region(page, data["routes"])
    # Only write after the original template's card region was found and patched.
    PAGE_PATH.write_text(updated, encoding="utf-8")
    print(f'Updated route-card data for {len(data["routes"])} routes in {PAGE_PATH.name}.')


if __name__ == "__main__":
    build()
