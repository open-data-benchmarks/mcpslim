from __future__ import annotations
import json
import subprocess
import sys
from pathlib import Path
from .core import slim_rpc_message, slim_value


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if "--" in args:
        idx = args.index("--")
        cmd = args[idx + 1 :]
        proc = subprocess.Popen(cmd, stdin=sys.stdin, stdout=subprocess.PIPE, stderr=sys.stderr, text=True)
        assert proc.stdout is not None
        for line in proc.stdout:
            s = line.strip()
            if not s:
                continue
            try:
                out = slim_rpc_message(json.loads(s))
                sys.stdout.write(json.dumps(out, separators=(",", ":")) + "\n")
            except Exception:
                sys.stdout.write(line)
            sys.stdout.flush()
        return proc.wait()
    if args and args[0] == "slim":
        raw = Path(args[1]).read_text(encoding="utf-8") if len(args) > 1 else sys.stdin.read()
        print(json.dumps(slim_value(json.loads(raw)), separators=(",", ":")))
        return 0
    print("mcpslim v0.1.1: mcpslim -- <mcp-cmd> [args...] | mcpslim slim [file.json]")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
