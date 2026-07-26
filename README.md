# Agentic RAG in Pure Python

An Agentic RAG system built from scratch in plain Python — no vector database, no embeddings, no chunking. Instead of pre-indexing documents and retrieving the "closest" chunks, this project gives an LLM a set of filesystem tools and lets it search a corpus of markdown notes the same way a developer would: list what exists, grep for promising lines, read the relevant files, and answer with citations.

The knowledge base here is a set of cybersecurity notes (`notes/`) covering nmap, enumeration, SMB, password cracking, web app hacking, Linux fundamentals, pentest methodology, and common CVEs.

## Why Agentic RAG

Classic (semantic) RAG chunks the source material, embeds it, stores it in a vector database, retrieves the top-k nearest chunks, and stuffs them into the prompt. It works, but the retrieval step is a single blind shot: if the first query misses, the model never recovers.

Agentic RAG turns retrieval into a loop. The model decides what to search for, sees the results, and decides what to do next — narrowing, backtracking, or following a clue into another file — until it has enough evidence to answer.

```mermaid
graph LR
    Q[Question] --> A[Agent]
    A -->|"list_files / grep / read_file / read_lines / list_headings"| N[notes/]
    N --> E[Evidence]
    E --> A
    A --> O[Answer + citations]
```

**The loop is the whole point.** The agent can inspect which files exist, search for candidate lines, read the right documents, and combine evidence across several of them before committing to an answer.

## Project structure

```
agentic-rag/
├── 1-build-tools.py         # Build each tool step by step, with printed output
├── 2-import-tools.py        # Import the finished tools and inspect what they return
├── 3-basic-agent.py         # An agent that picks which tool to call next
├── 4-streaming-steps.py     # The same agent with its intermediate steps printed live
├── 5-structured-output.py   # A validated answer object with citations
├── utils/
│   ├── tools.py             # Canonical tool implementations (shared by 2–5)
│   └── streaming.py         # Helpers for pretty-printing tool results
├── notes/                   # The knowledge base: 9 markdown notes
└── .env.example             # GROQ_API_KEY
```

The numbered files are meant to be read and run in order — each one adds a single concept on top of the previous.

## The tools

All five tools live in [`utils/tools.py`](./utils/tools.py) and operate on `NOTES_DIR` (`notes/`).

| Tool | Purpose |
| --- | --- |
| `list_files(pattern="*.md")` | **Discovery.** Uses `Path.glob()` to show which markdown files exist, returning paths relative to `notes/`. |
| `grep(pattern, max_results=30)` | **Narrowing.** Walks every markdown file with a case-insensitive Python regex and returns matches as `file:line: text`, giving the agent exact places to investigate. |
| `read_file(path)` | **Evidence.** Resolves the requested path inside `notes/`, rejects anything outside it, and returns the full file. |
| `read_lines(path, start, end)` | **Bounded evidence.** Returns a 1-indexed, inclusive line range with line numbers, so a large file doesn't have to be pulled into context whole. |
| `list_headings(path)` | **Orientation.** Returns every markdown heading in a file with its line number — a cheap table of contents the agent can use before reading. |

A typical trajectory is `grep` → `list_headings` → `read_lines`: find candidate matches, orient inside the file, then read only the section that matters.

### Path safety

`read_file()` resolves the requested path and checks `is_relative_to(NOTES_DIR)` before reading. The model supplies the path; Python decides whether that path is allowed. Every other reading tool goes through `read_file()`, so they all inherit the same boundary.

## Setup

