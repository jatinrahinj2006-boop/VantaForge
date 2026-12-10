#!/usr/bin/env python3
"""Reference Graph Memory Engine utilities.

This is a dependency-light Phase 1 implementation for apps to adapt. It uses
keyword retrieval and JSONL storage for local prototyping. Production apps
should use graph_memory_schema.sql with PostgreSQL.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import uuid
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


NODE_TYPES = {
    "concept",
    "bug",
    "pattern",
    "decision",
    "project",
    "milestone",
    "preference",
    "architecture",
}

EDGE_RELATIONSHIPS = {
    "learned_while_fixing",
    "used_in_project",
    "bug_appeared_in_project",
    "decision_for_project",
    "pattern_prevented_bug",
    "milestone_in_project",
    "depends_on",
    "similar_to",
    "supersedes",
}

STOPWORDS = {
    "the", "and", "for", "with", "that", "this", "from", "into", "your", "you",
    "are", "was", "were", "will", "can", "use", "using", "have", "has", "had",
    "not", "but", "all", "any", "app", "apps", "build", "make", "create",
}


@dataclass
class MemoryNode:
    id: str
    user_id: str
    project_id: str | None
    type: str
    content: str
    normalized_content: str
    metadata: dict[str, Any] = field(default_factory=dict)
    confidence: float = 0.75
    created_at: str = field(default_factory=lambda: now_iso())
    updated_at: str = field(default_factory=lambda: now_iso())


@dataclass
class MemoryEdge:
    id: str
    user_id: str
    project_id: str | None
    from_node: str
    to_node: str
    relationship: str
    weight: float = 0.5
    metadata: dict[str, Any] = field(default_factory=dict)
    created_at: str = field(default_factory=lambda: now_iso())
    updated_at: str = field(default_factory=lambda: now_iso())


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def normalize(text: str) -> str:
    text = text.lower().strip()
    text = re.sub(r"[^a-z0-9+#./_-]+", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def keywords(text: str) -> set[str]:
    return {
        token
        for token in re.findall(r"[a-zA-Z0-9+#./_-]{3,}", text.lower())
        if token not in STOPWORDS
    }


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            rows.append(json.loads(line))
    return rows


def write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = path.with_suffix(".tmp")
    tmp_path.write_text("\n".join(json.dumps(row, ensure_ascii=False, sort_keys=True) for row in rows) + ("\n" if rows else ""), encoding="utf-8")
    os.replace(tmp_path, path)


def load_nodes_safe(row: dict[str, Any]) -> MemoryNode:
    return MemoryNode(
        id=row.get("id", ""),
        user_id=row.get("user_id", ""),
        project_id=row.get("project_id"),
        type=row.get("type", "concept"),
        content=row.get("content", ""),
        normalized_content=row.get("normalized_content", ""),
        metadata=row.get("metadata", {}),
        confidence=row.get("confidence", 0.75),
        created_at=row.get("created_at", now_iso()),
        updated_at=row.get("updated_at", now_iso()),
    )


def load_edges_safe(row: dict[str, Any]) -> MemoryEdge:
    return MemoryEdge(
        id=row.get("id", ""),
        user_id=row.get("user_id", ""),
        project_id=row.get("project_id"),
        from_node=row.get("from_node", ""),
        to_node=row.get("to_node", ""),
        relationship=row.get("relationship", "similar_to"),
        weight=row.get("weight", 0.5),
        metadata=row.get("metadata", {}),
        created_at=row.get("created_at", now_iso()),
        updated_at=row.get("updated_at", now_iso()),
    )


class JsonlMemoryStore:
    def __init__(self, directory: Path):
        self.directory = directory
        self.nodes_path = directory / "graph_nodes.jsonl"
        self.edges_path = directory / "graph_edges.jsonl"

    def load_nodes(self) -> list[MemoryNode]:
        return [load_nodes_safe(row) for row in load_jsonl(self.nodes_path)]

    def load_edges(self) -> list[MemoryEdge]:
        return [load_edges_safe(row) for row in load_jsonl(self.edges_path)]

    def upsert_nodes(self, incoming: list[dict[str, Any]], user_id: str, project_id: str | None) -> list[MemoryNode]:
        nodes = self.load_nodes()
        by_key = {
            (node.user_id, node.project_id or "", node.type, node.normalized_content): node
            for node in nodes
        }
        saved: list[MemoryNode] = []

        for item in incoming:
            node_type = item.get("type")
            content = str(item.get("content", "")).strip()
            if node_type not in NODE_TYPES or not content:
                continue

            metadata = item.get("metadata") if isinstance(item.get("metadata"), dict) else {}
            confidence = float(metadata.get("confidence", item.get("confidence", 0.75)))
            key = (user_id, project_id or "", node_type, normalize(content))
            existing = by_key.get(key)

            if existing:
                existing.metadata = {**existing.metadata, **metadata}
                existing.confidence = max(existing.confidence, confidence)
                existing.updated_at = now_iso()
                saved.append(existing)
            else:
                node = MemoryNode(
                    id=str(uuid.uuid4()),
                    user_id=user_id,
                    project_id=project_id,
                    type=node_type,
                    content=content,
                    normalized_content=normalize(content),
                    metadata=metadata,
                    confidence=confidence,
                )
                nodes.append(node)
                by_key[key] = node
                saved.append(node)

        write_jsonl(self.nodes_path, [node.__dict__ for node in nodes])
        return saved

    def upsert_edges(self, incoming: list[dict[str, Any]], user_id: str, project_id: str | None) -> list[MemoryEdge]:
        nodes = self.load_nodes()
        edges = self.load_edges()
        node_by_content = {
            (node.user_id, node.project_id or "", node.normalized_content): node
            for node in nodes
        }
        edge_keys = {(edge.from_node, edge.to_node, edge.relationship) for edge in edges}
        saved: list[MemoryEdge] = []

        for item in incoming:
            relationship = item.get("relationship")
            if relationship not in EDGE_RELATIONSHIPS:
                continue

            from_content = normalize(str(item.get("from_content", "")))
            to_content = normalize(str(item.get("to_content", "")))
            from_node = node_by_content.get((user_id, project_id or "", from_content))
            to_node = node_by_content.get((user_id, project_id or "", to_content))
            if not from_node or not to_node:
                continue

            key = (from_node.id, to_node.id, relationship)
            if key in edge_keys:
                continue

            edge = MemoryEdge(
                id=str(uuid.uuid4()),
                user_id=user_id,
                project_id=project_id,
                from_node=from_node.id,
                to_node=to_node.id,
                relationship=relationship,
                weight=float(item.get("weight", 0.5)),
                metadata=item.get("metadata") if isinstance(item.get("metadata"), dict) else {},
            )
            edges.append(edge)
            edge_keys.add(key)
            saved.append(edge)

        write_jsonl(self.edges_path, [edge.__dict__ for edge in edges])
        return saved


def score_node(node: MemoryNode, query_terms: set[str], project_id: str | None, edge_boost: float) -> float:
    node_terms = keywords(f"{node.type} {node.content} {json.dumps(node.metadata, sort_keys=True)}")
    if not query_terms:
        keyword_score = 0.0
    else:
        keyword_score = len(query_terms & node_terms) / max(1, len(query_terms))
    project_score = 0.15 if project_id and node.project_id == project_id else 0.0
    type_score = {
        "decision": 0.18,
        "architecture": 0.18,
        "bug": 0.15,
        "pattern": 0.14,
        "preference": 0.13,
        "concept": 0.1,
        "project": 0.08,
        "milestone": 0.07,
    }.get(node.type, 0.05)
    confidence_score = min(max(node.confidence, 0.0), 1.0) * 0.08
    return keyword_score + project_score + type_score + confidence_score + edge_boost


def retrieve(store: JsonlMemoryStore, user_id: str, project_id: str | None, query: str, limit: int) -> list[MemoryNode]:
    query_terms = keywords(query)
    nodes = [node for node in store.load_nodes() if node.user_id == user_id and (project_id is None or node.project_id in {project_id, None})]
    edges = store.load_edges()
    edge_counts = defaultdict(int)
    for edge in edges:
        edge_counts[edge.from_node] += 1
        edge_counts[edge.to_node] += 1

    ranked = sorted(
        nodes,
        key=lambda node: score_node(node, query_terms, project_id, min(edge_counts[node.id] * 0.02, 0.12)),
        reverse=True,
    )
    return ranked[:limit]


def format_memory_block(nodes: list[MemoryNode]) -> str:
    grouped: dict[str, list[str]] = defaultdict(list)
    labels = {
        "concept": "Concepts learned",
        "bug": "Bugs encountered",
        "pattern": "Patterns used",
        "decision": "Decisions made",
        "project": "Projects",
        "milestone": "Milestones",
        "preference": "Preferences",
        "architecture": "Architecture",
    }
    for node in nodes:
        grouped[node.type].append(node.content)

    lines = ["[User memory]"]
    for node_type in ["project", "architecture", "decision", "preference", "concept", "bug", "pattern", "milestone"]:
        values = grouped.get(node_type)
        if values:
            lines.append(f"{labels[node_type]}: {', '.join(values[:8])}")
    lines.append("[/User memory]")
    lines.append("Use this memory to personalize help. Do not re-explain remembered concepts unless needed for the current task.")
    return "\n".join(lines)


def extractor_prompt(ai_response: str, user_message: str = "", project_id: str | None = None, max_chars: int | None = None) -> str:
    if max_chars and len(ai_response) > max_chars:
        ai_response = ai_response[:max_chars] + "\n[...truncated]"
    return f"""Extract durable user/project memory from this AI interaction.

