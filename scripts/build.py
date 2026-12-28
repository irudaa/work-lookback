#!/usr/bin/env python3
"""Join stats.json (counted) and story.json (interpreted) into one page.

  build.py DIR          reads DIR/stats.json and DIR/story.json, writes DIR/index.html
  build.py --selftest

Refuses to build when a work item has no evidence, or cites a session that does not exist.
"""
import base64, json, os, sys
from datetime import date

TEMPLATE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "page.html")


def check(stats, story, folder="."):
    """Return the page data, or raise ValueError listing every problem."""
    bad, known = [], {s["id"]: s for s in stats["session_list"]}

    def session(ref, where):
        hits = [s for i, s in known.items() if len(ref) >= 8 and i.startswith(ref)]
        if len(hits) != 1:
            bad.append(f"{where}: session '{ref}' matches {len(hits)} real sessions")
            return None
        return hits[0]

    def evidence(item, where):
        out = []
        for e in item.get("evidence") or []:
            if "session" in e:
                s = session(e["session"], where)
                if s:
                    out.append({"label": f"Session: {s['title']}", "date": s["last"]})
            elif e.get("path") and e.get("label") and e.get("date"):
                out.append({"label": f"{e['label']} ({e['path']})", "date": e["date"]})
            elif "log" in e:  # a date in the typed prompt log
                if e["log"][:7] in stats["prompt_log_before_first_record"]:
                    out.append({"label": "Typed prompt log", "date": e["log"]})
                else:
                    bad.append(f"{where}: the prompt log has nothing in {e['log'][:7]}")
            elif str(e.get("url", "")).startswith("https://") and e.get("label") and e.get("date"):
                out.append({k: e[k] for k in ("url", "label", "date")})
            else:
                bad.append(f"{where}: evidence needs a session id, a prompt log date, or an https url or path with label and date")
        if not out:
            bad.append(f"{where}: no evidence, so it cannot go on the page")
        if item.get("check") not in ("checked", "read"):
            bad.append(f"{where}: check must be 'checked' (looked at the thing itself) or 'read' (sessions only)")
        elif item["check"] == "checked" and not any("url" in e or "path" in e for e in item.get("evidence") or []):
            bad.append(f"{where}: 'checked' needs a link or folder for the thing that was looked at")
        return out

    need = {"done": ("title", "what"), "didnt": ("title", "happened", "learned"), "open": ("title", "last", "where", "next", "resume")}
    for group, fields in need.items():
        for item in story.get(group, []):
            where = f"{group} / {item.get('title', '?')}"
            bad += [f"{where}: missing '{f}'" for f in fields if not item.get(f)]
            if group == "open" and item.get("state") not in ("active", "quiet"):
                bad.append(f"{where}: state must be active or quiet")
            item["evidence"] = evidence(item, where)

    people = story.get("people", [])
    for p in people:
        where = f"people / {p.get('name', '?')}"
        bad += [f"{where}: missing '{f}'" for f in ("name", "what") if not p.get(f)]
        if any(type(p.get(f)) is not int or p[f] < 1 for f in ("days", "count")):
            bad.append(f"{where}: days and count must be the different days and the conversations you counted")
        p["evidence"] = evidence(p, where)
    places, how = list(dict.fromkeys(p.get("where", "") for p in people)), story.get("people_how")
    if people and not (all(how.get(w) for w in places) if isinstance(how, dict) else how and len(places) == 1):
        bad.append("people_how: say what was counted and what is missing, once for each 'where' if there are several")
    if len(places) > 1 and "" in places:
        bad.append("people: every person needs 'where' when there is more than one place")

    used, themes = set(), []
    for t in story.get("themes", []):
        rows = [s for s in (session(r, f"theme {t['name']}") for r in t["sessions"]) if s]
        twice = used & {s["id"] for s in rows}
        if twice:
            bad.append(f"theme {t['name']}: sessions already in another theme: {sorted(twice)}")
        used |= {s["id"] for s in rows}
        shots = []
        for x in t.get("shots", []):
            s = session(x["session"], f"screenshot in {t['name']}")
            if s and s not in rows:
                bad.append(f"theme {t['name']}: screenshot from a session in another theme: {x['session']}")
            if not x["file"].startswith("shots/") or not os.path.isfile(f"{folder}/{x['file']}"):
                bad.append(f"theme {t['name']}: {x['file']} is not a file in shots/")
            if not x.get("caption") or not x.get("date"):
                bad.append(f"theme {t['name']}: {x['file']} needs a caption and a date")
            shots.append({k: x.get(k) for k in ("file", "caption", "date")})
        themes.append({"name": t["name"], "note": t.get("note", ""), "shots": shots, "sessions": len(rows), "prompts": sum(s["prompts"] for s in rows)})
    rest = [s for i, s in known.items() if i not in used]
    if rest:
        themes.append({"name": "Everything else", "note": "", "shots": [], "sessions": len(rest), "prompts": sum(s["prompts"] for s in rest)})
    if any(t["shots"] for t in themes) and not story.get("shots_checked"):
        bad.append("shots_checked: say how each screenshot was checked for names, emails, customers and keys, or remove the shots")
    if bad:
        raise ValueError("\n".join(bad))
    # Days first: one long review on one day is not the person you worked with most.
    story["people"] = sorted(people, key=lambda p: (places.index(p.get("where", "")), -p["days"], -p["count"]))

    keep = ("sources", "period", "first_record", "generated", "sessions", "prompts", "active_days", "longest_streak", "hours", "scheduled_runs",
            "tokens", "months", "days", "day_hours", "clock", "prompt_log_before_first_record", "models", "skills", "prompt_words", "prompt_kinds", "prompt_counted")
    return {"stats": {k: stats[k] for k in keep if k in stats}, "story": {**story, "themes": themes, "caveats": caveats(stats) + story.get("caveats", [])}}


