"""Count the words and the kinds of request in someone's own messages. Used by collect.py."""
import re
from collections import Counter

# Request words, grouped so that "making" and "made" count as "make".
ASK = {"make": "makes making made", "build": "builds building built rebuild", "create": "creates creating created", "add": "adds adding added", "write": "writes writing wrote written rewrite",
       "draft": "drafted drafting", "draw": "drawing drew", "generate": "generated generating", "change": "changes changing changed", "update": "updates updating updated", "remove": "removes removing removed delete deleted",
       "replace": "replaced replacing", "move": "moved moving", "fix": "fixes fixing fixed", "check": "checks checking checked", "compare": "compared comparing", "review": "reviewed reviewing", "audit": "audited", "test": "tests testing tested",
       "show": "shows showing showed", "explain": "explained", "find": "finding found", "read": "reading", "try": "trying tried", "apply": "applied applying", "align": "aligned aligning", "match": "matching matched matches",
       "use": "using uses used", "keep": "keeping kept", "push": "pushed pushing", "commit": "commits committed", "publish": "publishing published republish", "merge": "merged merging", "share": "sharing shared", "sync": "syncing synced",
       "follow": "following follows", "open": "opened opening", "copy": "copied copying", "reuse": "reused", "run": "running ran", "think": "thinking", "help": "helping helps", "continue": "continued resume"}
FORM = {f: k for k, v in ASK.items() for f in [k, *v.split()]}
STOP = set("""the and you for this that with from have has had not but are was were will would should could can may might must shall its it's is be been being do does did done doing don't doesn't didn't isn't aren't
wasn't won't can't cannot shouldn't wouldn't couldn't let let's lets i'm i'll i'd i've you're you'll you've we're we'll we've they're that's there's what's he she they them their theirs his her our ours your yours my mine me us
who whom whose which what when where why how here there then than thus so if or as at by in on of to up out off over under into onto about above below between through during before after again further once also just only even
still already too very much many more most less least few some any all both each every either neither other another such same own no nor yes yeah yep ok okay please thanks thank hey hello oh ah um uh hmm cool awesome great good
better best nice well sure right now like want wanna need needs needed gonna get gets getting got give gives given put puts take takes go goes going gone come comes see seen look looks looking seem seems say says said tell ask
asked know feel feels maybe idk etc way ways thing things something anything everything someone one ones two three first second last next previous new old based instead rather while because since until though however actually really
bit lot kind sort part around back down inside without within per via else back ahead possible correct wrong true false different missing current whole full real big small able easy hard long short left main normal ready
i'd im dont doesnt didnt cant btw also made it'd it'll these those time day today set start work working works worked currently directly always never doing example question point case side top bottom""".split())
KINDS = [  # a message can be of several kinds
    ("Say yes and carry on", r"^(yes+|yep|yeah|ok(ay)?|sure|go ahead|continue|resume|do it|let'?s (do|go|try)|sounds good|perfect|awesome|cool)\b"),
    ("Change something", r"\b(chang|updat|remov|delet|replac|mov(e|ing)|renam|increas|decreas|reduc|align|switch|adjust|redesign|re-?arrang)"),
    ("Make something new", r"\b(make|making|creat|build|add|generat|draw|draft|write|prototype this)\b|\b(creat|generat)\w+"),
    ("Ask what Claude thinks", r"\b(do you think|what do you|should (i|we|it)|recommend|advice|opinion|suggest|which (one|is|option)|is it (better|possible|ok)|better to|honest)"),
    ("Report a problem", r"\b(fix\w*|error|broken|bug|fail\w*|missing|wrong|not working|(doesn|isn|didn|don|can)'?t (work|see|show|load|find|match)|cannot)\b"),
    ("Check or compare", r"\b(double.?check|check|review|compar\w+|audit|verify|qa|test)\b"),
    ("Save, publish or share", r"\b(commit|push|publish\w*|merg\w+|pull request|pr|deploy\w*|shar(e|ing))\b"),
    ("Ask how or why", r"\b(how (do|can|to|does|should|did|come)|why|what('s| is| are| does)|where)\b"),
]


def count(messages, top=70):
    """{'words': [[word, messages, is_request]], 'kinds': [[name, messages]], 'counted': n}. Each message counts a word once."""
    single, pair, texts = Counter(), Counter(), [m.lower().replace("’", "'") for m in messages if m]
    # shortcut: English only, add a stop list per language when a large share of someone's messages needs it.
    for t in texts:
        t = re.sub(r"https?://\S+|\S+@\S+|@?\"[^\"]*/[^\"]*\"|(?<!\w)[~/][\w./-]{3,}|\S+\.(?:png|svg|md|html|jpg|tsx?|vue|json)\b|\[image[^\]]*\]|\[redacted\]", " | ", t)
        row = [w if w == "|" else w.strip("'-") for w in re.findall(r"[a-z][a-z'-]+|[^\sa-z]", t)]
        single.update({w for w in row if len(w) > 2 or w in ("ui", "ux", "ai", "qa")})
        pair.update({(a, b) for a, b in zip(row, row[1:]) if len(a) > 2 and len(b) > 2 and a not in STOP and b not in STOP and a not in FORM and b not in FORM})
    out, asks = Counter(), Counter()
    base = lambda w: w[:-1] if w.endswith("s") and w[:-1] in single else w
    pairs = Counter()
    for (a, b), n in pair.items():
        pairs[(a, base(b))] += n
    for (a, b), n in pairs.items():  # "design system" reads better than the two words apart
        if n >= 8 and n >= .45 * min(single[a], single[b] + single[b + "s"]):
            out[f"{a} {b}" + ("s" if single[b + "s"] > single[b] else "")] = n
    inside = {base(w) for p in out for w in p.split() if out[p] >= .6 * (single[base(w)] + single[base(w) + "s"])}
    for w, n in single.items():
        if w in FORM:
            asks[FORM[w]] += n
        elif w not in STOP and base(w) not in STOP and base(w) not in inside:
            out[base(w)] += n
    # Half requests at most, so the subjects of the work stay visible.
    best = [[w, n, True] for w, n in asks.most_common(top // 3)] + [[w, n, False] for w, n in out.most_common(top - top // 3)]
    return {"words": sorted(best, key=lambda x: -x[1]), "counted": len(texts),
            "kinds": sorted(([k, sum(bool(re.search(r, t)) for t in texts)] for k, r in KINDS), key=lambda x: -x[1])}


def selftest():
    r = count(["Yes, make the icon library"] * 9 + ["making icons at https://x.com/icon a@b.co"])
    w = {k: (n, a) for k, n, a in r["words"]}
    assert w["make"] == (10, True) and w["icon library"] == (9, False) and "yes" not in w and "com" not in w, w
    assert dict(r["kinds"])["Say yes and carry on"] == 9
