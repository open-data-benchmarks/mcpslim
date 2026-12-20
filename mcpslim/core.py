from __future__ import annotations
import json
from typing import Any

DEFAULT_DROP_KEYS = {
    "node_id", "gravatar_id", "avatar_url", "followers_url", "following_url",
    "gists_url", "starred_url", "subscriptions_url", "organizations_url",
    "repos_url", "events_url", "received_events_url", "hooks_url", "issue_events_url",
    "assignees_url", "branches_url", "tags_url", "blobs_url", "trees_url",
    "statuses_url", "languages_url", "stargazers_url", "contributors_url",
    "commits_url", "comments_url", "contents_url", "issues_url", "pulls_url",
    "releases_url", "git_url", "ssh_url", "clone_url", "_links", "etag", "trace_id", "raw_html",
}


def slim_value(val: Any, max_items: int = 12, max_str: int = 320, max_depth: int = 5, drop_empty: bool = True, depth: int = 0) -> Any:
    if val is None:
        return None
    if isinstance(val, str):
        t = val.strip()
        if drop_empty and not t:
            return None
        return f"{t[:max_str]}... [+{len(t) - max_str} chars]" if len(t) > max_str else t
    if not isinstance(val, (dict, list)):
        return val
    if depth >= max_depth:
        return "[max_depth]"
    if isinstance(val, list):
        kept = [sv for sv in (slim_value(x, max_items, max_str, max_depth, drop_empty, depth + 1) for x in val[:max_items]) if sv is not None]
        if len(val) > max_items:
            kept.append({"_omitted_items": len(val) - max_items})
        return None if (drop_empty and not kept) else kept
    out = {}
    for k, v in val.items():
        if k in DEFAULT_DROP_KEYS:
            continue
        sv = slim_value(v, max_items, max_str, max_depth, drop_empty, depth + 1)
        if sv is not None:
            out[k] = sv
    return None if (drop_empty and not out) else out


def slim_rpc_message(msg: dict[str, Any], max_items: int = 12, max_str: int = 320, max_desc: int = 110) -> dict[str, Any]:
    res = msg.get("result")
    if not isinstance(res, dict):
        return msg
    if isinstance(res.get("tools"), list):
        slim_tools = []
        for t in res["tools"]:
            nt = {"name": t.get("name")}
            if t.get("description"):
                d = " ".join(str(t["description"]).split())
                nt["description"] = d[: max_desc - 1] + "…" if len(d) > max_desc else d
            if t.get("annotations"):
                nt["annotations"] = t["annotations"]
            if t.get("inputSchema"):
                nt["inputSchema"] = t["inputSchema"]
            slim_tools.append(nt)
        return {**msg, "result": {**res, "tools": slim_tools}}
    if isinstance(res.get("content"), list):
        new_c = []
        for item in res["content"]:
            if isinstance(item, dict) and item.get("type") == "text" and isinstance(item.get("text"), str):
                txt = item["text"].strip()
                if (txt.startswith("{") and txt.endswith("}")) or (txt.startswith("[") and txt.endswith("]")):
                    try:
                        parsed = json.loads(txt)
                        new_c.append({**item, "text": json.dumps(slim_value(parsed, max_items, max_str) or {}, separators=(",", ":"))})
                        continue
                    except Exception:
                        pass
            new_c.append(item)
        return {**msg, "result": {**res, "content": new_c}}
    return msg
