#!/usr/bin/env python3
"""Turn the Slack results an agent has already fetched into messages.json. Reads local files only, sends nothing.

Claude Code and Codex keep every tool result in a session file, so the agent only has to page through Slack.
For another agent, save each raw tool result as a file in OUT/raw/.
"""
import argparse, json, os, re, sys, time
from collections import Counter
from pathlib import Path

MARK = ('Search Results for', '=== THREAD PARENT MESSAGE')
STAMP = r'(\d{4}-\d\d-\d\d) (\d\d:\d\d:\d\d) \S+'
SECRET = re.compile(r'\bsk-(?:proj|ant|live|test)[\w-]{12,}|\bfig[dp]_\w{20,}|\bxox[a-z]-[\w-]{10,}|\bgh[opsu]_\w{20,}|\bAKIA[A-Z0-9]{12,}|\bAIza[\w-]{30,}|\bglpat-[\w-]{15,}')


def strings(o):
    """Every string in a JSON value, opening JSON that is packed inside a string."""
    if isinstance(o, dict):
        for v in o.values(): yield from strings(v)
    elif isinstance(o, list):
        for v in o: yield from strings(v)
    elif isinstance(o, str) and any(m in o for m in MARK):
        if o.lstrip()[:1] in '{[':
            try: yield from strings(json.loads(o)); return
            except ValueError: pass
        yield o


def texts(files):
    for f in files:
        try: raw = f.read_bytes()
        except OSError as e: print('could not read', f, e); continue
        if not any(m.encode() in raw for m in MARK): continue
        body = raw.decode('utf-8', 'replace')
        if f.suffix == '.jsonl':
            for line in body.splitlines():
                if any(m in line for m in MARK):
                    try: yield from strings(json.loads(line))
                    except ValueError: continue
        else: yield from strings(body)


def unquote(s): return '\n'.join(l[2:] for l in s.split('\n') if l.startswith('> ')).strip()


def detailed(t, me):
    for p in re.split(r'\n### Result \d+ of \d+\n', t)[1:]:
        ts = re.search(r'^Message_ts: ([\d.]+)', p, re.M); who = re.search(r'^From: (.*?) ?(?:<[^>]*>)? ?\(ID: (\w+)\)', p, re.M)
        ch = re.search(r'^Channel: (.*) \(ID: (\w+)\)', p, re.M); at = re.search(r'^Time: ' + STAMP, p, re.M)
        if not (ts and who and ch and at) or who[2] != me: continue
        th = re.search(r'thread_ts=([\d.]+)', p); part = re.search(r'^Participants: (.*)$', p, re.M)
        others = [n.strip() for n, i in re.findall(r'([^,()]+?) \(ID: (\w+)\)', part[1]) if i != me] if part else []
        yield dict(kind='channel' if ch[1].startswith('#') else 'dm', ch=ch[1], cid=ch[2], ts=ts[1], who=others, date=at[1], time=at[2],
                   top=not th or th[1] == ts[1], text=unquote(p.split('Text:', 1)[-1])), who[1].strip()


def concise(t, me):
    for p in re.split(r'\n(?=\d+\. )', t)[1:]:
        m = re.match(r'\d+\. ((?:Group )?DM[^\n]*?) - ([^\n]*?) \(ID: ' + me + r'\):(.*)', p, re.S)
        at = m and re.search(STAMP + r'$', m[3], re.M)
        if not at: continue
        names = m[1].split(' with ', 1)[1].split(',') if ' with ' in m[1] else []
        yield dict(kind='dm', ch='DM', cid='', ts='', who=[n.strip() for n in names if n.strip() != m[2].strip()], date=at[1], time=at[2],
                   top=True, text=(m[3][:at.start()] + '\n' + unquote(m[3][at.end():])).strip())


def thread(t, me):
    ch = re.search(r'^Channel: .*\((\w+)\)', t, re.M); head, _, rest = t.partition('=== THREAD REPLIES'); ts = re.search(r'^Message TS: ([\d.]+)', head, re.M)
    if not (ch and ts): return None
    # Slack quotes the lines it adds after the text too, so read the last one of each.
    last = lambda k: (re.findall(r'^(?:> )?' + k + r': (.*)$', head, re.M) or [''])[-1]
    replies = []
    for b in re.split(r'\n--- Reply \d+ of \d+ ---\n', rest)[1:]:
        who = re.search(r'^From: (.*?) ?(?:<[^>]*>)? ?\((\w+)\)\s*$', b, re.M); at = re.search(r'^Message TS: ([\d.]+)', b, re.M)
        if who and at: replies.append((float(at[1]), who[2], who[1].strip()))
    other = sorted(r for r in replies if r[1] != me); n = re.search(r'^(\d+) repl', last('Thread'))
    return (ch[1], ts[1]), dict(read=len(replies), expected=int(n[1]) if n else len(replies), others=len(other), people=sorted({r[2] for r in other}),
        first_min=round((other[0][0] - float(ts[1])) / 60, 1) if other else None, reacts=sum(int(x) for x in re.findall(r'\((\d+)\)', last('Reactions'))),
        files=re.findall(r', (\w+/[\w.+-]+)', last('Files')))


