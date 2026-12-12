"""Vercel function: builds one Food Scout brief and returns it as data for the page."""

import json
import os
import sys
from http.server import BaseHTTPRequestHandler

sys.path.insert(0, os.path.dirname(__file__))
import _scout as scout  # noqa: E402 - copied from ../../scout.py by deploy.sh

STAGES = ("Planning to open", "Already open")


class handler(BaseHTTPRequestHandler):
    def _send(self, code: int, body: dict) -> None:
        data = json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_POST(self) -> None:
        try:
            length = int(self.headers.get("content-length") or 0)
            data = json.loads(self.rfile.read(min(length, 10_000)) or b"{}")
        except (ValueError, TypeError):
            return self._send(400, {"error": "The form could not be read. Please try again."})

        name = str(data.get("name", "")).strip()[:80]
        area = str(data.get("area", "")).strip()[:60]
        kind, where, stage = data.get("kind"), data.get("where"), data.get("stage")
        if not (name and area):
            return self._send(400, {"error": "Please fill in the business name and the neighborhood or town."})
        if kind not in scout.FOOD_TYPES or where not in (scout.CHICAGO, scout.SUBURB) or stage not in STAGES:
            return self._send(400, {"error": "Please choose a food business type, a location and a stage."})
        if scout.check_keys() or not os.getenv("ANTHROPIC_API_KEY"):
            return self._send(500, {"error": "The site is missing its private keys. Please tell the Deviate team."})

        try:
            brief = scout.build_brief(name, kind, where, area, stage)
        except Exception:  # noqa: BLE001
            return self._send(502, {"error": "The brief could not be built. Please try again in a moment."})

        return self._send(
            200,
            {
                "name": name,
                "subtitle": f"{kind} in {scout.place_for(where, area)}. {stage}.",
                "actions": brief["actions"],
                "sections": [
                    {
                        "title": s["title"],
                        "text": s["text"],
                        "sources": [{"title": r["title"], "url": r["url"]} for r in s["sources"]],
                    }
                    for s in brief["sections"]
                ],
                "markdown": scout.to_markdown(name, kind, where, area, stage, brief),
            },
        )
