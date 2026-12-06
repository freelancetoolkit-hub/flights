#!/usr/bin/env python3
"""Add or cancel a route from a paste-ready WhatsApp request block.

Examples:
  python3 manage_routes.py add --origin CAI --destination HMB --date 2026-12-14 --passengers 1 --reading-date '2026-12-06' --price 0 --currency EGP --airline 'Test' --flight-number '' --name 'TEST ONLY'
  python3 manage_routes.py cancel --origin CAI --destination HMB --date 2026-12-14 --flight-number ''
"""
from __future__ import annotations
import argparse
import json
from pathlib import Path
from datetime import date

ROOT = Path(__file__).resolve().parent
ROUTES = ROOT / "routes.json"


def load():
    payload = json.loads(ROUTES.read_text(encoding="utf-8"))
    if not isinstance(payload.get("routes"), list):
        raise ValueError("routes.json must contain a routes list")
    return payload


def route_key(route):
    return (route['origin'].strip().upper(), route['destination'].strip().upper(),
            route['travel_date'].strip(), route.get('flight_number', '').strip().upper(),
            route.get('name', '').strip())


def add(args):
    date.fromisoformat(args.date)
    if not 1 <= args.passengers <= 9:
        raise ValueError("passengers must be from 1 to 9")
    payload = load()
    route = {
        "name": args.name or f"{args.origin.upper()} - {args.destination.upper()}",
        "origin": args.origin.upper(), "destination": args.destination.upper(),
        "travel_date": args.date, "travel_date_label": args.date,
        "flight_number": args.flight_number.strip().upper(),
        "airline": args.airline or "شركة الطيران غير محددة",
        "price": args.price, "reading_date": args.reading_date,
        "passengers": args.passengers, "fare_note": args.fare_note,
        "source_url": args.source_url,
        "reading_currency": args.currency, "reading_source": args.source_name,
    }
    key = route_key(route)
    existing = [r for r in payload["routes"] if route_key(r) == key]
    if existing:
        existing[0].update(route)
        action = "updated existing route"
    else:
        payload["routes"].append(route)
        action = "added route"
    ROUTES.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{action}: {route['name']} ({route['travel_date']}); routes={len(payload['routes'])}")


def cancel(args):
    payload = load()
    key = (args.origin.strip().upper(), args.destination.strip().upper(), args.date,
           args.flight_number.strip().upper(), args.name.strip())
    old = len(payload["routes"])
    payload["routes"] = [r for r in payload["routes"] if route_key(r) != key]
    if len(payload["routes"]) == old:
        print(f"no exact match; routes={old}")
        return
    ROUTES.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"removed exact route; routes={len(payload['routes'])}")


def main():
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="action", required=True)
    a = sub.add_parser("add")
    for name in ("origin", "destination", "date", "reading-date"):
        a.add_argument("--" + name, required=True)
    a.add_argument("--passengers", type=int, required=True)
    a.add_argument("--price", type=float, default=None)
    a.add_argument("--currency", default="EGP")
    a.add_argument("--airline", default="")
    a.add_argument("--flight-number", default="")
    a.add_argument("--name", default="")
    a.add_argument("--fare-note", default="")
    a.add_argument("--source-url", default="")
    a.add_argument("--source-name", default="manual one-time reading")
    a.set_defaults(func=add)
    c = sub.add_parser("cancel")
    c.add_argument("--origin", required=True); c.add_argument("--destination", required=True)
    c.add_argument("--date", required=True); c.add_argument("--flight-number", default="")
    c.add_argument("--name", default="", help="exact route name; disambiguates duplicate dates")
    c.set_defaults(func=cancel)
    args = p.parse_args(); args.func(args)

if __name__ == "__main__": main()
