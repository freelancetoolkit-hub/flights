"""Render committed static assets from template files and routes.json."""
from __future__ import annotations
import json
import re
from pathlib import Path
from build_page import patch_card_region
ROOT = Path(__file__).resolve().parent


def render() -> None:
    data = json.loads((ROOT / "routes.json").read_text(encoding="utf-8"))
    index_template = (ROOT / "template_index.html").read_text(encoding="utf-8")
    rendered = patch_card_region(index_template, data["routes"])
    (ROOT / "index.html").write_text(rendered, encoding="utf-8")
    # request page has no route data; copying the approved template is its render step.
    request = (ROOT / "template_request.html").read_text(encoding="utf-8")
    (ROOT / "request.html").write_text(request, encoding="utf-8")
    print(f"Rendered index.html and request.html from templates; {len(data['routes'])} routes")

if __name__ == "__main__": render()
