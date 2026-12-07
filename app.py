"""grok-yt-copy — CLI and local web UI.

Usage:
  python app.py serve              # open http://127.0.0.1:8787
  python app.py gen "주제" [--audience senior] [--count 5] [--json]
  python app.py gen "주제" --demo  # no API key needed
"""
import argparse
import json
import os
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from grok_client import GrokError, get_provider, load_dotenv
from generator import AUDIENCES, STYLES, demo_result, generate

ROOT = os.path.dirname(os.path.abspath(__file__))


def print_result(r: dict) -> None:
    print("\n■ 제목")
    for i, t in enumerate(r.get("titles", []), 1):
        print(f"  {i}. {t.get('text')}  [{t.get('style')}] — {t.get('why')}")
    print("\n■ 썸네일 문구")
    for i, t in enumerate(r.get("thumbnails", []), 1):
        print(f"  {i}. {t.get('main')} / {t.get('sub')}  (비주얼: {t.get('visual')})")
    print("\n■ 설명란\n" + r.get("description", ""))
    print("\n■ 태그\n  " + ", ".join(r.get("tags", [])))
    print("\n■ 고정 댓글\n  " + r.get("pinned_comment", ""))


class Handler(BaseHTTPRequestHandler):
    def _send(self, code: int, body: bytes, ctype: str) -> None:
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            with open(os.path.join(ROOT, "web", "index.html"), "rb") as f:
                self._send(200, f.read(), "text/html; charset=utf-8")
        elif self.path == "/api/options":
            try:
                prov = get_provider()
            except GrokError:
                prov = {"label": "LLM", "model": "", "api_key": ""}
            data = {"styles": STYLES, "audiences": AUDIENCES,
                    "has_key": bool(prov["api_key"]),
                    "provider": prov["label"], "model": prov["model"]}
            self._send(200, json.dumps(data, ensure_ascii=False).encode(), "application/json")
        else:
            self._send(404, b"not found", "text/plain")

    def do_POST(self):
        if self.path != "/api/generate":
            return self._send(404, b"not found", "text/plain")
        length = int(self.headers.get("Content-Length", 0))
        try:
            req = json.loads(self.rfile.read(length) or b"{}")
            topic = str(req.get("topic", "")).strip()
            if req.get("demo") or not get_provider()["api_key"]:
                result = demo_result(topic or "주제")
                result["_demo"] = True
            else:
                result = generate(
                    topic,
                    audience=req.get("audience", "general"),
                    styles=req.get("styles") or None,
                    count=max(1, min(int(req.get("count", 5)), 10)),
                    keywords=req.get("keywords", ""),
                    notes=req.get("notes", ""),
                )
            self._send(200, json.dumps(result, ensure_ascii=False).encode(), "application/json")
        except (GrokError, ValueError) as e:
            self._send(400, json.dumps({"error": str(e)}, ensure_ascii=False).encode(), "application/json")

    def log_message(self, fmt, *args):
        sys.stderr.write("[web] " + fmt % args + "\n")


def main() -> None:
    load_dotenv(os.path.join(ROOT, ".env"))
    p = argparse.ArgumentParser(description="YouTube title/thumbnail/copy generator powered by Grok")
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("serve", help="run local web UI")
    s.add_argument("--port", type=int, default=8787)

    g = sub.add_parser("gen", help="generate from the command line")
    g.add_argument("topic")
    g.add_argument("--audience", choices=list(AUDIENCES), default="general")
    g.add_argument("--styles", nargs="*", choices=list(STYLES))
    g.add_argument("--count", type=int, default=5)
    g.add_argument("--keywords", default="")
    g.add_argument("--notes", default="")
    g.add_argument("--json", action="store_true", help="print raw JSON")
    g.add_argument("--demo", action="store_true", help="offline sample output")

    a = p.parse_args()
    if a.cmd == "serve":
        print(f"grok-yt-copy → http://127.0.0.1:{a.port}")
        try:
            prov = get_provider()
        except GrokError as e:
            sys.exit(f"오류: {e}")
        print(f"  provider: {prov['name']} ({prov['model']})")
        if not prov["api_key"]:
            print(f"  ({prov['key_var']} 없음: 데모 모드로 동작)")
        ThreadingHTTPServer(("127.0.0.1", a.port), Handler).serve_forever()
    else:
        try:
            r = demo_result(a.topic) if a.demo else generate(
                a.topic, a.audience, a.styles, a.count, a.keywords, a.notes)
        except GrokError as e:
            sys.exit(f"오류: {e}")
        print(json.dumps(r, ensure_ascii=False, indent=2) if a.json else "", end="")
        if not a.json:
            print_result(r)


if __name__ == "__main__":
    main()
