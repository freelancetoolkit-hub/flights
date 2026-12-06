"""Common price-source interface and result models."""
from __future__ import annotations
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Protocol


@dataclass(frozen=True)
class FareQuery:
    origin: str
    destination: str
    departure_date: str
    passengers: int
    flight_number: str = ""


@dataclass(frozen=True)
class FareOption:
    airline: str
    flight_number: str
    departure_time: str | None
    arrival_time: str | None
    price: float
    currency: str
    read_at: str
    source_name: str


@dataclass(frozen=True)
class SourceResult:
    configured: bool
    options: list[FareOption]
    message: str = ""


class PriceSource(Protocol):
    name: str
    def search(self, query: FareQuery) -> SourceResult: ...


def now_utc_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")
