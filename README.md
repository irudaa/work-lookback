# Work lookback

A Claude Code skill that turns your own sessions into a private year in review: how your months went, what you finished, what didn't work, what is still open, and a prompt to pick each thing up again. Every item shows its evidence, and the page says what could mislead you.

It is for your own reflection. It does not measure performance, and nobody should ask you for your page.

![The top of an example page: a calendar with a cross for every day worked, and totals for hours, days, messages, sessions and tokens](docs/page.png)

![A word cloud in the shape of a Christmas tree, next to bars showing the kinds of prompts sent](docs/word-tree.png)

*Both pictures use made-up data.*

## How to use it

You need [Claude Code](https://code.claude.com/docs) and Python 3.9 or newer.

### 1. Install

Type these two lines in Claude Code, one at a time:

```
/plugin marketplace add irudaa/work-lookback
/plugin install work-lookback@irudaa
```

If you use the desktop app, run them in a terminal instead:

```bash
claude plugin marketplace add irudaa/work-lookback
claude plugin install work-lookback@irudaa
```

While this repository is private, you need to be invited to it and signed in to GitHub on your computer. If you were sent a `work-lookback.skill` file instead, it is a zip file: unzip it into `~/.claude/skills/`.

### 2. Ask for your page

Start a new session in any folder and ask in your own words:

- "What did I do this year?"
- "Look back over my last quarter"
- "What did I leave unfinished?"

If you use Miro, Figma or GitHub, connect them first so Claude can check your work there. It reads them and changes nothing.

### 3. Correct it

Claude counts, reads, and builds a private page. Then it tells you what it could not see. You know what mattered and the record doesn't, so tell it what is wrong or missing and ask it to rebuild.

### 4. Pick something up again

Each unfinished item has a prompt you can copy into a new session to carry on where you stopped.

### 5. Come back

Claude Code deletes old sessions after a while. Run this every month or quarter so nothing is lost before your year in review.

## What happens to your data

- The scripts read your Claude Code session files on your computer and send nothing.
- Claude then reads a summary of those sessions to write the page, like anything else you show it in a session.
- The page is a private artifact on your Claude account. It names real projects, so read every line before you show it to anyone.
- Screenshots are off unless you ask for them, because they can show names, emails or customers.
- Your numbers and text are saved in `~/work-lookback/`. Delete that folder to remove them.

## Known limits

- Hours are estimated from the pauses between messages. Meetings, design tools and email are not counted.
- Only this computer is covered, and only as far back as Claude Code kept your sessions.
- The word cloud and kinds of request work in English only.
- Achievements and setbacks are Claude's reading. Correct them and ask it to rebuild.
- Tested on a Mac. Windows support is new and has not been tried on a real Windows computer.

## If you are trying the pilot

Please tell the person who sent you this:

1. What was wrong or missing on your page?
2. Did anything feel uncomfortable?
3. Where did you get stuck?
