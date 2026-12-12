# QuickStatus.dev

Uptime monitoring and status pages from Claude Code. Claude watches websites, APIs, DNS, TCP ports, and Linux servers, publishes a status page, and opens incidents and maintenance through the QuickStatus.dev MCP server.

A website check is up when the HTTP status is below 500. An API check is up on 200 unless another code is set. DNS is up when the lookup succeeds. TCP is up when the connection succeeds, or when it fails if that was the expected outcome. A server check watches Linux machines from the inside with the [server agent](https://quickstatus.dev/docs/server-agent).

## Install

```
/plugin install quickstatus --marketplace QuickStatusHQ/skills
```

Claude Code asks for your API key when you enable the plugin and keeps it in its credential store. Create the key at https://quickstatus.dev/app/api-keys. The plugin contains no key. Setup guide: https://quickstatus.dev/docs/mcp/

## What it runs and sends

- MCP calls go to `https://api.quickstatus.dev/mcp` with your key in the `Authorization` header. Checks, status pages, incidents, and maintenance you create are stored in your QuickStatus.dev workspace.
- The skill tells Claude to call `usage` before it creates anything, and to email status page subscribers only when you ask.
- Server monitoring: when you ask Claude to watch a Linux machine and it has a root shell there, it asks first, then runs the install command that `create_check` returns. That command downloads `https://quickstatus.dev/agent/install.sh`, which fetches the agent release from GitHub and installs it as a root systemd service that reports to `https://api.quickstatus.dev`. Without a root shell, Claude gives you the command to run.

Privacy: https://quickstatus.dev/privacy/. Terms: https://quickstatus.dev/terms/. Support: https://github.com/QuickStatusHQ/skills/issues
