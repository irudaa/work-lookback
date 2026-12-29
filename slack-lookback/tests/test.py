"""Runs the three scripts on a made-up workspace, with results stored the way Claude Code, Codex and raw files store them."""
import json, subprocess, sys, tempfile
from pathlib import Path

S = Path(__file__).resolve().parent.parent / 'scripts'; ME = 'U0TESTME1'


def run(name, *a, ok=True):
    r = subprocess.run([sys.executable, str(S / name), *map(str, a)], capture_output=True, text=True)
    assert (r.returncode == 0) == ok, r.stdout + r.stderr
    return r.stdout + r.stderr


def result(i, text, day, ch='#design (ID: C0TEST01)', extra=''):
    ts = f'17800000{i:02}.000100'
    return f'\n### Result {i} of 9\nChannel: {ch}\n{extra}From: Ana Test <ana@example.com> (ID: {ME}) \nTime: {day} 10:0{i}:00 CET\nMessage_ts: {ts}\nPermalink: [link](https://x.slack.com/archives/C0TEST01/p1)\nText:\n> {text}\n'


key = 'sk-' + 'proj-' + 'a' * 20
found = json.dumps({'results': '# Search Results for: \n' + result(1, 'Could you look at this *mockup*? :eyes:', '2026-03-02') + result(2, 'Thanks everyone', '2026-03-03') + result(3, 'Outside the period?', '2025-03-03') +
    result(4, f'my key is {key}', '2026-03-04') + result(5, 'the same second', '2026-04-01', 'DM (ID: D0TEST01)', f'Participants: Ana Test (ID: {ME}), Bo Test (ID: U0TESTBO1)\n')})
dms = json.dumps({'results': f'# Search Results for: \n\n1. DM with Ana Test, Bo Test - Ana Test (ID: {ME}): the same second 2026-04-01 10:05:00 CET\n2. DM with Ana Test, Bo Test - Ana Test (ID: {ME}): secret plan haha 2026-04-02 09:00:00 CEST\n3. DM with Ana Test, Helper - Ana Test (ID: {ME}): hi bot 2026-04-02 09:01:00 CEST\n'})
thread = json.dumps({'messages': 'Channel: #design (C0TEST01)\n\n=== THREAD PARENT MESSAGE ===\nFrom: Ana Test <ana@example.com> (' + ME + ')\nTime: x\nMessage TS: 1780000001.000100\n> Could you look?\n> Reactions: eyes (2)\n> Files: a.png (ID: F1, image/png, 3 KB)\n'
    '\n=== THREAD REPLIES (1 total) ===\n\n--- Reply 1 of 1 ---\nFrom: Bo Test <bo@example.com> (U0TESTBO1)\nTime: x\nMessage TS: 1780000121.000100\n> Sure\n'})

with tempfile.TemporaryDirectory() as t:
    t = Path(t); src = t / 'src'; out = t / 'out'; (out / 'raw').mkdir(parents=True); src.mkdir()
    (src / 'claude.jsonl').write_text(json.dumps({'message': {'content': [{'type': 'tool_result', 'content': [{'type': 'text', 'text': found}]}]}}) + '\nnot json\n')
    (src / 'codex.jsonl').write_text(json.dumps({'type': 'response_item', 'payload': {'type': 'function_call_output', 'output': json.dumps({'content': [{'type': 'text', 'text': dms}]})}}) + '\n')
    (out / 'raw' / 'thread.txt').write_text(thread)
    said = run('collect.py', '--me', ME, '--from', '2026-01-01', '--to', '2026-12-31', '--out', out, '--source', src)
    M = json.loads((out / 'messages.json').read_text())['messages']
    assert [m['kind'] for m in M].count('channel') == 3 and [m['kind'] for m in M].count('dm') == 3, M
    post = next(m for m in M if 'mockup' in m['text']); assert post['thread'] == dict(read=1, expected=1, others=1, people=['Bo Test'], first_min=2.0, reacts=2, files=['image/png']), post
    assert 'POSSIBLE KEY' in said and key not in said and 'gap' in said
    story = dict(bots=['Helper'], title='T <b>', lede='L', type='Type', type_line='Line', topics=[dict(name='Design', match='design')], traits=[dict(name='a', text='b')], strengths=[dict(title='s', quote='look at this mockup [...]')], growth=[dict(title='g', text='x')], goals=[{'from': '1%', 'to': '2%', 'title': 'x', 'what': 'y'}])
    save = lambda: (out / 'story.json').write_text(json.dumps(story)); save(); run('count.py', out); st = json.loads((out / 'stats.json').read_text())
    assert (st['total'], st['channel'], st['dm'], st['dm_people']) == (6, 3, 3, [['Bo Test', 2, 2]]) and st['repliers'] == [['Bo Test', 1]] and 'secret plan' not in (out / 'read.md').read_text()
    run('build.py', out); page = (out / 'index.html').read_text(); assert 'T &lt;b&gt;' in page and 'secret plan' not in page and '👀' in page
    story['strengths'][0]['quote'] = 'secret plan'; save(); assert 'only in a direct message' in run('build.py', out, ok=False)
    story['strengths'][0]['quote'] = 'never said this'; save(); assert 'not found' in run('build.py', out, ok=False)
    # Channels only, without any thread read
    (src / 'codex.jsonl').unlink(); (out / 'raw' / 'thread.txt').unlink(); story['strengths'][0].pop('quote'); save()
    (src / 'claude.jsonl').write_text(json.dumps({'x': json.dumps({'results': '# Search Results for: \n' + result(1, 'Hello team', '2026-03-02')})}))
    assert '1 threads still to read' in run('collect.py', '--me', ME, '--from', '2026-01-01', '--to', '2026-12-31', '--out', out, '--source', src); run('count.py', out); run('build.py', out)
    assert 'Not read' in (out / 'index.html').read_text()
print('ok')
