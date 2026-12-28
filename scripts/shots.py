#!/usr/bin/env python3
"""Pull candidate screenshots out of the session files, for a person or Claude to choose from.

  shots.py DIR [--per 4]     reads DIR/stats.json, writes DIR/candidates/<session>-<n>.<ext> and list.json
  shots.py --selftest

These are raw and may show private things, so nothing here goes on a page until someone has looked at it.
"""
import base64, glob, hashlib, json, os, struct, sys
from multiprocessing import Pool

ROOT = os.path.join(os.environ.get("CLAUDE_CONFIG_DIR") or os.path.expanduser("~/.claude"), "projects")
EXT = {"image/png": "png", "image/jpeg": "jpg", "image/webp": "webp"}


def size(b):
    """(width, height) of a PNG or JPEG, else None."""
    if b[:8] == b"\x89PNG\r\n\x1a\n":
        return struct.unpack(">II", b[16:24])
    i = 2
    while b[:2] == b"\xff\xd8" and i + 9 < len(b):
        if b[i] != 0xFF:
            return None
        if 0xC0 <= b[i + 1] <= 0xCF and b[i + 1] not in (0xC4, 0xC8, 0xCC):
            h, w = struct.unpack(">HH", b[i + 5:i + 9])
            return w, h
        i += 2 + struct.unpack(">H", b[i + 2:i + 4])[0]


def images(node):
    """Every base64 image inside a message, however deep."""
    if isinstance(node, dict):
        src = node.get("source")
        if node.get("type") == "image" and isinstance(src, dict) and src.get("type") == "base64":
            yield src.get("media_type"), src.get("data") or ""
        else:
            for v in node.values():
                yield from images(v)
    elif isinstance(node, list):
        for v in node:
            yield from images(v)


def session(job):
    path, sid, out, per = job
    seen, found, day = set(), [], ""
    with open(path, errors="replace", encoding="utf-8") as f:
        for line in f:
            if '"base64"' not in line:
                continue
            try:
                row = json.loads(line)
            except ValueError:
                continue
            day = row.get("timestamp", "")[:10] or day  # some rows carry no time of their own
            for kind, data in images((row.get("message") or {}).get("content")):
                try:
                    raw = base64.b64decode(data)
                except ValueError:
                    continue
                wh, key = size(raw), hashlib.md5(raw).hexdigest()
                # Screen-shaped and large enough to read; skips icons, crops and very long strips.
                if kind in EXT and wh and wh[0] >= 600 and wh[1] >= 350 and .4 < wh[1] / wh[0] < 1.6 and key not in seen:
                    seen.add(key)
                    found.append((len(raw) / (wh[0] * wh[1]), len(found), day, EXT[kind], raw))
    # Later half shows the result rather than the start; there, the most detailed images win.
    # shortcut: detail is measured by bytes per pixel, replace if it keeps offering photos over screens.
    late = sorted(found[len(found) // 2:], key=lambda x: x[0], reverse=True)[:per]
    rows = []
    for n, (_, _, day, ext, raw) in enumerate(sorted(late, key=lambda x: x[1])):
        name = f"{sid[:8]}-{n}.{ext}"
        with open(f"{out}/{name}", "wb") as f:
            f.write(raw)
        rows.append({"file": name, "session": sid, "date": day, "of": len(found)})
    return rows


def main(folder, per):
    with open(f"{folder}/stats.json", encoding="utf-8") as f:
        ids = [s["id"] for s in json.load(f)["session_list"]]
    out = f"{folder}/candidates"
    os.makedirs(out, exist_ok=True)
    jobs = [(p, i, out, per) for i in ids for p in glob.glob(f"{ROOT}/*/{i}.jsonl")]
    with Pool() as pool:
        rows = [r for part in pool.imap(session, jobs) for r in part]
    with open(f"{out}/list.json", "w", encoding="utf-8") as f:
        json.dump(rows, f, indent=1)
    print(f"{len(rows)} candidates from {len({r['session'] for r in rows})} of {len(ids)} sessions in {out}")


def selftest():
    assert size(b"\x89PNG\r\n\x1a\n" + b"\0" * 8 + struct.pack(">II", 800, 600)) == (800, 600)
    assert size(b"\xff\xd8\xff\xc0\0\x11\x08" + struct.pack(">HH", 600, 800) + b"\0" * 9) == (800, 600)
    pic = {"type": "image", "source": {"type": "base64", "media_type": "image/png", "data": "x"}}
    assert list(images([{"type": "tool_result", "content": [pic]}, {"type": "text"}])) == [("image/png", "x")]
    print("ok")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["--selftest"]:
        selftest()
    elif a and not a[0].startswith("-"):
        main(os.path.expanduser(a[0]), int(a[a.index("--per") + 1]) if "--per" in a else 4)
    else:
        sys.exit(__doc__)