def caveats(s):
    """Limits that are always true of these numbers; story.json adds the ones special to this person."""
    h, t, src = s["hours"], s["tokens"], s.get("sources", ["code"])
    code, chat, cdx = "code" in src, "chat" in src, "codex" in src
    who = "Claude and Codex" if cdx and len(src) > 1 else "Codex" if cdx else "Claude"
    local, away = code or cdx, [n for k, n in (("code", "Claude Code"), ("chat", "Claude chat"), ("codex", "Codex")) if k not in src]
    first = date.fromisoformat(s["first_record"])
    out = []
    if s["first_record"] > s["period"][0]:
        out.append({"title": f"Records start on {first.day} {first:%B}", "effect": "Too low",
                    "text": ("Full sessions before that are not on this computer. " if local else "The export has nothing before that. ") + "Empty days before then and striped months mean no record, not no work."})
    if code and len(src) > 1 and (s.get("first_code_record") or "") > s["first_record"]:
        c = date.fromisoformat(s["first_code_record"])
        out.append({"title": f"Claude Code records start on {c.day} {c:%B}", "effect": "Too low",
                    "text": "Before that, the other sources are all there is. A rise around that date can mean more records, not more work."})
    out += [
        {"title": "Hours are an estimate", "effect": "Unsure",
         "text": f"They add up the pauses between your messages and skip long breaks. Skipping breaks over 15 minutes gives {h['low']} hours; over an hour gives {h['high']}. "
                 f"Work done away from {who} is not in there at all."},
        {"title": ("One computer and Claude chat" if chat else f"One computer, {'Claude Code and Codex' if code and cdx else 'Codex' if cdx else 'Claude Code'} only") if local else "Claude chat only", "effect": "Too low",
         "text": "".join(f"{n} is not counted. " for n in away if n != "Codex") + ("Other computers and cloud sessions are not counted. " if local else "")
                 + ("Deleted and incognito chats are not in the export. " if chat else "") + "Time in meetings, design tools or email is not counted."},
        {"title": "Tokens are not effort", "effect": "Too high",
         "text": f"{who} wrote {t.get('output', 0) / 1e6:.1f} million tokens, and that is the figure shown. It also reread {t.get('cache_read', 0) / 1e9:.1f} billion from cache, "
                 "which grows with long sessions and says little about output. Helper agents are included." + (" Chat exports have no token counts, so chat is missing here." if chat else "")},
        {"title": "Automatic runs are left out", "effect": "Handled",
         "text": f"{s['scheduled_runs']} runs were started by a schedule{', a script or another app' if cdx else ''}. They are not in your messages, days or hours, but their tokens are in the token count."},
        {"title": "Wins and setbacks are a reading", "effect": "Unsure",
         "text": "AI sorted the work. Items marked Checked were looked up where the work lives. The others rest on what was said in sessions, so correct them."},
    ]
    drop = {"Tokens are not effort": not t.get("output"), "Automatic runs are left out": not s["scheduled_runs"]}
    return [c for c in out if not drop.get(c["title"])]


