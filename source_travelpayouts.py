"""Cached Travelpayouts/Aviasales Data API adapter.

Only its documented cached-price endpoint is used. It does not sell, book,
or open Flyin/FlyWT URLs. The endpoint does not support passenger counts or
arrival times, so this adapter declines multi-passenger requests and reports
arrival_time as None rather than inventing a value.
"""
from __future__ import annotations
import json
import os
from datetime import datetime, timezone
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from source_base import FareOption, FareQuery, SourceResult, now_utc_iso


class TravelpayoutsDataSource:
    name = "Travelpayouts Data API (cached)"
    endpoint = "https://api.travelpayouts.com/aviasales/v3/prices_for_dates"

    def __init__(self, token: str | None = None, timeout: int = 20):
        self.token = token if token is not None else os.getenv("TRAVELPAYOUTS_TOKEN", "")
        self.timeout = timeout
        self.request_count = 0
        self.fares_returned_count = 0

    def search(self, query: FareQuery) -> SourceResult:
        if not self.token:
            return SourceResult(False, [], "Travelpayouts token is not configured")
        if query.passengers != 1:
            return SourceResult(False, [], "Source does not accept party size; preserving existing route reading")
        params = {
            "origin": query.origin.upper(),
            "destination": query.destination.upper(),
            "departure_at": query.departure_date,
            "one_way": "true",
            "direct": "false",
            "currency": "egp",
            "market": "eg",
            "sorting": "price",
            "limit": "100",
            "page": "1",
        }
        request = Request(
            self.endpoint + "?" + urlencode(params),
            headers={"X-Access-Token": self.token, "Accept": "application/json"},
            method="GET",
        )
        self.request_count += 1
        try:
            with urlopen(request, timeout=self.timeout) as response:
                payload = json.load(response)
            if not payload.get("success", False):
                return SourceResult(True, [], "Data API returned an unsuccessful response")
            stamp = now_utc_iso()
            data = payload.get("data") or []
            self.fares_returned_count += len(data)
            fares = []
            for item in data:
                flight_no = str(item.get("flight_number") or "").strip().upper()
                if query.flight_number and flight_no != query.flight_number.strip().upper():
                    continue
                fares.append(FareOption(
                    airline=str(item.get("airline") or ""),
                    flight_number=flight_no,
                    departure_time=item.get("departure_at"),
                    arrival_time=None,
                    price=float(item["price"]),
                    currency=str(item.get("currency") or "EGP").upper(),
                    read_at=stamp,
                    source_name=self.name,
                ))
            return SourceResult(True, fares, "" if fares else "No eligible cached fares returned")
        except Exception as exc:
            # Never expose request headers, token, or a URL containing credentials.
            return SourceResult(True, [], f"Data API request failed ({type(exc).__name__}); keeping prior reading")
