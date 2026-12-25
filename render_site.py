"""Render committed static assets from template files and routes.json."""
from __future__ import annotations
import json
import re
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
from build_page import patch_card_region
ROOT = Path(__file__).resolve().parent
CARD_RE = re.compile(r'<article class="route">.*?</article>', re.S)
GRID_START = '<div class="grid">'
GRID_END = '</div></section></main>'


def today_cairo() -> str:
    return datetime.now(ZoneInfo("Africa/Cairo")).strftime("%Y-%m-%d")


def split_past(page: str, today: str) -> str:
    """Move cards whose travel date has passed into a collapsed historical block.

    Readings are kept; nothing is deleted. Summary counts cover active trips only.
    """
    start = page.find(GRID_START) + len(GRID_START)
    end = page.find(GRID_END, start)
    cards = CARD_RE.findall(page[start:end])
    def date_of(card):
        m = re.search(r'data-date="([^"]*)"', card)
        return m.group(1) if m else "9999-99-99"
    active = [c for c in cards if date_of(c) >= today]
    def mark_expired(card):
        badge = '<span class="expired-badge">انتهت الرحلة</span>'
        return re.sub(r'(<div class="details">)', lambda m: m.group(1) + badge, card, count=1)
    past = [mark_expired(c) for c in cards if date_of(c) < today]
    block = "".join(active) + "</div>"
    if past:
        block += ('<details class="past" style="margin-top:18px"><summary style="cursor:pointer;font-weight:800;'
                  'font-size:14px;color:#65748a">رحلات سابقة · تاريخ السفر مضى (' + str(len(past)) +
                  ')</summary><div class="grid" style="margin-top:10px;opacity:.6">' + "".join(past) + '</div></details>')
    out = page[:start] + block + page[end + len('</div>'):]
    n = len(active)
    out = re.sub(r'<span>\d+ خطًا داخليًا', f'<span>{n} خطًا داخليًا', out, count=1)
    out = re.sub(r'(<span>خطوط داخلية</span><strong>)\d+', lambda m: m.group(1) + str(n), out, count=1)
    prices = []
    for c in active:
        m = re.search(r'class="fare"[^>]*>([\d,]+)', c)
        if m and 'الإجمالي لستة' not in c:
            prices.append(int(m.group(1).replace(",", "")))
    if prices:
        out = re.sub(r'(<span>أقل سعر محفوظ</span><strong dir="ltr">)[^<]*', lambda m: m.group(1) + f'{min(prices):,} ج.م', out, count=1)
    return out


def render() -> None:
    data = json.loads((ROOT / "routes.json").read_text(encoding="utf-8"))
    index_template = (ROOT / "template_index.html").read_text(encoding="utf-8")
    rendered = patch_card_region(index_template, data["routes"])
    rendered = split_past(rendered, today_cairo())
    (ROOT / "index.html").write_text(rendered, encoding="utf-8")
    request = (ROOT / "template_request.html").read_text(encoding="utf-8")
    (ROOT / "request.html").write_text(request, encoding="utf-8")
    print(f"Rendered index.html and request.html from templates; {len(data['routes'])} routes")

if __name__ == "__main__": render()