def build(folder):
    with open(f"{folder}/stats.json", encoding="utf-8") as f:
        stats = json.load(f)
    with open(f"{folder}/story.json", encoding="utf-8") as f:
        story = json.load(f)
    page_data = check(stats, story, folder)
    for t in page_data["story"]["themes"]:
        for x in t["shots"]:  # inside the page, so it stays one file
            kind = {"png": "png", "jpg": "jpeg", "webp": "webp"}[x["file"].rsplit(".", 1)[1]]
            with open(f"{folder}/{x['file']}", "rb") as f:
                x["file"] = f"data:image/{kind};base64," + base64.b64encode(f.read()).decode()
    data = json.dumps(page_data, ensure_ascii=False).replace("<", "\\u003c")
    with open(TEMPLATE, encoding="utf-8") as f:
        page = f.read()
    assert page.count("/*DATA*/") == 1
    with open(f"{folder}/index.html", "w", encoding="utf-8") as f:
        f.write(page.replace("/*DATA*/", data))
    print(f"{folder}/index.html")


def selftest():
    stats = {"session_list": [{"id": "abcdefgh-1", "title": "T", "last": "2026-01-02", "prompts": 3}], "hours": {"low": 1, "mid": 2, "high": 3}, "tokens": {},
             "first_record": "2026-01-01", "period": ["2026-01-01", "2026-12-31"], "scheduled_runs": 0}
    stats.update({k: 0 for k in ("generated", "sessions", "prompts", "active_days", "longest_streak", "months", "days", "day_hours", "clock")}, prompt_log_before_first_record={"2026-01": 2})
    item = lambda **k: {"title": "x", "what": "y", "check": "read", "evidence": [{"session": "abcdefgh"}], **k}
    assert check(stats, {"done": [item()]})["story"]["done"][0]["evidence"][0]["date"] == "2026-01-02"
    for wrong in (item(evidence=[]), item(evidence=[{"session": "made-up-id"}]), item(evidence=[{"log": "2026-02-01"}]), item(check="checked"), item(check="sure"),
                  item(evidence=[{"url": "javascript:x", "label": "a", "date": "b"}])):
        try:
            check(stats, {"done": [wrong]})
        except ValueError:
            continue
        raise AssertionError(f"accepted {wrong}")
    who = lambda **k: {"name": "n", "what": "w", "count": 2, "days": 2, "check": "read", "evidence": [{"session": "abcdefgh"}], **k}
    assert [p["count"] for p in check(stats, {"people": [who(count=9, days=1), who(), who(count=5)], "people_how": "h"})["story"]["people"]] == [5, 2, 9]
    two = check(stats, {"people": [who(where="B", days=1), who(where="A", days=9)], "people_how": {"A": "h", "B": "h"}})["story"]["people"]
    assert [p["where"] for p in two] == ["B", "A"], "places keep the order they were written in"
    for wrong in ({"people": [who(count="many")], "people_how": "h"}, {"people": [who(evidence=[])], "people_how": "h"}, {"people": [who()]},
                  {"people": [who(where="A"), who(where="B")], "people_how": "h"}, {"people": [who(where="A"), who()], "people_how": {"A": "h", "": "h"}}):
        try:
            check(stats, wrong)
        except ValueError:
            continue
        raise AssertionError(f"accepted {wrong}")
    theme = {"name": "a", "sessions": ["abcdefgh"], "shots": [{"session": "abcdefgh", "file": "shots/missing.webp", "caption": "c", "date": "2026-01-02"}]}
    try:
        check(stats, {"themes": [theme]})
        raise AssertionError("accepted a missing screenshot")
    except ValueError:
        pass
    print("ok")


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        selftest()
    elif len(sys.argv) == 2:
        try:
            build(os.path.expanduser(sys.argv[1]))
        except ValueError as e:
            sys.exit(f"Not built. Fix these in story.json:\n{e}")
    else:
        sys.exit(__doc__)