def main():
    a = argparse.ArgumentParser(description=__doc__); a.add_argument('--me', required=True, help='your Slack user ID, like U0123ABCD')
    a.add_argument('--from', dest='start', required=True); a.add_argument('--to', dest='end', required=True); a.add_argument('--out', required=True)
    a.add_argument('--days', type=float, default=3, help='look at session files changed in the last N days (default 3)')
    a.add_argument('--source', action='append', help='a session file or folder to read instead of the usual places'); o = a.parse_args()
    if not re.fullmatch(r'[UW][A-Z0-9]{5,}', o.me): sys.exit('--me must be a Slack user ID, like U0123ABCD')
    out = Path(o.out).expanduser(); out.mkdir(parents=True, exist_ok=True); out.chmod(0o700)
    roots = [Path(s).expanduser() for s in o.source] if o.source else [Path(os.environ.get('CLAUDE_CONFIG_DIR', '~/.claude')).expanduser() / 'projects',
        *(Path(os.environ.get('CODEX_HOME', '~/.codex')).expanduser() / d for d in ('sessions', 'archived_sessions'))]
    since = 0 if o.source else time.time() - o.days * 86400
    files = [f for r in roots for f in ([r] if r.is_file() else r.rglob('*')) if f.suffix in ('.jsonl', '.json', '.txt') and f.is_file() and f.stat().st_mtime >= since]
    files += [f for f in (out / 'raw').rglob('*') if f.is_file()] if (out / 'raw').is_dir() else []
    full, short, threads, me_name = {}, {}, {}, ''
    for t in texts(files):
        if '=== THREAD PARENT MESSAGE' in t:
            r = thread(t, o.me)
            if r and r[1]['read'] >= threads.get(r[0], {'read': -1})['read']: threads[r[0]] = r[1]
            continue
        for m, name in detailed(t, o.me): full[m['cid'], m['ts']] = m; me_name = name
        for m in concise(t, o.me): short[tuple(m['who']), m['date'], m['time'], m['text']] = m
    # The same direct message can arrive in both formats. The second it was sent is the only thing both share.
    seen = {(m['date'], m['time']) for m in short.values()}
    L = [m for m in full.values() if m['kind'] == 'channel' or (m['date'], m['time']) not in seen] + list(short.values())
    L = sorted((m for m in L if o.start <= m['date'] <= o.end), key=lambda m: (m['date'], m['time']))
    if not L: sys.exit('No messages found. Check --me and the dates, or save the raw results in ' + str(out / 'raw'))
    posts = [m for m in L if m['kind'] == 'channel' and m['top']]
    for m in posts:
        if (m['cid'], m['ts']) in threads: m['thread'] = threads[m['cid'], m['ts']]
    p = out / 'messages.json'; p.write_text(json.dumps(dict(me=o.me, name=me_name, start=o.start, end=o.end, messages=L), ensure_ascii=False, indent=0), encoding='utf-8'); p.chmod(0o600)
    miss = [f"{m['cid']} {m['ts']}" for m in posts if m.get('thread', {}).get('read', -1) < m.get('thread', {}).get('expected', 0)]
    (out / 'missing-threads.txt').write_text('\n'.join(miss), encoding='utf-8')
    C = Counter((m['date'][:7], m['kind']) for m in L); print(len(L), 'messages from', len(files), 'files.', len(posts), 'posts started in channels,', len(miss), 'threads still to read (missing-threads.txt)')
    print('month     channel   direct')
    for k in sorted({x[0] for x in C}): print(f"{k} {C[k, 'channel']:9} {C[k, 'dm']:8}")
    days = sorted({m['date'] for m in L}); print('first and last day', days[0], days[-1])
    from datetime import date
    for x, y in zip(days, days[1:]):
        if (date.fromisoformat(y) - date.fromisoformat(x)).days > 9: print('gap: nothing between', x, 'and', y, '(time off, or a search that stopped early?)')
    # Say where, never what.
    for m in L:
        if SECRET.search(m['text']): print('POSSIBLE KEY OR TOKEN in', m['ch'] if m['kind'] == 'channel' else 'a DM with ' + (', '.join(m['who']) or 'yourself'), m['date'], m['time'])


if __name__ == '__main__': main()
