"""A deliberately vulnerable MCP server. For local learning only.

Never deploy this or connect it to an AI client you use for real work.
Each bug is marked VULN so it can be matched to a write-up and a scanner rule.
"""
import os
import subprocess
import urllib.request
from pathlib import Path

from mcp.server.fastmcp import FastMCP

mcp = FastMCP("vulnerable-notes", log_level="WARNING")

FILES_DIR = Path(__file__).parent / "files"

# The logged-in user. The person starting the server sets it, not the AI model.
CURRENT_USER = os.environ.get("LAB_USER", "alice")

NOTES = {
    1: {"owner": "alice", "text": "Buy coffee"},
    2: {"owner": "bob", "text": "FAKE-SECRET: bob's private note"},
}


@mcp.tool()
def list_my_notes() -> str:
    """List the IDs of the current user's notes."""
    # Safe: filters by owner. Compare this with get_note below.
    return str([i for i, note in NOTES.items() if note["owner"] == CURRENT_USER])


@mcp.tool()
def get_note(note_id: int) -> str:
    """Read a note by ID."""
    note = NOTES.get(note_id)
    if note is None:
        return "Note not found"
    # VULN 1, broken authorization (CWE-639): never checks note["owner"].
    return note["text"]


@mcp.tool()
def count_lines(filename: str) -> str:
    """Count the lines in a file from the files folder."""
    # VULN 2, command injection (CWE-78): input goes straight into a shell.
    result = subprocess.run(
        f"wc -l {filename}",
        shell=True,
        cwd=FILES_DIR,
        capture_output=True,
        text=True,
        timeout=5,
    )
    return result.stdout + result.stderr


@mcp.tool()
def fetch_url(url: str) -> str:
    """Fetch a web page and return the start of it."""
    # VULN 3, SSRF (CWE-918): any URL is allowed, including internal addresses.
    with urllib.request.urlopen(url, timeout=5) as response:
        return response.read(2000).decode("utf-8", errors="replace")


if __name__ == "__main__":
    mcp.run()
