#!/usr/bin/env python3
"""Print one saved run: show.py <run folder> [chars per item]"""
import json
import sys
from pathlib import Path

run, width = Path(sys.argv[1]), int(sys.argv[2]) if len(sys.argv) > 2 else 400
for line in (run / "events.jsonl").read_text().splitlines():
    ev = json.loads(line)
    if ev.get("subtype") == "init":
        print(f"INIT {ev['model']} skills={len(ev.get('skills', []))} agents={len(ev.get('agents', []))}")
    msg = ev.get("message")
    if isinstance(msg, dict) and isinstance(msg.get("content"), list):
        for c in msg["content"]:
            if c["type"] == "text":
                print("SAYS", c["text"][:width * 3])
            elif c["type"] == "tool_use":
                print("CALL", c["name"], json.dumps(c["input"])[:width])
            elif c["type"] == "tool_result":
                print("  ->", "ERROR" if c.get("is_error") else "", str(c.get("content"))[:width])
