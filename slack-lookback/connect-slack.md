# Connect Slack to your agent

This skill needs Slack's own MCP server, `https://mcp.slack.com/mcp`. It signs in as you and sees only what you can see. Your workspace admin may have to approve it first.

Slack's server only accepts apps that are registered with Slack, so the steps depend on your agent. Checked against each product's documentation in December 2026.

| Agent | Works out of the box? | How |
|---|---|---|
| Claude Code | Yes | `claude plugin install slack`, then sign in with `/mcp` |
| Claude desktop app, Code tab | Yes | Customize > Connectors > + > Slack |
| Cursor | Slack connects, but saving results is not tested | Cursor Settings > MCP, see below |
| OpenAI Codex | Not yet | Needs your own Slack app, see below |
| Antigravity, Copilot, others | Not listed by Slack | Same idea as Codex, if the tool lets you set an OAuth client ID. Not tested |

If you can't connect Slack in your agent, fetch the messages in Claude Code and do the rest wherever you like. Steps 4 to 7 of the skill only need the folder.

## Cursor

```json
{"mcpServers": {"slack": {"url": "https://mcp.slack.com/mcp", "auth": {"CLIENT_ID": "3660753192626.8903469228982"}}}}
```

This is the ID that Slack publishes for Cursor. Click Connect and sign in.

## OpenAI Codex

Slack says its server is not available in Codex yet. Codex can still use it through a Slack app that belongs to your workspace. **I have not been able to test this path.** It also takes permission to create apps in your workspace, so ask your admin before you start.

1. Create an app at [api.slack.com/apps](https://api.slack.com/apps) in your workspace. Keep it internal: Slack refuses unlisted apps that are shared outside.
2. In the app's settings, under Agents, turn on **Slack Model Context Protocol (MCP) Server**.
3. Under OAuth & Permissions, add these **user token** scopes, and nothing that can write: `search:read.public`, `search:read.private`, `search:read.users`, `users:read`, `channels:history`, `groups:history`. For direct messages, add `search:read.im`, `search:read.mpim`, `im:history`, `mpim:history`.
4. Add the redirect URL that Codex shows when you sign in, and install the app.
5. Put this in `~/.codex/config.toml`. The last line leaves out every tool that writes:

```toml
[mcp_servers.slack]
url = "https://mcp.slack.com/mcp"
enabled_tools = ["slack_search_public", "slack_search_public_and_private", "slack_read_thread", "slack_read_user_profile"]

[mcp_servers.slack.oauth]
client_id = "YOUR_CLIENT_ID"
client_secret = "YOUR_CLIENT_SECRET"
```

6. Run `codex mcp login slack`.

Type the client secret into the file yourself. Never paste it into a chat, and never commit that file.

Sources: [Slack MCP server](https://docs.slack.dev/ai/slack-mcp-server/), [Slack for Claude](https://docs.slack.dev/ai/slack-mcp-server/connect-to-claude), [Slack for Cursor](https://docs.slack.dev/ai/slack-mcp-server/connect-to-cursor), [Slack plugin for other agents](https://docs.slack.dev/ai/slack-skills-plugin), [MCP in Codex](https://developers.openai.com/codex/mcp).