Requires Python 3.11+ (the tools use `Path.is_relative_to` and `list[str]` syntax) and a [Groq](https://console.groq.com/) API key.

```bash
python -m venv .venv
.venv\Scripts\activate         # Windows
# source .venv/bin/activate    # macOS / Linux

pip install pydantic-ai python-dotenv nest-asyncio
```

Then create your `.env`:

```bash
copy .env.example .env         # Windows
# cp .env.example .env         # macOS / Linux
```

and fill in `GROQ_API_KEY=...`.

## Running

Run the files in order from the project root:

```bash
python 1-build-tools.py        # no API key needed — pure Python tools
python 2-import-tools.py       # no API key needed
python 3-basic-agent.py
python 4-streaming-steps.py
python 5-structured-output.py
```

Files 1 and 2 are offline: they only exercise the tools themselves. Files 3–5 call the model.

### What each stage adds

**`1-build-tools.py`** — Each tool is built incrementally with its intermediate state printed: glob the directory, make paths relative, compile a regex, scan a file line by line, then generalize to every file. Nothing is imported; everything is defined and demonstrated in place.

**`2-import-tools.py`** — The same tools, now imported from `utils/tools.py`, with a short demo of each return value. This is the last stop before an LLM is involved.

**`3-basic-agent.py`** — A [Pydantic AI](https://ai.pydantic.dev/agents/) `Agent` with all five tools attached and instructions to cite files and admit when evidence is missing. `agent.run_sync(question)` runs the full loop and returns the final answer plus token usage.

**`4-streaming-steps.py`** — The same agent driven through `agent.iter()` instead of `run_sync()`, so every tool call is printed as it happens:

```
--- agent steps ---
-> grep({"pattern":"kali linux"})
-> read_lines({"path":"07-linux-fundamentals-and-commands.md","start":1,"end":40})
--- done ---
```

Set `debug=True` in `run_with_visible_steps()` to also print each tool's result via `utils/streaming.py`. This is where "agentic" stops being an abstraction — you can watch the model narrow in.

**`5-structured-output.py`** — Adds `output_type=SearchAnswer`, so the model must return a validated Pydantic object rather than prose:

```python
class Citation(BaseModel):
    file: str
    quote: str
    line_number: int

class SearchAnswer(BaseModel):
    answer: str
    citations: list[Citation]
```

Downstream code can rely on the schema instead of parsing free text — and each claim comes back attached to a file and line number.

## Adapting it to your own data

Point `NOTES_DIR` in [`utils/tools.py`](./utils/tools.py) at any folder of markdown files and the whole thing works unchanged.

More generally, **the pattern is the tool interface, not the storage backend.** Keep the same three actions — list what exists, search for candidate matches, read the selected source — and the backend can be swapped:

- **Filesystem / mounted volume** — what this project uses. Simplest and usually enough.
- **PostgreSQL** — store each document as a row (`path`, `title`, `content`, `updated_at`); `list_files()` becomes a query over paths, `grep()` becomes `ILIKE` or [full text search](https://www.postgresql.org/docs/current/textsearch.html) with a GIN index, and `read_file()` becomes a lookup by path.
- **Object storage (S3, Azure Blob)** — object stores have no built-in grep. For small collections, list and scan in Python. For larger ones, keep a searchable index elsewhere and fetch the original object only when the agent needs evidence.

Non-markdown sources work too. The loop only needs searchable text and stable citations: plain text, JSON, YAML, logs, code, and CSV can be searched directly. PDF, DOCX, and slides need an extraction step first (e.g. [Docling](https://github.com/docling-project/docling) or [MarkItDown](https://github.com/microsoft/markitdown)) — search the extracted text, cite the original file.

## Hardening it for production

The tools here are deliberately readable rather than bulletproof. If you take this pattern into a real system, the changes worth making:

- **Bound every tool output.** `grep` already caps results with `max_results`; add a line cap on reads and a wall-clock timeout on search. Both a count cap and a byte-or-time cap.
- **Swap the Python grep loop for [ripgrep](https://github.com/BurntSushi/ripgrep).** Call `rg` via `subprocess.run([...])` with a fixed argument list (never a shell string), a timeout, and `--no-config` so behaviour is identical on every machine. `--sortr=modified` puts recently edited files first, which is the default most coding agents use.
- **Return errors as strings, not exceptions.** A bad regex should come back as `Error: ...` for the model to read and retry. Raising kills the loop; today `read_file()` raises `ValueError` on an out-of-bounds path, which is worth converting.
- **Cap the loop.** Pydantic AI's `UsageLimits(request_limit=...)` stops a runaway agent from burning tokens indefinitely.
- **Let the model request surrounding context.** A `context` parameter mapped to `rg -C` saves a follow-up read for every match.

Beyond the retrieval loop itself, a full agent harness adds budget caps, sub-agents for context isolation, context compaction, tool-use hooks, permission modes for sensitive actions, OS-level sandboxing, and state persistence across sessions.

## Tech stack

- [Pydantic AI](https://ai.pydantic.dev/) — agent loop, tool calling, structured output
- [Groq](https://groq.com/) — inference (`openai/gpt-oss-20b`)
- `python-dotenv`, `nest-asyncio` — environment loading and notebook-friendly event loops

## License

MIT
