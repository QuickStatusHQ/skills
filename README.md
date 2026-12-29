# QuickStatus.dev

Uptime monitoring and status pages from your coding agent. Your agent watches websites, APIs, DNS, TCP ports, and Linux servers, publishes a status page, and opens incidents and maintenance through the QuickStatus.dev MCP server.

A website check is up when the HTTP status is below 500. An API check is up on 200 unless another code is set. DNS is up when the lookup succeeds. TCP is up when the connection succeeds, or when it fails if that was the expected outcome. A server check watches Linux machines from the inside with the [server agent](https://quickstatus.dev/docs/server-agent): the agent creates the check, sends you to its page for the install command, and finishes when the first report arrives. You run the command; the agent never does. The same workspace publishes a status page, opens incidents, and schedules maintenance. [QuickStatus.dev](https://quickstatus.dev).

The server is `https://api.quickstatus.dev/mcp`. It uses a workspace API key (`SP_API_KEY`), not OAuth. Create the key at https://quickstatus.dev/app/api-keys. Setup steps: https://quickstatus.dev/docs/mcp.

## Install the skill

```bash
npx skills add QuickStatusHQ/skills --skill uptime-status-page -a claude-code -a codex -g -y
```

Set the key in your own terminal with `export SP_API_KEY=sp_…`, and do not paste it into the chat. Then wire MCP (reads `SP_API_KEY` from the environment when tools run):

```bash
bash ~/.agents/skills/uptime-status-page/scripts/wire-mcp.sh codex
```

Use `cursor`, `claude`, or `all` instead of `codex`. Catalog: https://www.skills.sh/quickstatushq/skills/uptime-status-page

## Claude plugin

The Claude Code plugin lives in [`claude/`](claude/README.md), which is the folder submitted to the Claude plugin directory.

```
/plugin install quickstatus --marketplace QuickStatusHQ/skills
```

Its skill is generated from `skills/uptime-status-page/SKILL.md` without the `SP_API_KEY` and `wire-mcp.sh` steps, because the plugin asks for the key itself. Edit the main skill, then run `python3 scripts/build-claude-plugin.py`. CI fails when the copy is stale.

## Cursor Marketplace

This repo is also a Cursor plugin. After you install it, set `SP_API_KEY` under Plugins → Configure. The plugin does not contain a key.

Local load, before the marketplace listing is approved:

```bash
mkdir -p ~/.cursor/plugins/local
ln -s "$(pwd)" ~/.cursor/plugins/local/quickstatus
```

Reload Cursor and confirm the skill and MCP server under Customize.
