"""Command notifier: run a shell command for each card, details via env.

Why: some channels are too slow to be reached through an agent (Orca's
webhook→agent path took 2.5 minutes to create a todo, owner asked for
seconds). A command notifier lets hookboard push straight into that channel
while the agent is still waking up.

Config::

    "notifiers": {
      "orca-item": {"type": "command", "command": "/path/to/hook.sh", "timeout": 25}
    }

The command gets HUB_NOTICE_* in its environment; exit 0 means delivered.
It must be idempotent: a failed send is retried once.
"""

from __future__ import annotations

import json
import os
import subprocess

from .base import outbox_enabled, write_outbox


class CommandNotifier:
    name = "command"

    def __init__(self, entry: dict | None = None, outbox_dir: str = "data/outbox"):
        entry = entry or {}
        self.command = (entry.get("command") or "").strip()
        self.timeout = float(entry.get("timeout", 25))
        self.dry_run = outbox_enabled(entry)
        self.outbox_dir = outbox_dir
        self.context: dict = {}  # set by the engine: task_id / stage / …

    def notify(self, title: str, body_md: str, links: list[tuple[str, str]]) -> dict:
        return self._run("notify", title, body_md, links, "", [])

    def ask(self, title: str, body_md: str, url: str, options: list[str]) -> dict:
        return self._run("ask", title, body_md, [("去处理", url)], url, options)

    def _env(self, mode, title, body_md, links, url, options) -> dict:
        env = dict(os.environ)
        env.update(
            {
                "HUB_NOTICE_MODE": mode,
                "HUB_NOTICE_TITLE": title,
                "HUB_NOTICE_BODY": body_md,
                "HUB_NOTICE_URL": url,
                "HUB_NOTICE_OPTIONS": "\n".join(options or []),
                "HUB_NOTICE_LINKS": json.dumps(links, ensure_ascii=False),
                "HUB_NOTICE_TASK_ID": str(self.context.get("task_id") or ""),
                "HUB_NOTICE_STAGE": str(self.context.get("stage") or ""),
                "HUB_NOTICE_KIND": str(self.context.get("notice_kind") or ""),
                "HUB_NOTICE_SOURCE": str(self.context.get("source") or ""),
                "HUB_NOTICE_EXTERNAL_ID": str(self.context.get("external_id") or ""),
                "HUB_NOTICE_TASK_TITLE": str(self.context.get("task_title") or ""),
                "HUB_NOTICE_QUESTION": str(self.context.get("question") or ""),
            }
        )
        return env

    def _run(self, mode, title, body_md, links, url, options) -> dict:
        env = self._env(mode, title, body_md, links, url, options)
        if self.dry_run:
            path = write_outbox(
                self.outbox_dir,
                "command",
                {k: v for k, v in env.items() if k.startswith("HUB_NOTICE_")},
            )
            return {"ok": True, "detail": f"outbox:{path}"}
        if not self.command:
            return {"ok": False, "detail": "no command configured"}
        try:
            proc = subprocess.run(
                ["sh", "-c", self.command],
                env=env,
                capture_output=True,
                text=True,
                timeout=self.timeout,
            )
        except Exception as exc:
            return {"ok": False, "detail": f"{type(exc).__name__}: {exc}"}
        out = (proc.stdout or "").strip() or (proc.stderr or "").strip()
        return {
            "ok": proc.returncode == 0,
            "detail": (out[-500:] if out else f"exit {proc.returncode}"),
        }


def register(entry: dict | None = None, outbox_dir: str = "data/outbox") -> CommandNotifier:
    return CommandNotifier(entry, outbox_dir)
