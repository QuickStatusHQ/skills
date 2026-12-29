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

NEVER_RUN = "never run it, even with a root shell"

PLUGIN_CONNECT = """## Connect

The plugin connects the QuickStatus.dev MCP server with the API key entered when the plugin was enabled. Call `usage` before creating a check or a page. Stop when a cap is reached. A 401 means the key is missing or revoked: ask the user to create a new key at https://quickstatus.dev/app/api-keys and enter it with `/plugin configure quickstatus@quickstatus.dev`. Do not create checks while verifying the connection.

"""


def build(text: str) -> str:
    if text.count(AGENT_SETUP) != 1:
        sys.exit(f"{SOURCE}: expected the agent setup line once")
    text = text.replace(AGENT_SETUP, PLUGIN_SETUP)
    pattern = re.compile(r"^## Install\n.*?^(?=## After it is connected\n)", re.M | re.S)
    if len(pattern.findall(text)) != 1:
        sys.exit(f"{SOURCE}: expected ## Install and ## Connect before ## After it is connected")
    text = pattern.sub(PLUGIN_CONNECT, text)
    # The directory also refuses a skill that runs shell text a server returns.
    for banned in ("SP_API_KEY", "wire-mcp", "Run it exactly as returned"):
        if banned in text:
            sys.exit(f"{SOURCE}: {banned} would reach the plugin copy")
    if NEVER_RUN not in text:
        sys.exit(f"{SOURCE}: the server steps must say install_command is {NEVER_RUN!r}")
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
