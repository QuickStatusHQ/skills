#!/usr/bin/env python3
"""Write claude/skills/uptime-status-page/SKILL.md from skills/uptime-status-page/SKILL.md.

The Claude directory refuses a plugin whose text reads a key from the user's machine,
so the plugin copy drops the SP_API_KEY and wire-mcp.sh steps; the plugin's userConfig
supplies the key. Run with --check in CI to fail when the copy is stale.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "skills" / "uptime-status-page" / "SKILL.md"
TARGET = ROOT / "claude" / "skills" / "uptime-status-page" / "SKILL.md"

AGENT_SETUP = (
    "Setup for an agent: https://quickstatus.dev/agent-setup/prompt.md. "
    "Human guide: https://quickstatus.dev/docs/mcp."
)
PLUGIN_SETUP = "Human guide: https://quickstatus.dev/docs/mcp."

PLUGIN_CONNECT = """## Connect

The plugin connects the QuickStatus.dev MCP server with the API key entered when the plugin was enabled. Call `usage` before creating a check or a page. Stop when a cap is reached. A 401 means the key is missing or revoked: ask the user to create a new key at https://quickstatus.dev/app/api-keys and enter it with `/plugin configure quickstatus@quickstatus.dev`. Do not create checks while verifying the connection.

"""

# The directory refuses a skill that runs shell text a server returns, or a set-up step that
# fetches unpinned code, so the plugin copy hands install_command to the user instead.
PLUGIN_SERVER_INSTALL = """3. The result has `install_command`, shown only this once. It contains the enrollment token: never write it to a file, a commit, or a config, and do not repeat it after you have handed it over.
4. Give the user the install command once and tell them to run it as root on each Linux server. Never run it yourself, even with a root shell. To alert when a process stops, tell the user to add `--processes "nginx postgres"` with the process names. Install guide, including autoscaling groups, Terraform, and Kubernetes: https://quickstatus.dev/docs/server-agent.
5. If the user reports the installer's exit code: 0 means it is reporting. 4 means the token was rejected: the user gets a new one with New install command on the check page. Do not create a second check. 7 means the check is at its plan's server limit.
6. Setup is done only when the first report is in. Call `get_check_results` with `view: "servers"` and look for a machine with `state: "active"`. It usually appears within a minute of the install. If nothing shows after 2 minutes, ask the user to run `quickstatus-agent status` on the server and to check that it can reach `https://api.quickstatus.dev` over HTTPS.
"""


def build(text: str) -> str:
    if text.count(AGENT_SETUP) != 1:
        sys.exit(f"{SOURCE}: expected the agent setup line once")
    text = text.replace(AGENT_SETUP, PLUGIN_SETUP)
    pattern = re.compile(r"^## Install\n.*?^(?=## After it is connected\n)", re.M | re.S)
    if len(pattern.findall(text)) != 1:
        sys.exit(f"{SOURCE}: expected ## Install and ## Connect before ## After it is connected")
    text = pattern.sub(PLUGIN_CONNECT, text)
    servers = re.compile(r"^3\. The result has `install_command`.*?^(?=7\. Tell the user)", re.M | re.S)
    if len(servers.findall(text)) != 1:
        sys.exit(f"{SOURCE}: expected server steps 3 to 6 before step 7")
    text = servers.sub(PLUGIN_SERVER_INSTALL, text)
    for banned in ("SP_API_KEY", "wire-mcp", "Run it exactly as returned"):
        if banned in text:
            sys.exit(f"{SOURCE}: {banned} would reach the plugin copy")
    return text


def main() -> None:
    expected = build(SOURCE.read_text(encoding="utf-8"))
    if "--check" in sys.argv[1:]:
        current = TARGET.read_text(encoding="utf-8") if TARGET.exists() else ""
        if current != expected:
            sys.exit(f"{TARGET.relative_to(ROOT)} is stale: run python3 scripts/build-claude-plugin.py")
        return
    TARGET.parent.mkdir(parents=True, exist_ok=True)
    TARGET.write_text(expected, encoding="utf-8")


if __name__ == "__main__":
    main()
