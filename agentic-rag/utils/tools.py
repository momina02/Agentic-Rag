"""
Canonical search tools for the agent: list_files, grep, read_file,
read_lines, and list_headings over a folder of markdown notes.

Imported by 2-import-tools.py, 3-basic-agent.py, 4-streaming-steps.py,
and 5-structured-output.py.
"""

import re
from pathlib import Path

NOTES_DIR = (Path(__file__).parents[1] / "notes").resolve()


def list_files(pattern: str = "*.md") -> list[str]:
    """List markdown files in the notes directory matching a glob pattern."""
    return sorted(str(p.relative_to(NOTES_DIR)) for p in NOTES_DIR.glob(pattern))


def grep(pattern: str, max_results: int = 30) -> list[str]:
    """
    Search all markdown files in the notes directory for lines matching `pattern`
    (case-insensitive regex). Returns lines as 'file:lineno: text'.
    """
    rx = re.compile(pattern, re.IGNORECASE)
    hits: list[str] = []
    for f in sorted(NOTES_DIR.rglob("*.md")):
        for i, line in enumerate(f.read_text().splitlines(), start=1):
            if rx.search(line):
                rel = f.relative_to(NOTES_DIR)
                hits.append(f"{rel}:{i}: {line.strip()}")
                if len(hits) >= max_results:
                    return hits
    return hits


def read_file(path: str) -> str:
    """Read a markdown file by relative path. Refuses paths outside the notes directory."""
    target = (NOTES_DIR / path).resolve()
    if not target.is_relative_to(NOTES_DIR):
        raise ValueError(f"Path {path} is outside the notes directory")
    return target.read_text()


def read_lines(path: str, start: int, end: int) -> str:
    """Read a 1-indexed, inclusive line range from a markdown file."""
    lines = read_file(path).splitlines()
    snippet = lines[start - 1:end]
    return "\n".join(f"{start + i}: {line}" for i, line in enumerate(snippet))


def list_headings(path: str) -> list[str]:
    """List markdown headings (#, ##, ###, ...) in a file, with line numbers."""
    heading_rx = re.compile(r"^#{1,6}\s+.+")
    hits: list[str] = []
    for i, line in enumerate(read_file(path).splitlines(), start=1):
        if heading_rx.match(line):
            hits.append(f"{i}: {line.strip()}")
    return hits

