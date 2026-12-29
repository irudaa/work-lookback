# Work lookback

A skill for Claude Code, Claude chat and OpenAI Codex that turns your own sessions into a private year in review: how your months went, what you finished, what didn't work, what is still open, and a prompt to pick each thing up again. Every item shows its evidence, and the page says what could mislead you.

**This is an early version.** Few people have tried it, so expect rough edges.

It is for your own reflection. It does not measure performance, and nobody should ask you for your page.

![An example screen: about 310 hours with Claude in very large type, with totals for days, messages, sessions and tokens below](docs/page.png)

![A word cloud in the shape of a Christmas tree, next to bars showing the kinds of prompts sent](docs/word-tree.png)

![The last screen in the New Year look: a picture to share with hours, work personality, top models and top skills](docs/new-year.png)

*All pictures use made-up data. A switch at the top right changes the page between Christmas, New Year and Dark mode.*

It opens as a story, one screen at a time, with optional music. You also get your top model, top skills, a work personality for fun, and a picture to share at the end. The picture has no projects or people on it, but it does show the names of your top skills, so read them first.

## Also here: Slack lookback

A second skill, installed on its own. It turns the messages you sent on Slack into a private page about how you communicate: who you talk to, what gets answers, and a few habits to grow. It needs Slack connected to your AI tool, which works in Claude Code today and takes more setup in Codex. [Read more and install it](slack-lookback/README.md).

## Which one should you use?

| | Claude Code | Claude chat |
|---|---|---|
| Counts | Every session on your computer | Every chat in your data export |
| You need | Python 3.9 or newer | A data export, and code execution turned on |
| Tokens and screenshots | Yes | No |
| Work from the other one | Give it your chat export and it counts both | No |

If you use both, run it in Claude Code with your chat export. For Codex, see [below](#how-to-use-it-in-codex). For Antigravity, Copilot and others, see [other tools](#how-to-use-it-in-antigravity-and-other-tools).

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

## How to use it in Codex

1. **Add the skill.** Download `work-lookback.zip` from [Releases](https://github.com/irudaa/work-lookback/releases) and unzip it into `~/.agents/skills/`.
2. **Ask for your page.** Start Codex and type `$work-lookback`, then "Look back over my year". It counts your Codex sessions, and your Claude Code sessions if you have any.
3. **Open the page.** It is a file on your computer that opens in your browser. "Save my reflection" saves a file too.

There are no screenshots for Codex sessions. If you mostly use Claude Code, ask it to "include my Codex sessions" instead.

## How to use it in Antigravity and other tools

Skills are an open format, so other AI tools can run this one too. **It counts your Claude Code and Codex sessions only.** It can't read the history of the tool you run it from, so if you never used Claude Code or Codex, there is nothing to count yet.

1. **Add the skill.** Download `work-lookback.zip` from [Releases](https://github.com/irudaa/work-lookback/releases) and unzip it into `~/.agents/skills/`. All the tools below read that folder.
2. **Ask for your page.**

| Tool | What to type |
|---|---|
| [Google Antigravity](https://antigravity.google/docs/skills) | `/work-lookback`, then "Look back over my year" |
| [GitHub Copilot CLI](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/add-skills) | `/work-lookback`, then "Look back over my year" |
| [OpenCode](https://opencode.ai/docs/skills/) | `@work-lookback`, then "Look back over my year" |
| [Gemini CLI](https://geminicli.com/docs/cli/skills/) | "Use the work-lookback skill to look back over my year" |

3. **Open the page.** It is a file on your computer, like in Codex.

These steps come from each tool's own documentation. I have not tried the skill in them yet, so [tell me](https://github.com/irudaa/work-lookback/issues) if one doesn't work. For another tool, check whether it reads skills from `~/.agents/skills/`.

## What happens to your data

- In Claude Code, Codex and other tools, the scripts read your session files on your computer and send nothing. In Claude chat, they run on the export you upload to that chat.
- The AI you run it in then reads a summary of those sessions to write the page, like anything else you show it in a session.
- The page is a private artifact on your Claude account, or a file on your computer in Codex and other tools. It names real projects, so read every line before you show it to anyone.
- Screenshots are off unless you ask for them, because they can show names, emails or customers.
- Your numbers and text are saved in `~/work-lookback/`. Delete that folder to remove them.

## Known limits

- Hours are estimated from the pauses between messages. Meetings, design tools and email are not counted.
- Claude Code covers one computer, as far back as it kept your sessions. A chat export leaves out deleted and incognito chats.
- The word cloud, the kinds of request and the work personality work in English only.
- "Top collaborator" counts threads you both wrote in: comments on your shared Claude artifacts first, then Figma, Miro, GitHub, or Slack if you ask, with a tab for each. It can't see who an artifact was shared with, only who commented. Without any of these, the screen is left out. It can't see meetings or calls.
- Achievements and setbacks are Claude's reading. Correct them and ask it to rebuild.
- Codex support is new. The counting was tested on real Codex sessions, but the whole skill has not been run inside Codex yet. Runs started by a script or another app are left out, so work you did through another app is missing.
- The format of chat exports is not documented. This was built from public descriptions and tested with a made-up export, not yet a real one.
- Tested on a Mac. Windows support is new and has not been tried on a real Windows computer.

## Tell me how it went

[Open an issue](https://github.com/irudaa/work-lookback/issues) if something was wrong, missing or uncomfortable, or if you got stuck. Issues are public, so leave out your page, your export and any names.

## Licence

[MIT](LICENSE). This is a personal project, not made or endorsed by Anthropic.
