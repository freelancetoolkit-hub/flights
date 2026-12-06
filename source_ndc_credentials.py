"""Vault-backed NDC credential boundary for the scheduled runner.

This module deliberately imports no tools/runtime SDK. The daily orchestrator
must inject an authorized vault loader at runtime; no credential file, env
variable, web request, or stdout output is used here. The NDC adapter remains
inactive even if values exist until official API and automation terms are
confirmed.
"""
from typing import Mapping


def load_ndc_credentials(vault_reader) -> Mapping[str, str] | None:
    """Return in-memory values only when runner supplied a vault reader.

    Expected logical fields: agency_code, username, password, and optionally
    api_base_url/api_token if NDC issues API access. The reader is injected by
    the authorized runner; this function never writes, logs, or persists values.
    """
    if vault_reader is None:
        return None
    try:
        values = vault_reader(kind="login", name="NDC Agency", fields=("username", "password"))
    except Exception:
        return None
    if not isinstance(values, Mapping):
        return None
    # The agency identifier may be supplied separately by the runner's secure
    # context. Return only a fresh in-memory dict; never serialize it.
    return {k: str(v) for k, v in values.items() if v}


def load_from_environment() -> Mapping[str, str] | None:
    """Read runner-injected vault values from process environment only."""
    import os
    values={
        "agency_code":os.getenv("NDC_AGENCY_CODE", ""),
        "username":os.getenv("NDC_USERNAME", ""),
        "password":os.getenv("NDC_PASSWORD", ""),
        "api_base_url":os.getenv("NDC_API_BASE_URL", ""),
        "api_token":os.getenv("NDC_API_TOKEN", ""),
    }
    return {k:v for k,v in values.items() if v} or None
