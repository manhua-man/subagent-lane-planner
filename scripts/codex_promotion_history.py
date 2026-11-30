"""Locate historical Codex assignments and reports for an on-demand review."""

import argparse
from collections import defaultdict
from contextlib import closing
from datetime import datetime
import json
import ntpath
import os
from pathlib import Path
import sqlite3
import sys


def open_readonly(path):
    db = sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)
    db.row_factory = sqlite3.Row
    return db


def project_key(path):
    windows_path = path.replace("/", "\\")
    if windows_path.startswith("\\\\?\\UNC\\"):
        windows_path = "\\\\" + windows_path[8:]
    elif windows_path.startswith("\\\\?\\"):
        windows_path = windows_path[4:]
    if ntpath.splitdrive(windows_path)[0]:
        return ntpath.normcase(ntpath.normpath(windows_path))
    return os.path.normpath(path)


def timestamp(value):
    try:
        date = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        raise argparse.ArgumentTypeError("expected an ISO timestamp with a time zone") from None
    if date.tzinfo is None:
        raise argparse.ArgumentTypeError("include a time zone in the timestamp")
    return int(date.timestamp() * 1000)


def scoped_children(state, args):
    if args.parent:
        placeholders = ", ".join("?" for _ in args.parent)
        parent_filter = f"AND e.parent_thread_id IN ({placeholders})"
    else:
        parent_filter = ""
    project = project_key(os.path.abspath(args.project)) if args.project else None
    rows = state.execute(f"""
        SELECT e.parent_thread_id, t.id AS child_thread_id, t.cwd, t.rollout_path
        FROM thread_spawn_edges e JOIN threads t ON t.id = e.child_thread_id
        WHERE (? IS NULL OR coalesce(t.created_at_ms, t.created_at * 1000) >= ?)
          AND (? IS NULL OR coalesce(t.created_at_ms, t.created_at * 1000) < ?)
          {parent_filter}
        ORDER BY t.created_at, t.id
    """, (args.since, args.since, args.before, args.before, *args.parent))
    return [
        row for row in rows
        if (project is None or project_key(row["cwd"]) == project)
        and (not args.child or row["child_thread_id"] in args.child)
    ]


def excerpt(value):
    return value if len(value) <= 800 else value[:800] + "…"


def parent_links(history, parent_id, children, before, details):
    links = defaultdict(list)
    for row in history.execute("""
        SELECT turn_id, item_id, item_json
        FROM thread_items
        WHERE thread_id = ? AND item_type IN ('collabAgentToolCall', 'subAgentActivity')
          AND (? IS NULL OR created_at_ms < ?)
        ORDER BY rollout_ordinal
    """, (parent_id, before, before)):
        data = json.loads(row["item_json"])
        receivers = set(data.get("receiverThreadIds") or ()) | set(data.get("agentsStates") or ())
        if data.get("agentThreadId"):
            receivers.add(data["agentThreadId"])
        for child_id in receivers & children:
            link = {
                "turn_id": row["turn_id"],
                "item_id": row["item_id"],
                "event": data.get("tool") or data.get("kind"),
                "has_prompt": bool(data.get("prompt")),
            }
            if details and link["has_prompt"]:
                link["prompt_excerpt"] = excerpt(data["prompt"])
            links[child_id].append(link)
    return links


def final_reports(history, child_id, before):
    return history.execute("""
        SELECT t.turn_id, i.item_id, json_extract(i.item_json, '$.text') AS text
        FROM thread_turns t JOIN thread_items i
          ON i.thread_id = t.thread_id AND i.turn_id = t.turn_id
          AND i.item_id = t.final_agent_item_id
        WHERE t.thread_id = ? AND i.item_type = 'agentMessage'
          AND length(trim(json_extract(i.item_json, '$.text'))) > 0
          AND (? IS NULL OR i.created_at_ms < ?)
        ORDER BY i.rollout_ordinal
    """, (child_id, before, before)).fetchall()


def inventory(state, history, args):
    children = scoped_children(state, args)
    by_parent = defaultdict(set)
    for row in children:
        by_parent[row["parent_thread_id"]].add(row["child_thread_id"])
    if set(args.child) - {row["child_thread_id"] for row in children}:
        raise ValueError("one or more requested children are outside the scope or missing")

    details = args.details or bool(args.child)
    parents = {
        parent_id: parent_links(history, parent_id, child_ids, args.before, details)
        for parent_id, child_ids in by_parent.items()
    }
    entries = []
    for row in children:
        child_id = row["child_thread_id"]
        reports = final_reports(history, child_id, args.before)
        entry = dict(row)
        entry["final_report_count"] = len(reports)
        entry["parent_links"] = parents[row["parent_thread_id"]].get(child_id, [])
        if details:
            entry["reports"] = [
                {"turn_id": report["turn_id"], "item_id": report["item_id"],
                 "text_excerpt": excerpt(report["text"])}
                for report in reports
            ]
        entries.append(entry)
    return {
        "parent_count": len(parents),
        "child_count": len(entries),
        "children_with_final_reports": sum(bool(entry["final_report_count"]) for entry in entries),
        "final_report_count": sum(entry["final_report_count"] for entry in entries),
        "children_with_parent_links": sum(bool(entry["parent_links"]) for entry in entries),
        "children_with_parent_prompts": sum(
            any(link["has_prompt"] for link in entry["parent_links"]) for entry in entries
        ),
        "children": entries,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--codex-dir", type=Path,
                        default=Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex"))
    parser.add_argument("--project", help="match this working directory exactly")
    parser.add_argument("--parent", action="append", default=[], help="include this parent thread ID")
    parser.add_argument("--child", action="append", default=[], help="show details for this child ID")
    parser.add_argument("--since", type=timestamp, help="include children spawned at or after this time")
    parser.add_argument("--before", type=timestamp, help="exclude children and evidence at or after this time")
    parser.add_argument("--details", action="store_true", help="include excerpts of parent prompts and child reports")
    args = parser.parse_args()
    if not (args.project or args.parent):
        parser.error("supply --project or --parent to bound the review")
    if args.since is not None and args.before is not None and args.since >= args.before:
        parser.error("--since must precede --before")
    try:
        with closing(open_readonly(args.codex_dir / "state_5.sqlite")) as state:
            with closing(open_readonly(args.codex_dir / "thread_history_1.sqlite")) as history:
                result = inventory(state, history, args)
    except (sqlite3.Error, OSError, ValueError) as error:
        parser.exit(1, f"Codex history inventory unavailable: {error}\n")
    sys.stdout.reconfigure(encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
