# Slack lookback

A skill that turns the messages you sent on Slack into a private page about how you communicate: how much you write and to whom, your top emoji, channels and topics, which posts get answers, your communication type, and a few habits to grow.

It is for your own reflection. It does not measure performance, and nobody should ask you for your page.

**This is an early version**, tested by one person on one workspace.

![An example page: 1,240 messages sent, with totals for direct messages, channels and days below](docs/messages.png)

![An example communication type, with four traits and the number behind each](docs/type.png)

*The pictures use made-up data.*

## How to use it

1. **Add the skill.** In Claude Code, type these two lines one at a time:

   ```
   /plugin marketplace add irudaa/work-lookback
   /plugin install slack-lookback@irudaa
   ```

   In the desktop app, run them in a terminal, starting with `claude plugin` instead of `/plugin`. For Codex and other agents, copy the `slack-lookback` folder of this repo into `~/.agents/skills/`.
2. **Connect Slack.** Claude Code works out of the box. Codex needs your own Slack app for now. See [connect-slack.md](connect-slack.md).
3. **Ask.** "Look back over my year on Slack" or "How do I come across on Slack?"
4. **Correct it.** Tell the agent what is wrong or missing, and it builds the page again.

You need Python 3.9 or newer, and nothing else to install.

## What happens to your messages

- The agent reads them through Slack's own server, so they pass through the AI model you use. It asks before including direct messages. On a work account, check that your company allows this.
- It only reads. It never sends, reacts or edits.
- The scripts run on your computer and send nothing. The page is a file, and loads its fonts from Google Fonts.
- Direct messages are used for counts, names and tone. They are never quoted.
- Your messages stay in `~/slack-lookback/`, and in your agent's session files. Delete them when you are done.
- It warns you if it finds what looks like a key or token in your messages, without showing it.

## Known limits

- Slack search leaves out deleted messages, and only messages you sent are counted.
- Reply rates cover threads under posts you started. They show what goes together, not causes.
- Tone, questions and dates are recognised in English only. Word counts don't work for languages without spaces, like Japanese.
- Collecting a year takes several hundred searches. A year with 8,000 messages took over 400 pages of search, plus one call for each post you started.
- Codex session files are read, but only tested with a made-up one.

## Test

```bash
python3 tests/test.py
```

## Tell me how it went

[Open an issue](https://github.com/irudaa/work-lookback/issues) if something was wrong, missing or uncomfortable. Issues are public, so leave out your page, your messages and any names.

## Licence

[MIT](LICENSE). A personal project, not made or endorsed by Slack, Anthropic or OpenAI.