Return strict JSON with keys "nodes" and "edges". Do not include markdown.

Node types: {", ".join(sorted(NODE_TYPES))}
Edge relationships: {", ".join(sorted(EDGE_RELATIONSHIPS))}

Rules:
- Store durable knowledge only: concepts learned, bugs fixed, patterns used, decisions made, project architecture, milestones, preferences.
- Do not store secrets, credentials, tokens, private keys, or sensitive personal data.
- Keep content concise.
- Put evidence, tags, and confidence in metadata.
- Use from_content/to_content in edges so the app can resolve nodes after upsert.

Project ID: {project_id or ""}

User message:
{user_message}

AI response:
{ai_response}
"""


def command_extract_prompt(args: argparse.Namespace) -> int:
    response = Path(args.response_file).read_text(encoding="utf-8")
    user_message = Path(args.user_file).read_text(encoding="utf-8") if args.user_file else ""
    max_chars = args.max_chars if hasattr(args, "max_chars") and args.max_chars else None
    print(extractor_prompt(response, user_message, args.project_id, max_chars))
    return 0


def command_check(args: argparse.Namespace) -> int:
    store = JsonlMemoryStore(Path(args.store))
    nodes = store.load_nodes()
    edges = store.load_edges()
    print(f"Nodes: {len(nodes)}")
    print(f"Edges: {len(edges)}")

    invalid_nodes = []
    for node in nodes:
        if not node.id or not node.user_id or not node.type or not node.content:
            invalid_nodes.append(f"Node {node.id}: missing required fields")

    invalid_edges = []
    for edge in edges:
        if not edge.id or not edge.user_id or not edge.from_node or not edge.to_node or not edge.relationship:
            invalid_edges.append(f"Edge {edge.id}: missing required fields")

    if invalid_nodes:
        print("\nInvalid nodes:")
        for msg in invalid_nodes:
            print(f"  {msg}")

    if invalid_edges:
        print("\nInvalid edges:")
        for msg in invalid_edges:
            print(f"  {msg}")

    if not invalid_nodes and not invalid_edges:
        print("\nMemory store is clean.")
        return 0
    else:
        return 1


def command_store(args: argparse.Namespace) -> int:
    store = JsonlMemoryStore(Path(args.store))
    payload = json.loads(Path(args.json_file).read_text(encoding="utf-8"))
    nodes = store.upsert_nodes(payload.get("nodes", []), args.user_id, args.project_id)
    edges = store.upsert_edges(payload.get("edges", []), args.user_id, args.project_id)
    print(json.dumps({"stored_nodes": len(nodes), "stored_edges": len(edges)}, indent=2))
    return 0


def command_retrieve(args: argparse.Namespace) -> int:
    store = JsonlMemoryStore(Path(args.store))
    nodes = retrieve(store, args.user_id, args.project_id, args.query, args.limit)
    if args.json:
        print(json.dumps([node.__dict__ for node in nodes], indent=2))
    else:
        print(format_memory_block(nodes))
    return 0


def command_list(args: argparse.Namespace) -> int:
    store = JsonlMemoryStore(Path(args.store))
    nodes = store.load_nodes()
    
    filtered = [n for n in nodes if n.user_id == args.user_id]
    if args.project_id:
        filtered = [n for n in filtered if n.project_id == args.project_id]
    if args.type:
        filtered = [n for n in filtered if n.type == args.type]
    
    if args.json:
        print(json.dumps([n.__dict__ for n in filtered], indent=2))
    else:
        print(f"ID                  Type       Content                          Confidence  Updated")
        print("-" * 80)
        for n in filtered:
            content_trunc = n.content[:57] + "..." if len(n.content) > 60 else n.content
            print(f"{n.id[:8]:<18} {n.type:<11} {content_trunc:<60} {n.confidence:.2f}      {n.updated_at[:10]}")
        print(f"\nTotal: {len(filtered)} nodes")
    return 0


def command_delete(args: argparse.Namespace) -> int:
    store = JsonlMemoryStore(Path(args.store))
    nodes = store.load_nodes()
    
    filtered = [n for n in nodes if n.id == args.node_id and n.user_id == args.user_id]
    if not filtered:
        print("Node not found")
        return 1
    
    new_nodes = [n for n in nodes if n.id != args.node_id]
    write_jsonl(store.nodes_path, [n.__dict__ for n in new_nodes])
    print(f"Deleted node {args.node_id}")
    return 0


def command_export(args: argparse.Namespace) -> int:
    store = JsonlMemoryStore(Path(args.store))
    nodes = store.load_nodes()
    edges = store.load_edges()
    
    user_nodes = [n for n in nodes if n.user_id == args.user_id]
    user_node_ids = {n.id for n in user_nodes}
    user_edges = [e for e in edges if e.user_id == args.user_id and e.from_node in user_node_ids and e.to_node in user_node_ids]
    
    output = {"nodes": [n.__dict__ for n in user_nodes], "edges": [e.__dict__ for e in user_edges]}
    Path(args.out).write_text(json.dumps(output, indent=2), encoding="utf-8")
    print(f"Exported {len(user_nodes)} nodes and {len(user_edges)} edges to {args.out}")
    return 0


def command_stats(args: argparse.Namespace) -> int:
    store = JsonlMemoryStore(Path(args.store))
    nodes = store.load_nodes()
    edges = store.load_edges()
    
    user_nodes = [n for n in nodes if n.user_id == args.user_id]
    user_edges = [e for e in edges if e.user_id == args.user_id]
    
    type_counts = Counter(n.type for n in user_nodes)
    updated_at_dates = [n.updated_at for n in user_nodes if n.updated_at]
    
    if args.json:
        print(json.dumps({
            "by_type": dict(type_counts),
            "total_edges": len(user_edges),
            "oldest": min(updated_at_dates) if updated_at_dates else None,
            "newest": max(updated_at_dates) if updated_at_dates else None,
        }, indent=2))
    else:
        print("Node counts by type:")
        for t, c in sorted(type_counts.items()):
            print(f"  {t}: {c}")
        print(f"\nTotal edges: {len(user_edges)}")
        if updated_at_dates:
            print(f"Oldest: {min(updated_at_dates)}")
            print(f"Newest: {max(updated_at_dates)}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Graph Memory Engine Phase 1 utilities.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    prompt_parser = subparsers.add_parser("extract-prompt", help="Build an extractor prompt from response text.")
    prompt_parser.add_argument("--response-file", required=True)
    prompt_parser.add_argument("--user-file")
    prompt_parser.add_argument("--project-id")
    prompt_parser.add_argument("--max-chars", type=int, help="Truncate ai_response to this many characters before embedding in the prompt.")
    prompt_parser.set_defaults(func=command_extract_prompt)

    check_parser = subparsers.add_parser("check", help="Check the memory store for validity.")
    check_parser.add_argument("--store", required=True)
    check_parser.set_defaults(func=command_check)

    store_parser = subparsers.add_parser("store", help="Store extracted JSON into local JSONL memory.")
    store_parser.add_argument("--store", required=True)
    store_parser.add_argument("--json-file", required=True)
    store_parser.add_argument("--user-id", required=True)
    store_parser.add_argument("--project-id")
    store_parser.set_defaults(func=command_store)

    retrieve_parser = subparsers.add_parser("retrieve", help="Retrieve relevant memories and print a prompt block.")
    retrieve_parser.add_argument("--store", required=True)
    retrieve_parser.add_argument("--user-id", required=True)
    retrieve_parser.add_argument("--project-id")
    retrieve_parser.add_argument("--query", required=True)
    retrieve_parser.add_argument("--limit", type=int, default=12)
    retrieve_parser.add_argument("--json", action="store_true")
    retrieve_parser.set_defaults(func=command_retrieve)

    list_parser = subparsers.add_parser("list", help="List all matching nodes.")
    list_parser.add_argument("--store", required=True)
    list_parser.add_argument("--user-id", required=True)
    list_parser.add_argument("--project-id")
    list_parser.add_argument("--type")
    list_parser.add_argument("--json", action="store_true")
    list_parser.set_defaults(func=command_list)

    delete_parser = subparsers.add_parser("delete", help="Delete a node by ID.")
    delete_parser.add_argument("--store", required=True)
    delete_parser.add_argument("--user-id", required=True)
    delete_parser.add_argument("--node-id", required=True)
    delete_parser.set_defaults(func=command_delete)

    export_parser = subparsers.add_parser("export", help="Export all nodes and edges for a user to JSON.")
    export_parser.add_argument("--store", required=True)
    export_parser.add_argument("--user-id", required=True)
    export_parser.add_argument("--out", required=True)
    export_parser.set_defaults(func=command_export)

    stats_parser = subparsers.add_parser("stats", help="Print statistics about the memory store.")
    stats_parser.add_argument("--store", required=True)
    stats_parser.add_argument("--user-id", required=True)
    stats_parser.add_argument("--json", action="store_true")
    stats_parser.set_defaults(func=command_stats)

    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
