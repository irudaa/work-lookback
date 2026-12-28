# Work lookback

A skill for Claude Code and Claude chat that turns your own sessions into a private year in review: how your months went, what you finished, what didn't work, what is still open, and a prompt to pick each thing up again. Every item shows its evidence, and the page says what could mislead you.

**This is an early version.** Few people have tried it, so expect rough edges.

It is for your own reflection. It does not measure performance, and nobody should ask you for your page.

![An example screen: about 310 hours with Claude in very large type, with totals for days, messages, sessions and tokens below](docs/page.png)

![A word cloud in the shape of a Christmas tree, next to bars showing the kinds of prompts sent](docs/word-tree.png)

![The last screen in the New Year look: a picture to share with hours, work personality, top models and top skills](docs/new-year.png)

*All pictures use made-up data. A switch at the top right changes the page between Christmas, New Year and Dark mode.*

It opens as a story, one screen at a time, with optional music. You also get your top model, top skills, a work personality for fun, and a picture to share at the end. The picture has no projects or people on it, but it does show the names of your top skills, so read them first.

## Which one should you use?

| | Claude Code | Claude chat |
|---|---|---|
| Counts | Every session on your computer | Every chat in your data export |
| You need | Python 3.9 or newer | A data export, and code execution turned on |
| Tokens and screenshots | Yes | No |
| Work from the other one | Give it your chat export and it counts both | No |

If you use both, run it in Claude Code with your chat export.

## How to use it in Claude chat

1. **Get your export.** On claude.ai, go to Settings > Privacy > Export data. The link comes by email and expires after 24 hours. On Team and Enterprise plans, an owner has to allow this first.
2. **Add the skill.** Download `work-lookback.zip` from [Releases](https://github.com/irudaa/work-lookback/releases). On claude.ai, go to Customize > Skills > Add and upload it.
3. **Ask for your page.** Start a chat, upload your export, and say "Look back over my year". If chat won't take the zip, unzip it and upload `conversations.json`.
4. **Save the page.** Download it, because chat doesn't keep the working files.

## How to use it in Claude Code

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

You can also unzip `work-lookback.zip` from [Releases](https://github.com/irudaa/work-lookback/releases) into `~/.claude/skills/`.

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

- In Claude Code, the scripts read your session files on your computer and send nothing. In Claude chat, they run on the export you upload to that chat.
- Claude then reads a summary of those sessions to write the page, like anything else you show it in a session.
- The page is a private artifact on your Claude account. It names real projects, so read every line before you show it to anyone.
- Screenshots are off unless you ask for them, because they can show names, emails or customers.
- Your numbers and text are saved in `~/work-lookback/`. Delete that folder to remove them.

## Known limits

- Hours are estimated from the pauses between messages. Meetings, design tools and email are not counted.
- Claude Code covers one computer, as far back as it kept your sessions. A chat export leaves out deleted and incognito chats.
- The word cloud, the kinds of request and the work personality work in English only.
- "Top collaborator" counts comment threads you both wrote in. It can't see meetings or calls.
- Achievements and setbacks are Claude's reading. Correct them and ask it to rebuild.
- The format of chat exports is not documented. This was built from public descriptions and tested with a made-up export, not yet a real one.
- Tested on a Mac. Windows support is new and has not been tried on a real Windows computer.

## Tell me how it went

[Open an issue](https://github.com/irudaa/work-lookback/issues) if something was wrong, missing or uncomfortable, or if you got stuck. Issues are public, so leave out your page, your export and any names.

## Licence

[MIT](LICENSE). This is a personal project, not made or endorsed by Anthropic.
