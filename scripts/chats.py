"""Read a Claude chat export (Settings > Privacy > Export data) into the shape collect.py counts.

Takes the zip as it was downloaded, an unzipped folder, or a conversations.json. Nothing is unpacked to disk.
"""
import io, json, os, zipfile

# shortcut: Anthropic does not document this format, so fields are read defensively; revisit if an export counts as empty


def files_in(path):
    """Every JSON file inside, however the export was split or nested."""
    if isinstance(path, str) and os.path.isdir(path):
        for folder, _, names in os.walk(path):
            for n in sorted(names):
                if n.endswith((".json", ".zip")):
                    yield from files_in(os.path.join(folder, n))
    elif zipfile.is_zipfile(path):
        with zipfile.ZipFile(path) as z:
            for n in z.namelist():
                if n.endswith(".zip"):
                    yield from files_in(io.BytesIO(z.read(n)))
                elif n.endswith(".json"):
                    yield z.read(n)
    elif isinstance(path, str):
        with open(path, "rb") as f:
            yield f.read()


def conversations(paths):
    found = {}
    for path in paths:
        for raw in files_in(path):
            try:
                data = json.loads(raw.decode("utf-8-sig"))
            except ValueError:
                continue
            for c in data if isinstance(data, list) else [data]:
                if isinstance(c, dict) and c.get("uuid") and isinstance(c.get("chat_messages"), list):
                    old = found.get(c["uuid"])
                    if not old or len(c["chat_messages"]) > len(old["chat_messages"]):
                        found[c["uuid"]] = c
    return found


def typed(m):
    """The words of a message. Pasted files sit in attachments and are left out."""
    blocks = "\n".join(b.get("text") or "" for b in m.get("content") or [] if isinstance(b, dict) and b.get("type") == "text")
    return blocks.strip() or m.get("text") or ""


def read(paths, clean, link):
    out = {"human": [], "usage": {}, "sched": [], "prs": {}, "title": {}, "last": {}, "links": {}, "bad": 0}
    for sid, c in conversations(paths).items():
        out["title"][sid] = c.get("name") or None
        for i, m in enumerate(c["chat_messages"]):
            ts, text = m.get("created_at"), typed(m)
            if not ts:
                out["bad"] += 1
                continue
            for x in link.finditer(text):
                e = out["links"].setdefault((("figma", x[1]) if x[1] else ("miro", x[3]), sid, ts[:10]), {})
                e[x[2] or ""] = e.get(x[2] or "", 0) + 1
            if m.get("sender") == "human":
                out["human"].append((m.get("uuid") or f"{sid}-{i}", ts, sid, "/Claude chat", clean(text)[:400]))
            elif text and ts >= out["last"].get(sid, ("",))[0]:
                out["last"][sid] = (ts, clean(text)[:700])
    return out
