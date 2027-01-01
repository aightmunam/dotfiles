#!/usr/bin/env python3
"""UserPromptSubmit and PostToolUse hook: report the real context size at 150k+.

Reads the token count of the last main-session API call from the transcript.
In a T3 Code thread it tells the model to renew the thread, also during a long turn.
Elsewhere it tells the user through `systemMessage`, on a prompt only.
It fires once per 25k band, and a compaction resets the count.
Any error exits 0 with no output.
"""
import contextlib
import json
import os
import sys
import tempfile
from pathlib import Path

USER_AT, BAND = 150_000, 25_000
# The small tail keeps the cost low, because the hook runs after each tool call.
TAIL_BYTES = (256 * 1024, 4 * 1024 * 1024)


def context_tokens(path):
    for size in TAIL_BYTES:
        tokens = tail_tokens(path, size)
        if tokens is not None:
            return tokens
    return 0


def tail_tokens(path, size):
    with open(path, "rb") as f:
        f.seek(0, os.SEEK_END)
        f.seek(max(0, f.tell() - size))
        lines = f.read().decode("utf-8", "ignore").splitlines()
    for line in reversed(lines):
        try:
            d = json.loads(line)
        except ValueError:
            continue
        if d.get("type") == "system" and d.get("subtype") == "compact_boundary":
            return 0
        msg = d.get("message") or {}
        u = msg.get("usage") if isinstance(msg, dict) else None
        if not u or d.get("isSidechain") or msg.get("model") == "<synthetic>":
            continue
        return (u.get("input_tokens", 0) + u.get("cache_creation_input_tokens", 0)
                + u.get("cache_read_input_tokens", 0))
    return None


def main():
    data = json.load(sys.stdin)
    event = data.get("hook_event_name", "UserPromptSubmit")
    in_t3 = bool(os.environ.get("T3CODE_THREAD_ID"))
    if data.get("agent_id") or (event != "UserPromptSubmit" and not in_t3):
        return
    tokens = context_tokens(data["transcript_path"])
    state = Path(tempfile.gettempdir()) / "claude-context-reminder" / str(data.get("session_id", "x"))
    band = tokens // BAND
    last = int(state.read_text()) if state.exists() else -1
    if tokens < USER_AT or band <= last:
        if band < last:
            state.write_text(str(band))
        return
    state.parent.mkdir(parents=True, exist_ok=True)
    state.write_text(str(band))
    k = f"{tokens // 1000}k"
    if in_t3:
        print(json.dumps({"hookSpecificOutput": {"hookEventName": event, "additionalContext": (
            f"Context is {k} tokens, past the ~150k smart zone. Finish the current phase. "
            "Then move the remaining work to a fresh T3 thread, as "
            "~/.agents/skills/handoff/renew.md says. If a phase just ended, do it now.")}}))
        return
    out = {"systemMessage": (f"Context is {k} tokens, past the ~150k smart zone. At the next "
                             "phase boundary, you can use /clear, a handoff or /compact.")}
    print(json.dumps(out))


if __name__ == "__main__":
    # A reminder must not fail the session.
    with contextlib.suppress(Exception):
        main()
