#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SSE log parser
- Input: raw SSE stream saved from Postman/curl/etc.
- Output:
  * --to-text : concatenated text of all `data:` payloads in order
  * --to-json : JSON array of events: [{"event": "...", "data": "...", "id": "..."}]
Usage examples:
  python sse_parse.py --to-text sse.log
  python sse_parse.py --to-json sse.log > out.json
  cat sse.log | python sse_parse.py --to-text
"""

import sys
import argparse
import json
from typing import List, Dict, Optional

def parse_sse_lines(lines: List[str]) -> List[Dict[str, str]]:
    """
    Parse SSE lines into a list of events.
    Each event is separated by a blank line.
    Fields per event: event, data (multi-line), id, retry
    """
    events = []
    current_event: Dict[str, Optional[List[str]]] = {"event": None, "data": [], "id": None, "retry": None}

    def commit_event():
        # Only commit if there is any content
        if (current_event["event"] is not None) or current_event["data"] or (current_event["id"] is not None):
            events.append({
                "event": current_event["event"] if current_event["event"] is not None else "",
                "data": "\n".join(current_event["data"]) if current_event["data"] else "",
                "id": current_event["id"] if current_event["id"] is not None else "",
                "retry": current_event["retry"] if current_event["retry"] is not None else "",
            })

    for raw in lines:
        line = raw.rstrip("\n")
        if line == "":
            # End of event
            commit_event()
            current_event = {"event": None, "data": [], "id": None, "retry": None}
            continue

        # Comments (lines starting with ":") are ignored per spec
        if line.startswith(":"):
            continue

        # Field parsing: "field: value" or "field:"
        if ":" in line:
            field, value = line.split(":", 1)
            if value.startswith(" "):
                value = value[1:]
        else:
            field, value = line, ""

        field = field.strip().lower()

        if field == "event":
            current_event["event"] = value
        elif field == "data":
            current_event["data"].append(value)
        elif field == "id":
            current_event["id"] = value
        elif field == "retry":
            current_event["retry"] = value
        else:
            pass

    # Commit last event if file doesn't end with a blank line
    commit_event()
    return events

def to_text(events: List[Dict[str, str]], joiner: str = "") -> str:
    """Concatenate all event.data in order."""
    parts = []
    for e in events:
        if e.get("data"):
            parts.append(e["data"])
    return joiner.join(parts)

def main():
    parser = argparse.ArgumentParser(description="Parse SSE log to text or JSON.")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--to-text", action="store_true", help="Output concatenated text payload")
    group.add_argument("--to-json", action="store_true", help="Output JSON array of events")
    parser.add_argument("file", nargs="?", help="Path to SSE log file (reads stdin if omitted)")
    parser.add_argument("--joiner", default="", help="Joiner for --to-text (default: empty)")
    parser.add_argument("--filter-event", action="append", default=None,
                        help="Only include events with this name (can be given multiple times).")
    args = parser.parse_args()

    # Read from file or stdin
    if args.file:
        with open(args.file, "r", encoding="utf-8", errors="replace") as f:
            lines = f.readlines()
    else:
        lines = sys.stdin.read().splitlines(True)

    events = parse_sse_lines(lines)

    # Optional event filter
    if args.filter_event:
        allowed = set(args.filter_event)
        events = [e for e in events if e.get("event", "") in allowed]

    if args.to_text:
        sys.stdout.write(to_text(events, joiner=args.joiner))
    else:
        sys.stdout.write(json.dumps(events, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
