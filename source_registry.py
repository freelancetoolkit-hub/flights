"""Run enabled source adapters and normalize the output model."""
from __future__ import annotations
from source_base import FareQuery, PriceSource, SourceResult


def read_sources(query: FareQuery, sources: list[PriceSource]) -> list[tuple[str, SourceResult]]:
    results = []
    for source in sources:
        try:
            result = source.search(query)
        except Exception as exc:
            # Isolate adapter failures; one unavailable source cannot stop others.
            result = SourceResult(False, [], f"Adapter failed ({type(exc).__name__})")
        results.append((source.name, result))
    return results
