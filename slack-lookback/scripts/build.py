#!/usr/bin/env python3
"""Build OUT/index.html from stats.json and story.json. Stops if a quote is not in your own channel messages."""
import base64, html, json, re, sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
E = dict(zip('slightly_smiling_face joy thinking_face eyes sweat_smile thumbsup +1 pray smile wink stuck_out_tongue star-struck sun disappointed confused rolling_on_the_floor_laughing heart_hands question grinning smiley grin laughing satisfied blush heart fire tada partying_face clap raised_hands ok_hand wave muscle rocket white_check_mark heavy_check_mark x warning sob cry sunglasses heart_eyes upside_down_face relaxed innocent point_up point_right point_down point_left saluting_face melting_face face_with_rolling_eyes neutral_face grimacing flushed scream facepalm shrug see_no_evil 100 sparkles star zap bulb memo calendar mag link coffee pizza beers bug rotating_light hourglass bow skull thumbsdown -1 hugging_face smiling_face_with_3_hearts two_hearts purple_heart blue_heart green_heart yellow_heart exclamation speech_balloon dart one two three crossed_fingers smirk pensive sleeping nerd_face robot_face'.split(),
    '🙂 😂 🤔 👀 😅 👍 👍 🙏 😄 😉 😛 🤩 ☀️ 😞 😕 🤣 🫶 ❓ 😀 😃 😁 😆 😆 😊 ❤️ 🔥 🎉 🥳 👏 🙌 👌 👋 💪 🚀 ✅ ✔️ ❌ ⚠️ 😭 😢 😎 😍 🙃 ☺️ 😇 ☝️ 👉 👇 👈 🫡 🫠 🙄 😐 😬 😳 😱 🤦 🤷 🙈 💯 ✨ ⭐ ⚡ 💡 📝 📅 🔍 🔗 ☕ 🍕 🍻 🐛 🚨 ⏳ 🙇 💀 👎 👎 🤗 🥰 💕 💜 💙 💚 💛 ❗ 💬 🎯 1️⃣ 2️⃣ 3️⃣ 🤞 😏 😔 😴 🤓 🤖'.split()))
esc, n = html.escape, lambda x: f'{x:,}'
pct = lambda r: round(100 * r['yes'] / r['of']) if r['of'] else 0
frac = lambda r: f"{pct(r)}% ({r['yes']}/{r['of']})"
day = lambda d: f"{int(d[8:])} {date.fromisoformat(d):%B}"
hour = lambda h: f"{int(h) % 12 or 12} {'am' if int(h) < 12 else 'pm'}"
# Words only: Slack adds its own marks for bold, links and emoji.
squash = lambda t: ' '.join(re.findall(r'\w+', re.sub(r':[a-z0-9_+\-]+:', ' ', re.sub(r'<[^>|]*\|?([^>]*)>', r'\1', html.unescape(t))).replace('_', ' ').lower()))


def check(story, channel, dms):
    """Every quote must be the person's own words from a channel."""
    own, private, bad = squash('\n'.join(m['text'] for m in channel)), squash('\n'.join(m['text'] for m in dms)), []
    quotes = [x['quote'] for k in ('strengths', 'growth') for x in story.get(k, []) if x.get('quote')] + [story[k]['before'] for k in ('rewrite',) if story.get(k)]
    quotes += [r['wrote'] for r in story.get('language', {}).get('rows', [])]
    for q in quotes:
        for part in re.split(r'\[\.\.\.\]|\*\*', q):
            part = squash(part)
            if part and part not in own: bad.append(('only in a direct message: ' if part in private else 'not found: ') + part[:80])
    for k in ('title', 'lede', 'type', 'type_line', 'traits', 'strengths', 'growth', 'goals', 'topics'):
        if not story.get(k): bad.append('missing in story.json: ' + k)
    if bad: sys.exit('Stopped. Fix or remove these:\n- ' + '\n- '.join(bad))


