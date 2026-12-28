"""Read OpenAI Codex sessions from this computer into the shape collect.py counts."""
import glob, json, os, re
from datetime import datetime, timedelta

ROOT = os.environ.get("CODEX_HOME", os.path.expanduser("~/.codex"))

# shortcut: OpenAI does not document these files, so fields are read defensively; revisit if a session counts as empty


def files(root):
    return [p for d in ("sessions", "archived_sessions") for p in sorted(glob.glob(f"{glob.escape(root)}/{d}/**/rollout-*.jsonl", recursive=True))]


def when(ts):
    return datetime.fromisoformat(ts.replace("Z", "+00:00"))


def words_in(content):
    return "\n".join(c.get("text") or "" for c in content or [] if isinstance(c, dict))


def titles(root):
    try:
        with open(f"{root}/session_index.jsonl", errors="replace", encoding="utf-8") as f:
            return {d["id"]: d.get("thread_name") for d in map(json.loads, f)}
    except (OSError, ValueError, KeyError):
        return {}


def read(root, clean, link):
    out = {"human": [], "usage": {}, "sched": [], "prs": {}, "title": {}, "last": {}, "links": {}, "skills": set(), "bad": 0, "ids": set()}
    names = titles(root)
    for path in files(root):
        sid = cwd = copied = model = None
        source, total, typed = "", {}, []
        with open(path, errors="replace", encoding="utf-8") as f:
            for line in f:
                try:
                    d = json.loads(line)
                    kind, ts, p = d["type"], d["timestamp"], d["payload"]
                    what = p.get("type")
                except (ValueError, KeyError, TypeError, AttributeError):
                    out["bad"] += 1
                    continue
                if kind == "session_meta" and not sid:  # a fork repeats its parent's header after its own
                    sid, cwd, source = p.get("id"), p.get("cwd"), p.get("source")
                    copied = when(ts) + timedelta(seconds=1) if p.get("forked_from_id") else None
                    out["ids"].add(sid)
                    out["title"][sid] = clean(names.get(sid) or "") or None
                    continue
                if not sid:
                    continue
                old = copied and when(ts) < copied  # a fork writes its parent's history again in its first instant
                if kind == "turn_context":
                    model = p.get("model") or model
                elif what == "token_count" and p.get("info"):
                    now = p["info"].get("total_token_usage") or {}
                    step = {k: v - total.get(k, 0) for k, v in now.items() if isinstance(v, int)}
                    if any(v < 0 for v in step.values()):
                        step = p["info"].get("last_token_usage") or {}
                    total = now
                    if not old and any(step.values()):
                        cached = step.get("cached_input_tokens", 0)
                        out["usage"][(sid, ts, len(out["usage"]))] = (ts, sid, model or "codex", [step.get("input_tokens", 0) - cached, step.get("output_tokens", 0), cached, 0])
                elif old:
                    continue
                elif what == "user_message":
                    typed.append((ts, p.get("message") or ""))
                elif what == "item_completed" and (p.get("item") or {}).get("type") == "UserMessage":
                    typed.append((ts, words_in(p["item"].get("content"))))
                elif what == "message" and p.get("role") == "assistant":
                    text = words_in(p.get("content"))
                    if text and isinstance(source, str):
                        out["last"][sid] = (ts, clean(text)[:700])
                elif what == "message" and p.get("role") == "user":
                    out["skills"] |= {(sid, ts, n) for n in re.findall(r"^\s*<skill>\s*<name>([^<]+)</name>", words_in(p.get("content")))}
        if not isinstance(source, str):
            continue  # a helper agent: its tokens count, its instructions were not typed by the person
        seen = {}
        for i, (ts, text) in enumerate(typed):
            if text in seen and abs(when(ts) - seen[text]) < timedelta(seconds=5):
                continue  # some versions log one message in two ways
            seen[text] = when(ts)
            row = (f"{sid}-{i}", ts, sid)
            if source == "exec":  # started by a script or another app
                out["sched"].append(row)
                continue
            text = text.split("## My request for Codex:")[-1]
            for x in link.finditer(text):
                e = out["links"].setdefault((("figma", x[1]) if x[1] else ("miro", x[3]), sid, ts[:10]), {})
                e[x[2] or ""] = e.get(x[2] or "", 0) + 1
            out["human"].append((*row, cwd, clean(text)[:400]))
    return out
