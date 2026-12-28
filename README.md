# Work lookback

A Claude Code skill that turns your own sessions into a private year in review: how your months went, what you finished, what didn't work, what is still open, and a prompt to pick each thing up again. Every item shows its evidence, and the page says what could mislead you.

It is for your own reflection. It does not measure performance, and nobody should ask you for your page.

## Install

You need Claude Code and Python 3.9 or newer.

1. Unzip `work-lookback.skill` (it is a zip file) into `~/.claude/skills/`. You should end up with `~/.claude/skills/work-lookback/SKILL.md`.
2. Start a new Claude Code session in any folder.
3. Type `/work-lookback`, or ask "what did I do this year?"

Say so if you want only a month or a quarter. If you use Miro, Figma or GitHub, connect them first so Claude can check your work there. It reads them and changes nothing.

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
