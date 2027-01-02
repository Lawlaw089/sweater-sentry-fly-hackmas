#!/usr/bin/env python3
"""Public demo page for Sweater Sentry, served from the Sprite.

Fetches open issues through the Sprites GitHub connector (no token on
this machine) and renders the closed-list brief. Falls back to the
offline fixture demo, clearly labelled, if the connector is unavailable.
"""
import html
import os
from http.server import BaseHTTPRequestHandler, HTTPServer

from agent import DEMO_ISSUES, ConnectorError, brief, classify, \
    discover_github_gateway, fetch_issues

REPO = os.environ.get("SWEATER_REPO", "Lawlaw089/sweater-sentry-fly-hackmas")


def render() -> str:
    try:
        issues = fetch_issues(discover_github_gateway(), REPO)
        source = f"live via Sprites GitHub connector: {REPO} " \
                 f"({len(issues)} open issues)"
        verdicts = [classify(i) for i in issues]
        body = brief(verdicts) if verdicts else \
            brief([]) + "\n(no open issues right now)"
    except ConnectorError as e:
        source = f"connector unavailable ({e}); showing offline fixture demo"
        body = brief([classify(i) for i in DEMO_ISSUES])
    return ("<!doctype html><meta charset=utf-8>"
            "<title>Sweater Sentry</title>"
            "<body style='font-family:monospace;background:#12141c;"
            "color:#e6ebf5;padding:2rem'>"
            "<h1>🧶 Sweater Sentry</h1>"
            f"<p>{html.escape(source)}</p>"
            f"<pre>{html.escape(body)}</pre>"
            "<p>Code gathers evidence; the decision comes from a closed "
            "list (ACT_NOW / WATCH / PARK). Issue text is untrusted data. "
            "The GitHub token never enters this Sprite.</p>"
            "</body>")


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        page = render().encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(page)))
        self.end_headers()
        self.wfile.write(page)

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    HTTPServer(("0.0.0.0", int(os.environ.get("PORT", "8080"))),
               Handler).serve_forever()
