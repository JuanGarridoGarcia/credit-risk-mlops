"""The demo site served by the API itself in a live session (D-260).

The files are those published on GitHub Pages, byte for byte, but for ``data/site.json``:
its ``live`` is true here, which makes "Try it yourself" ask this API instead of reading
the answers of the file. Same address, so the browser needs no permission to call another
site (no CORS). In AWS the password of CloudFront stands in front of every path (D-261).
"""

import json
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles


def serve(app: FastAPI, folder: Path) -> bool:
    """Add the pages, ``/assets`` and ``/data`` of ``folder``; false when it holds no site.

    Each page has its own route, from a list closed at start, rather than one mount at
    ``/``: that would take every path the API does not know, and change its answers.
    """
    if not (folder / "index.html").is_file():
        return False
    pages = {path.name: path for path in folder.glob("*.html")}
    about = json.loads((folder / "data" / "site.json").read_text()) | {"live": True}

    @app.api_route("/data/site.json", methods=["GET", "HEAD"], include_in_schema=False)
    def live_site() -> Any:
        return about

    @app.api_route("/", methods=["GET", "HEAD"], include_in_schema=False)
    def home() -> FileResponse:
        return FileResponse(pages["index.html"])

    @app.api_route("/{page}.html", methods=["GET", "HEAD"], include_in_schema=False)
    def page(page: str) -> FileResponse:
        if f"{page}.html" not in pages:
            raise HTTPException(404, "Not Found")
        return FileResponse(pages[f"{page}.html"])

    for part in ("assets", "data"):
        app.mount(f"/{part}", StaticFiles(directory=folder / part), name=part)
    return True
