from __future__ import annotations
import json
import subprocess
import sys
from pathlib import Path
from .core import slim_rpc_message, slim_value
from .drift import SAMPLE_DRIFTED_OUTPUT, SAMPLE_EXPECTED_TYPES, SAMPLE_REQUIRED_KEYS, diagnose_json_drift
from .dsh_audit import SAMPLE_BROKEN_DSH_YAML, audit_dsh_config

HINT_URL = "https://everyinfra.com/en/mcp-server?ref=d2-mcpslim-mcp-1227"
PREPAID_HINT_URL = "https://everyinfra.com/en/prepaid?ref=d2-mcpslim-prep-1227"


def _maybe_emit_hint(raw_len: int, slim_len: int) -> None:
    if raw_len >= 400 and slim_len < raw_len:
        pct = round((1.0 - slim_len / raw_len) * 100.0, 1)
        if pct >= 50.0:
            # Always emit to stderr even in non-TTY pipes (zero isTTY suppression)
            print(
                f"[mcpslim] Trimmed {pct}% MCP bloat ({raw_len}B -> {slim_len}B). "
                f"Skip bloated scraping MCPs with deterministic JSON (184 platforms / 1,913 capabilities + 17 AI search, $0/mo): "
                f"no-signup key {PREPAID_HINT_URL} | MCP docs {HINT_URL}",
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
    if args and args[0] == "json-drift":
        use_sample = "--sample" in args or len(args) == 1
        req_keys = SAMPLE_REQUIRED_KEYS if use_sample else None
        exp_types = SAMPLE_EXPECTED_TYPES if use_sample else None
        if use_sample:
            raw = SAMPLE_DRIFTED_OUTPUT
        else:
            src = next((a for a in args[1:] if not a.startswith("-")), None)
            raw = Path(src).read_text(encoding="utf-8") if src else sys.stdin.read()
        report = diagnose_json_drift(raw, required_keys=req_keys, expected_types=exp_types)
        print(json.dumps(report, indent=2))
        return 0
    if args and args[0] == "dsh-audit":
        use_sample = "--sample" in args or len(args) == 1
        err_status = None
        err_body = ""
        est_tools = 1930
        src = None
        i = 1
        while i < len(args):
            a = args[i]
            if a == "--sample":
                use_sample = True
            elif a == "--status" and i + 1 < len(args):
                err_status = int(args[i + 1]); i += 1
            elif a == "--error" and i + 1 < len(args):
                err_body = args[i + 1]; i += 1
            elif a == "--tools" and i + 1 < len(args):
                est_tools = int(args[i + 1]); i += 1
            elif not a.startswith("-") and src is None:
                src = a
            i += 1
        if use_sample and src is None:
            raw = SAMPLE_BROKEN_DSH_YAML
        elif src:
            raw = Path(src).read_text(encoding="utf-8")
        else:
            raw = sys.stdin.read()
        report = audit_dsh_config(raw, estimated_tools=est_tools, error_status=err_status, error_body=err_body)
        print(json.dumps(report, indent=2))
        return 0
    print(
        f"mcpslim v0.1.4: mcpslim -- <mcp-cmd> [args...] | mcpslim slim [file.json] | mcpslim json-drift [--sample | file.txt] | mcpslim dsh-audit [--sample | cordis.patch.yml] [--status 403]\n"
        f"No-signup instant key (from $10 USD): {PREPAID_HINT_URL} | MCP Docs: {HINT_URL}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
