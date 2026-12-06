"""Inactive NDC source contract.

Credentials are provided by the scheduled runner from the user's vault at
runtime through an injected loader. No credentials are stored in repo files.
Until an endpoint, schema, permissions, and nonempty credentials are supplied,
this adapter makes no network calls and returns configured=False.
"""
from __future__ import annotations
from typing import Callable, Mapping
from source_base import FareQuery, SourceResult

CredentialLoader = Callable[[], Mapping[str, str] | None]


class NdcSource:
    name = "NDC (inactive stub)"

    def __init__(self, credential_loader: CredentialLoader | None = None):
        self.credential_loader = credential_loader

    def configured(self) -> bool:
        if self.credential_loader is None:
            return False
        try:
            credentials = self.credential_loader()
            return bool(credentials and all(credentials.get(k) for k in ("agency_code", "username", "password")))
        except Exception:
            return False

    def search(self, query: FareQuery) -> SourceResult:
        # Deliberately no endpoint and no HTTP implementation until NDC answers
        # the API/terms questions in docs/NDC_ADAPTER_REQUIREMENTS.md.
        if not self.configured():
            return SourceResult(False, [], "NDC not configured; no request made")
        return SourceResult(False, [], "NDC credentials exist, but adapter remains inactive pending API and automation terms")
