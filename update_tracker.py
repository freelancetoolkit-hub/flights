"""Fetch readings, merge route-data changes, then rebuild static pages."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
from source_base import FareQuery
from source_registry import read_sources
from source_travelpayouts import TravelpayoutsDataSource
from source_ndc import NdcSource
from source_ndc_credentials import load_from_environment
from render_site import render as render_templates
from datetime import datetime
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent
ROUTES = ROOT / "routes.json"
INDEX = ROOT / "index.html"


AR_MONTHS = {1:"يناير",2:"فبراير",3:"مارس",4:"أبريل",5:"مايو",6:"يونيو",7:"يوليو",8:"أغسطس",9:"سبتمبر",10:"أكتوبر",11:"نوفمبر",12:"ديسمبر"}

def display_date(iso_stamp: str) -> str:
    dt=datetime.fromisoformat(iso_stamp.replace("Z","+00:00")).astimezone(ZoneInfo("Africa/Cairo"))
    return f"{dt.day:02d} {AR_MONTHS[dt.month]} {dt.year}"

def fetch_readings() -> int:
    routes = json.loads(ROUTES.read_text(encoding="utf-8"))
    source = TravelpayoutsDataSource()
    sources = [source, NdcSource(load_from_environment)]
    changed = 0
    skipped_round_trip = 0
    for route in routes["routes"]:
        if "ذهاب وعودة" in route.get("name", "") or route.get("trip_type") == "round_trip":
            skipped_round_trip += 1
            continue
        query = FareQuery(route["origin"], route["destination"], route["travel_date"],
                          int(route.get("passengers", 1)), route.get("flight_number", ""))
        results = read_sources(query, sources)
        for _name, result in results:
            if not result.configured or not result.options:
                continue
            # The first active adapter yielding a result supplies the current
            # reading. Source details remain data-only and never enter card HTML.
            fare = min(result.options, key=lambda x: x.price)
            route.update({
                "price": fare.price,
                "airline": fare.airline or route.get("airline", ""),
                "flight_number": fare.flight_number or route.get("flight_number", ""),
                "reading_timestamp": fare.read_at,
                "reading_date": display_date(fare.read_at),
                "reading_source": fare.source_name,
                "reading_currency": fare.currency,
                "departure_time": fare.departure_time,
                "arrival_time": fare.arrival_time,
            })
            changed += 1
            break
    ROUTES.write_text(json.dumps(routes, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"fetch_readings: updated {changed}/{len(routes['routes'])} routes; provider_requests={source.request_count}; fares_returned={source.fares_returned_count}; round_trip_routes_skipped={skipped_round_trip}; NDC remains inactive until API/terms/credentials are supplied")
    return changed


def render() -> None:
    render_templates()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=("fetch", "render", "build"))
    args = parser.parse_args()
    if args.command in ("fetch", "build"):
        fetch_readings()
    if args.command in ("render", "build"):
        render()

if __name__ == "__main__":
    main()
