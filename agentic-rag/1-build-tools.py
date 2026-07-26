"""
Build the search tools step by step, printing the intermediate state at each stage.
"""

import re
from pathlib import Path

NOTES_DIR = (Path(__file__).parent / "notes").resolve()


# --------------------------------------------------------------
# Step 1: list_files
# --------------------------------------------------------------


print("\n1. Start from the notes directory:")
print(NOTES_DIR)

print("\n2. Find markdown files:")
paths = sorted(NOTES_DIR.glob("*.md"))
print(paths[:3])

print("\n3. Return paths relative to notes/:")
relative_paths = [str(path.relative_to(NOTES_DIR)) for path in paths]
print(relative_paths[:3])


def list_files(pattern: str = "*.md") -> list[str]:
    """List markdown files in notes/ matching a glob pattern."""
    return sorted(str(path.relative_to(NOTES_DIR)) for path in NOTES_DIR.glob(pattern))


print("\nlist_files():")
print(list_files())


# --------------------------------------------------------------
# Step 2: grep
# --------------------------------------------------------------


print("\n1. Compile a case-insensitive regex:")
pattern = "kali linux"
rx = re.compile(pattern, re.IGNORECASE)
print(rx)

r = rx.search("This strings contains kali linux")
if r:
    print("Found a match!")
r = rx.search("This strings does not contain our regex pattern")
if not r:
    print("No match found!")


print("\n2. Search one file line by line:")
file = NOTES_DIR / "06-web-application-hacking.md"
text = file.read_text()
lines = text.splitlines()
one_file_hits = []

for i, line in enumerate(lines, start=1):
    if rx.search(line):
        rel = file.relative_to(NOTES_DIR)
        one_file_hits.append(f"{rel}:{i}: {line.strip()}")

print(one_file_hits)

print("\n3. Search every markdown file:")
all_files = sorted(NOTES_DIR.rglob("*.md"))


def grep(pattern: str, max_results: int = 30) -> list[str]:
    """Search markdown files for matching lines."""
    rx = re.compile(pattern, re.IGNORECASE)
    hits: list[str] = []
    for file in sorted(NOTES_DIR.rglob("*.md")):
        for i, line in enumerate(file.read_text().splitlines(), start=1):
            if rx.search(line):
                rel = file.relative_to(NOTES_DIR)
                hits.append(f"{rel}:{i}: {line.strip()}")
                if len(hits) >= max_results:
                    return hits
    return hits


print("\ngrep('kali linux'):")
print(grep("kali linux"))


# --------------------------------------------------------------
# Step 3: read_file
# --------------------------------------------------------------


print("\n1. Resolve the requested path:")
requested = "06-web-application-hacking.md"
target = (NOTES_DIR / requested).resolve()
print(target)

print("\n2. Check that it stayed inside notes/:")
print(target.is_relative_to(NOTES_DIR))

print("\n3. Read the text:")
print(target.read_text()[:200])


def read_file(path: str) -> str:
    """Read one markdown file by relative path."""
    target = (NOTES_DIR / path).resolve()
    if not target.is_relative_to(NOTES_DIR):
        raise ValueError(f"Path {path} is outside the notes directory")
    return target.read_text()


print("\nread_file('06-web-application-hacking.md')[:200]:")
print(read_file("06-web-application-hacking.md")[:200])


# --------------------------------------------------------------
# Step 4: read_lines
# --------------------------------------------------------------


print("\n1. Reuse read_file to get the full text:")
text = read_file("06-web-application-hacking.md")
lines = text.splitlines()
print(f"{len(lines)} lines total")

print("\n2. Slice out a line range (1-indexed, inclusive):")
start, end = 5, 10
snippet = lines[start - 1:end]
print(snippet)

print("\n3. Number each line so the agent knows where it is:")
numbered = [f"{start + i}: {line}" for i, line in enumerate(snippet)]
print("\n".join(numbered))


def read_lines(path: str, start: int, end: int) -> str:
    """Read a 1-indexed, inclusive line range from a markdown file."""
    lines = read_file(path).splitlines()
    snippet = lines[start - 1:end]
    return "\n".join(f"{start + i}: {line}" for i, line in enumerate(snippet))


print("\nread_lines('06-web-application-hacking.md', 5, 10):")
print(read_lines("06-web-application-hacking.md", 5, 10))


# --------------------------------------------------------------
# Step 5: list_headings
# --------------------------------------------------------------


print("\n1. Compile a regex for markdown headings:")
heading_rx = re.compile(r"^#{1,6}\s+.+")
print(heading_rx)

print("\n2. Scan one file for heading lines:")
text = read_file("06-web-application-hacking.md")
one_file_headings = []
for i, line in enumerate(text.splitlines(), start=1):
    if heading_rx.match(line):
        one_file_headings.append(f"{i}: {line.strip()}")
print(one_file_headings)


def list_headings(path: str) -> list[str]:
    """List markdown headings (#, ##, ###, ...) in a file, with line numbers."""
    heading_rx = re.compile(r"^#{1,6}\s+.+")
    hits: list[str] = []
    for i, line in enumerate(read_file(path).splitlines(), start=1):
        if heading_rx.match(line):
            hits.append(f"{i}: {line.strip()}")
    return hits


print("\nlist_headings('06-web-application-hacking.md'):")
print(list_headings("06-web-application-hacking.md"))