def main(out):
    s, story, D = (json.loads((out / f).read_text(encoding='utf-8')) for f in ('stats.json', 'story.json', 'messages.json'))
    check(story, [m for m in D['messages'] if m['kind'] == 'channel'], [m for m in D['messages'] if m['kind'] == 'dm'])
    bold = lambda t: re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', esc(t))

    def pic(e):
        for x in ('png', 'gif', 'jpg'):
            f = out / 'emoji' / f'{Path(e).name}.{x}'
            if f.exists(): return f'<img alt="{esc(e)}" src="data:image/{x.replace("jpg", "jpeg")};base64,{base64.b64encode(f.read_bytes()).decode()}">'
        return f'<span class="big" role="img" aria-label="{esc(e)}">{E[e]}</span>' if e in E else f'<span class="cust">:{esc(e)}:</span>'
    rank = lambda L, st=1: '<ol class="rank">' + ''.join(f'<li><span>{i}</span><b>{esc(a)}</b><span>{b}</span></li>' for i, (a, b) in enumerate(L, st)) + '</ol>'

    def bars(L, top=None):
        top = top or max([v for _, v, _ in L] + [1])
        return '<ul class="bars">' + ''.join(f'<li><div class="t"><span>{esc(a)}</span><span>{b}</span></div><i{" class=off2" if a == "No picture" else ""} style="width:{100 * v / top:.0f}%"></i></li>' for a, v, b in L) + '</ul>'
    table = lambda head, rows: '<div class="wrap"><table><tr>' + ''.join(f'<th>{x}</th>' for x in head) + '</tr>' + ''.join('<tr>' + ''.join(f'<td>{x}</td>' for x in r) + '</tr>' for r in rows) + '</table></div>'
    head = lambda h, p='': f'<div class="head"><h2>{h}</h2>{f"<p>{p}</p>" if p else ""}</div>'
    S = []
    def add(title, tone, body): S.append(f'<section class="band"{f" data-tone={tone}" if tone else ""} data-t="{title}"><div class="in part{" poster" if tone else ""}">{body}</div></section>')
    cards = lambda k: '<ul class="three">' + ''.join(f"<li><h3>{esc(x['title'])}</h3>" + (f"<p>{esc(x['text'])}</p>" if x.get('text') else '') + (f"<blockquote>{esc(x['quote'])}<small>{esc(x.get('when', ''))}</small></blockquote>" if x.get('quote') else '') + '</li>' for x in story[k]) + '</ul>'

    add('Start', 'fir', f"<h1 class=\"cov\">{esc(story['title'])}</h1><p class=\"sub\">{esc(story['lede'])}</p>")
    dmn = f'<div><strong>{n(s["dm"])}</strong><span>direct messages</span></div>' if s['dm'] else ''
    add('Messages', 'red', f'<h2>Messages you sent on Slack</h2><p class="huge num">{n(s["total"])}</p>' + (f'<p class="sub">{round(100 * s["dm"] / s["total"])}% of them were direct messages.</p>' if s['dm'] else '') +
        f'<div class="nums">{dmn}<div><strong>{n(s["channel"])}</strong><span>in {s["channels"]} channels</span></div><div><strong>{s["days"]}</strong><span>days with a message</span></div><div><strong>{round(s["total"] / s["days"])}</strong><span>on an average day</span></div></div>')
    mo = s['months']; top = max(mo.values()); busy = max(mo, key=mo.get); two = sorted(sorted(s['hours'], key=lambda h: -s['hours'][h])[:2], key=int)
    if len(mo) > 1: add('Rhythm', '', head(f'You talked most in {date.fromisoformat(busy + "-01"):%B}', f'Your busiest hours start at {" and ".join(map(hour, two))}. You sent {s["weekend"]} messages at weekends.') +
        f'<div class="cols" style="grid-template-columns:repeat({len(mo)},minmax(0,1fr))">' + ''.join(f'<div><i style="height:{100 * v / top:.0f}%"><u>{n(v)}</u></i><span>{date.fromisoformat(k + "-01"):%b}</span></div>' for k, v in mo.items()) + '</div>' + (f"<p class=\"note\">{esc(story['rhythm_note'])}</p>" if story.get('rhythm_note') else ''))
    if s['emoji']:
        e, c = s['emoji'][0]
        add('Emoji', 'gold', f'<h2>Your top emoji</h2><div class="hero-e">{pic(e)}<div><p class="huge num">{n(c)}</p><p class="sub">times. In all, you used {s["emoji_kinds"]} different emoji {n(s["emoji_total"])} times.</p></div></div><ul class="emo">' + ''.join(f'<li>{pic(a)}<b>{n(b)}</b></li>' for a, b in s['emoji'][1:13]) + '</ul>')
    dp, rp = s['dm_people'], s['repliers']
    if dp or rp:
        lead = dp[0] if dp else None; most = max(dp, key=lambda x: x[2]) if dp else None; name = lead[0] if lead else rp[0][0]
        line = (f'You sent them direct messages on {lead[1]} days.' + ('' if most[0] == name else f' You sent the most messages to {esc(most[0])}: {n(most[2])}.')) if lead else f'They replied in {rp[0][1]} threads you started.'
        add('People', 'red', f'<h2>Who you talked to most</h2><p class="huge" style="--c:{max(9, len(name))}">{esc(name)}</p><p class="sub">{line}</p><div class="duo">' +
            ('<div><h3>Direct messages</h3>' + rank([(a, f'{d} days, {n(c)}') for a, d, c in dp[:5]]) + '</div>' if dp else '') + ('<div><h3>Replied to your channel posts</h3>' + rank([(a, f'{c} threads') for a, c in rp[:5]]) + '</div>' if rp else '') +
            '</div><p class="note">' + (f'You wrote one to one with {s["dm_people_n"]} people. ' if dp else '') + 'Only messages you sent are counted. Group conversations and bots are left out of the ranking.</p>')
    ch = s['channel_list']
    if ch: add('Channel', 'fir', f'<h2>Your most active channel</h2><p class="huge" style="--c:{max(9, len(ch[0][0]))}">{esc(ch[0][0])}</p><p class="sub">{n(ch[0][1])} messages on {ch[0][2]} days, {round(100 * ch[0][1] / s["channel"])}% of what you wrote in channels.</p>' + rank([(c[0], f'{c[1]} on {c[2]} days') for c in ch[1:6]], 2))
    # Topics come from channel names: the first pattern that matches wins.
    T = [[t['name'], re.compile(t['match'], re.I), 0, 0, 0] for t in story['topics']]; rest = 0
    for c in ch:
        t = next((t for t in T if t[1].search(c[0])), None)
        if t: t[2] += c[3]; t[3] += c[4]; t[4] += c[5]
        else: rest += c[4] + c[5]
    T = sorted((t for t in T if t[3] + t[4]), key=lambda t: -(t[3] + t[4]))[:7]
    if T:
        per = lambda t: (t[3] + t[4]) / t[2]; best = max((t for t in T if t[2] >= 10), key=per, default=None)
        add('Topic', '', head(f'{esc(T[0][0])} got the most response', 'Replies from other people, plus emoji reactions, on posts you started.') + bars([(t[0], t[3] + t[4], f'{t[3] + t[4]} ({t[3]} replies, {t[4]} reactions)') for t in T]) +
            '<p class="note">' + (f'Per post, {esc(best[0])} got more: {per(best):.1f} each, against {per(T[0]):.1f}. ' if best and best is not T[0] else '') + f'Topics come from channel names. Channels with mixed topics are left out ({rest} replies and reactions).</p>')
    r = s['replies']
    if min(r[k]['of'] for k in ('short_pic', 'short_plain', 'long_pic', 'long_plain')) >= 10:
        gap = pct(r['short_pic']) - pct(r['short_plain']); longest = s['by_length'][3]
        add('Pictures', '', head('Short questions with a picture got more answers' if gap >= 15 else 'A picture made little difference to short questions' if gap > -15 else 'Short questions got more answers without a picture', 'Share of your questions and requests that someone replied to.') +
            '<div class="duo">' + ''.join(f'<div><h3>{t}</h3>' + bars([('With a picture', pct(r[k + '_pic']), frac(r[k + '_pic'])), ('No picture', pct(r[k + '_plain']), frac(r[k + '_plain']))], 100) + '</div>' for t, k in (('40 words or fewer', 'short'), ('More than 40 words', 'long'))) +
            '</div><p class="note">' + (f'Questions over 100 words were answered {pct(longest[1])}% of the time' + (f', with a median first reply after {longest[2]} minutes' if longest[2] else '') + '. ' if longest[1]['of'] >= 20 else '') + f'"Picture" means an image or a video. This shows that they go together, not that the picture brought the answer.</p>')
    if s['channel'] and s['dm']: add('Two voices', '', head(esc(story.get('voices', 'How you sound in channels and in direct messages')), 'Share of messages that contain each one.') + table(['', 'Channels', 'Direct messages'], [(t['name'], f"{pct(t['channel'])}%", f"{pct(t['dm'])}%") for t in s['tone']] + [('Words in an average message', s['words']['channel_mean'], s['words']['dm_mean'])]))
    add('Personality', 'gold', f"<h2>Your communication type</h2><p class=\"huge\" style=\"--c:{max(12, len(story['type']))}\">{esc(story['type'])}</p><p class=\"sub\">{esc(story['type_line'])}</p><ul class=\"traits\">" + ''.join(f"<li><b>{esc(t['name'])}</b><span>{esc(t['text'])}</span></li>" for t in story['traits']) + '</ul><p class="note">For fun, from your own counts. It is not a personality test.</p>')
    add('Strengths', '', head('Worth keeping') + cards('strengths')); add('Room to grow', '', head('Small changes that would help') + cards('growth'))
    if story.get('rewrite'):
        w = story['rewrite']; add('Rewrite', '', head('One of your messages, rewritten', esc(w.get('why', ''))) + f"<div class=\"duo cmp\"><div><h3>Before</h3><p>{esc(w['before'])}</p></div><div><h3>After</h3>" + ''.join(f'<p>{esc(x)}</p>' for x in w['after']) + '</div></div>')
    if story.get('language'): add('Language', '', head(esc(story['language']['title']), 'Only what came back several times, or changed the meaning. One-off typos are left out.') + table(['You wrote', 'More natural', 'Note'], [tuple(bold(x[k]) for k in ('wrote', 'better', 'note')) for x in story['language']['rows']]))
    add('Goals', 'red', '<h2>Next year</h2><ul class="goals">' + ''.join(f"<li><p class=\"g\">{esc(g['from'])} <small>to</small> {esc(g['to'])}</p><h3>{esc(g['title'])}</h3><p>{esc(g['what'])}</p></li>" for g in story['goals']) + '</ul>' + (f"<p class=\"sub\">{esc(story['before_sending'])}</p>" if story.get('before_sending') else '') + '<p class="note">The first number is measured. The second is a suggestion, so change it.</p>')
    notes = [('What was counted', f"Messages you sent from {day(s['start'])} to {day(s['last'])} that Slack search could find. Deleted messages are missing, and messages you received are not counted."),
             ('Responses', f"Threads under {n(s['posts'])} channel posts you started. Threads other people started are not included." + (f" Reply rates leave out {s['flat_channels']} channels where people rarely answer in threads. With them, it is {pct(r['all_pic'])}% with a picture and {pct(r['all_plain'])}% without." if s['flat_channels'] else ''))]
    if s['dm']: notes.append(('Direct messages', 'Used for counts, dates, names and tone. Never quoted.' + (f" {s['cut_dms']} long ones were cut short by the search, so the average length is slightly low." if s['cut_dms'] else '')))
    else: notes.append(('Direct messages', 'Not read. The page covers channels only.'))
    add('How it was counted', '', head('How to read these numbers') + '<ul class="three">' + ''.join(f'<li><h3>{a}</h3><p>{b}</p></li>' for a, b in notes) + '</ul>')

    css, js = ((ROOT / 'assets' / f).read_text(encoding='utf-8') for f in ('page.css', 'page.js'))
    looks = ''.join(f'<label><input type="radio" name="look" value="{v}">{t}</label>' for v, t in (('xmas', 'Christmas'), ('ny', 'New Year'), ('dark', 'Dark mode')))
    p = out / 'index.html'; p.write_text(f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>Slack lookback</title><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Gabarito:wght@500;600;700&family=Figtree:wght@400;500;600&display=swap"><style>{css}</style></head><body>
<div id="deco" aria-hidden="true"><i></i><i></i><i></i></div><div id="bar"><nav id="segs" aria-label="Chapters"></nav><div class="ctl"><button type="button" class="btn" id="steps" hidden>Go step by step</button><fieldset class="looks" id="looks"><legend class="hide">Theme</legend>{looks}</fieldset></div></div>
<main>{"".join(S)}</main><div class="foot"><button type="button" class="btn" id="back">Back</button><p id="where"></p><button type="button" class="btn" id="whole">One page</button><button type="button" class="btn main" id="fwd">Next</button></div><div id="say" role="status"></div><script>{js}</script></body></html>''', encoding='utf-8'); p.chmod(0o600)
    names = [e for e, _ in s['emoji'][:13] if e not in E and not any((out / 'emoji' / f'{e}.{x}').exists() for x in ('png', 'gif', 'jpg'))]
    print(p, f'{len(S)} chapters.', 'Emoji shown by name, add pictures in emoji/: ' + ', '.join(names) if names else '')


if __name__ == '__main__':
    if len(sys.argv) != 2: sys.exit('usage: build.py OUT')
    main(Path(sys.argv[1]).expanduser())
