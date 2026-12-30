#!/usr/bin/env python3
"""Small file-backed kanban CLI with claim and no-self-review enforcement."""
from __future__ import annotations

import argparse
import re
from datetime import datetime, timezone, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CARDS = ROOT / "kanban" / "cards"
BOARD = ROOT / "kanban" / "BOARD.md"
JAKARTA = timezone(timedelta(hours=7))
VALID_STATUSES = {"backlog", "ready", "in_progress", "in_review", "changes_requested", "blocked", "done"}


def now():
    return datetime.now(JAKARTA).isoformat(timespec="seconds")


def card_path(card_id):
    return next((p for p in CARDS.glob(f"{card_id}.md")), None)


def parse(path):
    raw = path.read_text()
    front, body = raw.split("---", 2)[1:]
    data = {}
    for line in front.strip().splitlines():
        if ":" in line:
            key, value = line.split(":", 1)
            data[key.strip()] = value.strip()
    data["body"] = body.lstrip()
    return data


def dump(data):
    fields = ["id", "title", "status", "assignee", "reviewer", "claimed_at", "depends_on"]
    front = "\n".join(f"{key}: {data.get(key, '')}" for key in fields)
    return f"---\n{front}\n---\n\n{data['body']}"


def update(path, changes):
    data = parse(path)
    data.update(changes)
    path.write_text(dump(data))
    return data


def require_card(card_id):
    path = card_path(card_id)
    if not path:
        raise SystemExit(f"Card not found: {card_id}")
    return path


def list_cards(_args):
    rows = [parse(p) for p in sorted(CARDS.glob("DE-*.md"))]
    for card in rows:
        print(f"{card['id']}  {card['status']:<18} {card['assignee']:<16} {card['title']}")


def claim(args):
    path = require_card(args.card_id)
    data = parse(path)
    if data["status"] != "ready":
        raise SystemExit(f"Only ready cards can be claimed; current status is {data['status']}")
    if data["assignee"] not in {"", "unassigned", "null"}:
        raise SystemExit(f"Card already assigned to {data['assignee']}")
    update(path, {"status": "in_progress", "assignee": args.agent, "claimed_at": now()})
    print(f"Claimed {args.card_id} for {args.agent}")


def move(args):
    path = require_card(args.card_id)
    data = parse(path)
    if args.to not in VALID_STATUSES:
        raise SystemExit(f"Invalid status: {args.to}")
    if data["assignee"] != args.agent and args.to in {"in_review", "done", "changes_requested"}:
        raise SystemExit("Only the current assignee can submit or update this card")
    if args.to == "in_review" and data["status"] not in {"in_progress", "changes_requested"}:
        raise SystemExit("Only in_progress or changes_requested cards can enter review")
    if args.to == "done":
        if data["status"] != "in_review":
            raise SystemExit("Only cards in in_review can be marked done")
        if not args.reviewer or args.reviewer == data["assignee"]:
            raise SystemExit("A different reviewer is required; self-review is forbidden")
        changes = {"status": "done", "reviewer": args.reviewer, "reviewed_at": now()}
    else:
        changes = {"status": args.to}
    update(path, changes)
    print(f"Moved {args.card_id} to {args.to}")


def render(_args):
    groups = {status: [] for status in ["backlog", "ready", "in_progress", "in_review", "changes_requested", "blocked", "done"]}
    for path in sorted(CARDS.glob("DE-*.md")):
        data = parse(path)
        groups[data["status"]].append(data)
    lines = ["# Kanban Board", "", "> Source of truth: `kanban/cards/*.md`. Update status with `scripts/kanban.py`.", ""]
    for status, cards in groups.items():
        lines += [f"## {status.replace('_', ' ').title()}", ""]
        if not cards:
            lines.append("_Empty._\n")
        else:
            for card in cards:
                lines.append(f"- **{card['id']} — {card['title']}** · assignee: `{card['assignee']}` · reviewer: `{card.get('reviewer', 'unassigned')}`")
            lines.append("")
    BOARD.write_text("\n".join(lines))
    print(f"Rendered {BOARD}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    p_list = sub.add_parser("list"); p_list.set_defaults(func=list_cards)
    p_claim = sub.add_parser("claim"); p_claim.add_argument("card_id"); p_claim.add_argument("--agent", required=True); p_claim.set_defaults(func=claim)
    p_move = sub.add_parser("move"); p_move.add_argument("card_id"); p_move.add_argument("--to", required=True); p_move.add_argument("--agent", required=True); p_move.add_argument("--reviewer"); p_move.set_defaults(func=move)
    p_render = sub.add_parser("render"); p_render.set_defaults(func=render)
    args = parser.parse_args(); args.func(args)


if __name__ == "__main__":
    main()
