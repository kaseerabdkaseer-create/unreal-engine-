#!/usr/bin/env python3
"""Create a small sanitized report from a local BuildGraph ListOnly inspection."""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any


def collect_node_names(value: Any, found: set[str]) -> None:
    if isinstance(value, dict):
        name = value.get("Name", value.get("name"))
        if isinstance(name, str) and name:
            if any(key in value for key in ("Agent", "Dependencies", "DependsOn", "Inputs", "Outputs")):
                found.add(name)
        for key, child in value.items():
            if str(key).lower() in ("nodes", "buildnodes"):
                if isinstance(child, dict):
                    found.update(str(node_name) for node_name in child.keys())
                elif isinstance(child, list):
                    for item in child:
                        if isinstance(item, dict):
                            node_name = item.get("Name", item.get("name"))
                            if isinstance(node_name, str) and node_name:
                                found.add(node_name)
            collect_node_names(child, found)
    elif isinstance(value, list):
        for child in value:
            collect_node_names(child, found)


def redact(line: str) -> str:
    line = re.sub(r"/home/ue4/UnrealEngine[^\\s:]*", "[UE_ROOT]", line)
    line = re.sub(r"/home/runner/[^\\s:]*", "[RUNNER_PATH]", line)
    line = re.sub(r"gh[pousr]_[A-Za-z0-9]{20,}", "[REDACTED_TOKEN]", line)
    return line.rstrip()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out-dir", required=True, type=Path)
    parser.add_argument("--summary", required=False, type=Path)
    args = parser.parse_args()
    out = args.out_dir
    report_path = out / "audit-report.txt"
    lines = [
        "FRONTLINE UE 5.9 — BuildGraph inspection report",
        "Mode: ListOnly / ShowDeps / Export / Preprocess",
        "Installed Build execution: NOT REQUESTED",
        "Unreal C++ engine compilation: NOT REQUESTED",
        "Note: RunUAT may bootstrap its own AutomationTool; BuildGraph nodes are listed, not executed.",
        "",
    ]

    for filename in (
        "buildtools-image-identity.txt",
        "runner-before-pull.txt",
        "runner-after-pull.txt",
    ):
        path = out / filename
        if path.is_file():
            lines.append(f"=== {filename} ===")
            lines.extend(path.read_text(errors="replace").splitlines())
            lines.append("")

    graph_path = out / "InstalledEngineBuild.graph.json"
    if graph_path.is_file():
        try:
            graph = json.loads(graph_path.read_text(encoding="utf-8"))
            lines.append("=== EXPORTED GRAPH STRUCTURE ===")
            if isinstance(graph, dict):
                lines.append("top-level keys: " + ", ".join(sorted(map(str, graph.keys()))))
            else:
                lines.append("top-level type: " + type(graph).__name__)
            candidates: set[str] = set()
            collect_node_names(graph, candidates)
            lines.append(f"candidate node names: {len(candidates)}")
            for name in sorted(candidates)[:300]:
                lines.append("NODE " + name)
            lines.append(f"export size bytes: {graph_path.stat().st_size}")
        except Exception as exc:  # Keep the diagnostic report useful even with an unfamiliar schema.
            lines.append("Graph JSON parse error: " + str(exc))
    else:
        lines.append("Graph JSON: NOT CREATED")

    xml_path = out / "InstalledEngineBuild.preprocessed.xml"
    lines.append(f"Preprocessed XML created: {xml_path.is_file()}")
    if xml_path.is_file():
        lines.append(f"Preprocessed XML size bytes: {xml_path.stat().st_size}")

    log_path = out / "buildgraph-list-only.raw.log"
    if log_path.is_file():
        lines.extend(["", "=== FILTERED NODE / DEPENDENCY / ERROR LINES ==="])
        pattern = re.compile(
            r"node|agent|target|depend|option|android|linux|editor|warning|error|invalid|unknown",
            re.IGNORECASE,
        )
        emitted = 0
        for line in log_path.read_text(errors="replace").splitlines():
            if pattern.search(line) and len(line) <= 500:
                lines.append(redact(line))
                emitted += 1
                if emitted >= 400:
                    lines.append("[Further matching lines omitted]")
                    break
        if emitted == 0:
            lines.append("No matching node/dependency/error lines found in the log.")
    else:
        lines.append("ListOnly log: NOT CREATED")

    report_path.write_text("\\n".join(lines) + "\\n", encoding="utf-8")
    print(report_path.read_text(encoding="utf-8"))
    if args.summary:
        with args.summary.open("a", encoding="utf-8") as stream:
            stream.write("## FRONTLINE BuildGraph audit\\n\\n")
            stream.write(report_path.read_text(encoding="utf-8")[:30000])


if __name__ == "__main__":
    main()
