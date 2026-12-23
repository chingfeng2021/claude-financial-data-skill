#!/usr/bin/env python3
"""Call a Firefly financial-data tool and print the JSON result.

Standard library only. No key needed at a low daily limit; set
FIREFLY_API_KEY for higher limits.

    python3 firefly.py get_yield_curve
    python3 firefly.py get_cot_positioning market=gold weeks=4
    python3 firefly.py get_financials_pit symbol=US:AAPL as_of=2024-02-01 period=quarterly
    python3 firefly.py get_insider_trades symbol=US:NVDA
    python3 firefly.py event_study symbol=US:TSLA event_dates='["2026-07-22","2026-10-21"]'
    python3 firefly.py --list
"""
import json
import os
import sys
import urllib.error
import urllib.request

BASE = os.environ.get("FIREFLY_URL", "https://fireflyai.xyz").rstrip("/")


def _request(path, body=None):
    headers = {"content-type": "application/json", "accept-language": "en",
               "user-agent": "firefly-claude-skill/1.0"}
    key = os.environ.get("FIREFLY_API_KEY")
    if key:
        headers["authorization"] = "Bearer " + key
    data = None if body is None else json.dumps(body).encode()
    req = urllib.request.Request(BASE + path, data=data, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        raw = e.read().decode(errors="replace")
        try:
            return json.loads(raw)
        except ValueError:
            return {"ok": False, "error": {"code": "HTTP_%d" % e.code, "message": raw[:300]}}
    except (urllib.error.URLError, TimeoutError) as e:
        return {"ok": False, "error": {"code": "NETWORK", "message": str(e)}}


def _value(text):
    """key=value values: JSON when it parses (numbers, lists, true), else a plain string."""
    try:
        return json.loads(text)
    except ValueError:
        return text


def call(tool, **args):
    """Use from Python: call("get_cot_positioning", market="gold", weeks=4)."""
    return _request("/api/call/" + tool, args)


def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    if argv[0] == "--list":
        out = _request("/openapi.json")
        for path, item in sorted(out.get("paths", {}).items()):
            op = item.get("post") or item.get("get") or {}
            print("%-30s %s" % (path.rsplit("/", 1)[-1], op.get("summary", "")))
        return 0
    args = {}
    for pair in argv[1:]:
        if "=" not in pair:
            print("arguments must look like key=value, got: " + pair, file=sys.stderr)
            return 2
        k, v = pair.split("=", 1)
        args[k] = _value(v)
    out = call(argv[0], **args)
    print(json.dumps(out, indent=2, ensure_ascii=False))
    return 0 if out.get("ok") else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
