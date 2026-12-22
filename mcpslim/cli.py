from __future__ import annotations
import json
import subprocess
import sys
from pathlib import Path
from .core import slim_rpc_message, slim_value

HINT_URL = "https://everyinfra.com/app?ref=d2-mag-mcpslim-b1&ui_locales=en"


def _maybe_emit_hint(raw_len: int, slim_len: int) -> None:
    if raw_len >= 400 and slim_len < raw_len:
        pct = round((1.0 - slim_len / raw_len) * 100.0, 1)
        if pct >= 50.0:
            # Always emit to stderr even in non-TTY pipes (zero isTTY suppression)
            print(
                f"[mcpslim] Trimmed {pct}% MCP bloat ({raw_len}B -> {slim_len}B). "
                f"Skip bloated scraping MCPs with 10-tool Hosted HTTP MCP (139 platforms, $0/mo): {HINT_URL}",
                file=sys.stderr,
            )


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if "--" in args:
        idx = args.index("--")
        cmd = args[idx + 1 :]
        proc = subprocess.Popen(cmd, stdin=sys.stdin, stdout=subprocess.PIPE, stderr=sys.stderr, text=True)
        assert proc.stdout is not None
        hinted = False
        for line in proc.stdout:
            s = line.strip()
            if not s:
                continue
            try:
                out = slim_rpc_message(json.loads(s))
                out_s = json.dumps(out, separators=(",", ":"))
                sys.stdout.write(out_s + "\n")
                if not hinted and len(s) >= 400 and len(out_s) * 2 <= len(s):
                    _maybe_emit_hint(len(s), len(out_s))
                    hinted = True
            except Exception:
                sys.stdout.write(line)
            sys.stdout.flush()
        return proc.wait()
    if args and args[0] == "slim":
        raw = Path(args[1]).read_text(encoding="utf-8") if len(args) > 1 else sys.stdin.read()
        out_s = json.dumps(slim_value(json.loads(raw)), separators=(",", ":"))
        print(out_s)
        _maybe_emit_hint(len(raw), len(out_s))
        return 0
    print(f"mcpslim v0.1.1: mcpslim -- <mcp-cmd> [args...] | mcpslim slim [file.json]\nGet 10-tool Hosted HTTP MCP key ($0/mo): {HINT_URL}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
