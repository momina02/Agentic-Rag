"""
Import the finished tools and show what each one returns.

The implementations live in utils/tools.py. In 3-basic-agent.py these same
functions get handed to an LLM as tools.
"""

from utils.tools import grep, list_files, read_file, read_lines, list_headings

# --------------------------------------------------------------
# Tool 1: list_files. Discover what's in the notes folder.
# --------------------------------------------------------------

print("Files in notes/:")
for f in list_files():
    print(f"  {f}")


# --------------------------------------------------------------
# Tool 2: grep. Find lines matching a pattern across all files.
# --------------------------------------------------------------

print("\nGrep for 'kali linux':")
for hit in grep("kali linux"):
    print(f"  {hit}")


# --------------------------------------------------------------
# Tool 3: read_file. Pull the full body of one file.
# --------------------------------------------------------------

print("\nFirst 200 chars of 06-web-application-hacking.md:")
print(read_file("06-web-application-hacking.md")[:200])


# --------------------------------------------------------------
# Tool 4: read_lines. Pull a range of lines from a file.
# --------------------------------------------------------------
print("\nLines 10-20 of 06-web-application-hacking.md:")
for line in read_lines("06-web-application-hacking.md", 10, 20):
    print(f"  {line}")


# --------------------------------------------------------------
# Tool 5: list_headings. List all headings in a file.
# --------------------------------------------------------------
print("\nHeadings in 06-web-application-hacking.md:")
for heading in list_headings("06-web-application-hacking.md"):
    print(f"  {heading}")