import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse
import psycopg2  # type: ignore


def get_db_connection():
    return psycopg2.connect(
        host=os.environ.get("DB_HOST", "db"),
        dbname=os.environ.get("DB_NAME", "appdb"),
        user=os.environ.get("DB_USER", "appuser"),
        password=os.environ.get("DB_PASS", ""),
        port=int(os.environ.get("DB_PORT", "5432")),
    )


class Handler(BaseHTTPRequestHandler):
    def _send_json(self, status_code, payload):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path

        if path == "/healthz":
            self._send_json(200, {"status": "ok"})
            return

        if path == "/items":
            try:
                conn = get_db_connection()
                with conn:
                    with conn.cursor() as cur:
                        cur.execute("SELECT id, name, description FROM items ORDER BY id;")
                        rows = cur.fetchall()
                conn.close()
                items = [
                    {"id": r[0], "name": r[1], "description": r[2]}
                    for r in rows
                ]
                self._send_json(200, {"items": items})
            except Exception as exc:
                self._send_json(500, {"error": str(exc)})
            return

        if path == "/search":
            params = parse_qs(parsed.query)
            name = params.get("name", [""])[0]
            # Intentionally vulnerable for lab SQLi practice; do not use in real apps.
            query = f"SELECT id, name, description FROM items WHERE name = '{name}';"
            try:
                conn = get_db_connection()
                with conn:
                    with conn.cursor() as cur:
                        cur.execute(query)
                        rows = cur.fetchall()
                conn.close()
                results = [
                    {"id": r[0], "name": r[1], "description": r[2]}
                    for r in rows
                ]
                self._send_json(200, {"query": query, "results": results})
            except Exception as exc:
                self._send_json(500, {"error": str(exc), "query": query})
            return

        self._send_json(404, {"error": "Not found"})


if __name__ == "__main__":
    server = ThreadingHTTPServer(("0.0.0.0", 8000), Handler)
    print("Listening on 0.0.0.0:8000", flush=True)
    server.serve_forever()