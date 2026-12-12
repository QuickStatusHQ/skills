# QuickStatus.dev

Uptime monitoring and status pages from your coding agent. Your agent watches websites, APIs, DNS, TCP ports, and Linux servers, publishes a status page, and opens incidents and maintenance through the QuickStatus.dev MCP server.

A website check is up when the HTTP status is below 500. An API check is up on 200 unless another code is set. DNS is up when the lookup succeeds. TCP is up when the connection succeeds, or when it fails if that was the expected outcome. A server check watches Linux machines from the inside with the [server agent](https://quickstatus.dev/docs/server-agent): the agent creates the check, runs the install command when it has a root shell (after asking), and finishes when the first report arrives. The same workspace publishes a status page, opens incidents, and schedules maintenance. [QuickStatus.dev](https://quickstatus.dev).

The server is `https://api.quickstatus.dev/mcp`. It uses a workspace API key (`SP_API_KEY`), not OAuth. Create the key at https://quickstatus.dev/app/api-keys. Setup steps: https://quickstatus.dev/docs/mcp.

## Install the skill

```bash
npx skills add QuickStatusHQ/skills --skill uptime-status-page -a claude-code -a codex -g -y
```

Then wire MCP (reads `SP_API_KEY` from the environment when tools run):

```bash
bash ~/.agents/skills/uptime-status-page/scripts/wire-mcp.sh codex
```

Use `cursor`, `claude`, or `all` instead of `codex`. Catalog: https://www.skills.sh/quickstatushq/skills/uptime-status-page

## Claude plugin

This repo is also a Claude Code plugin with the `uptime-status-page` skill and the QuickStatus.dev MCP server.

```
/plugin install quickstatus --marketplace QuickStatusHQ/skills
```

Claude Code asks for your API key when you enable the plugin and keeps it in its credential store. The plugin contains no key.

What it runs and sends:

- MCP calls go to `https://api.quickstatus.dev/mcp` with your key in the `Authorization` header. Checks, status pages, incidents, and maintenance you create are stored in your QuickStatus.dev workspace.
- The skill tells Claude to call `usage` before it creates anything, and to email status page subscribers only when you ask.
- Server monitoring: when you ask Claude to watch a Linux machine and it has a root shell there, it asks first, then runs the install command that `create_check` returns. That command downloads `https://quickstatus.dev/agent/install.sh`, which fetches the agent release from GitHub and installs it as a root systemd service that reports to `https://api.quickstatus.dev`. Without a root shell, Claude gives you the command to run.
- `scripts/wire-mcp.sh` is for installs without the plugin. It edits `~/.codex/config.toml` or `~/.cursor/mcp.json`, or runs `claude mcp add`. The plugin never runs it.

Local load from a clone: `claude --plugin-dir .`

## Cursor Marketplace

This repo is also a Cursor plugin. After you install it, set `SP_API_KEY` under Plugins → Configure. The plugin does not contain a key.

Local load, before the marketplace listing is approved:

```bash
mkdir -p ~/.cursor/plugins/local
ln -s "$(pwd)" ~/.cursor/plugins/local/quickstatus
```

Reload Cursor and confirm the skill and MCP server under Customize.
