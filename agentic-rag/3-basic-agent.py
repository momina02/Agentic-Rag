"""
Basic Agentic RAG: a Pydantic AI agent with five tools (list_files, grep,
read_file, read_lines, list_headings).
The agent picks tools to call iteratively until it has enough context to answer.
No vector database, no embeddings, no chunking. Just an LLM that knows how to grep.

More info: https://ai.pydantic.dev/agents/
"""

from pydantic_ai import Agent
import nest_asyncio
from dotenv import load_dotenv

from utils.tools import grep, list_files, read_file, read_lines, list_headings

load_dotenv()
nest_asyncio.apply()

# --------------------------------------------------------------
# Step 1: Define the agent
# --------------------------------------------------------------

agent = Agent(
    "groq:openai/gpt-oss-20b",
    tools=[list_files, grep, read_file, read_lines, list_headings],
    instructions=(
        "Search notes with list_files, grep, read_file, read_lines, list_headings. Cite files. "
        "If evidence is missing, say so."
    ),
)


# --------------------------------------------------------------
# Step 2: Ask a needle-in-haystack question
# --------------------------------------------------------------

if __name__ == "__main__":
    question = "Does kali linux comes preinstalled?"

    result = agent.run_sync(question)

    print(f"\nQ: {question}\n")
    print("A:", result.output)
    print(f"\nUsage: {result.usage()}")
