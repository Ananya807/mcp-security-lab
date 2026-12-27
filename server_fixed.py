"""The same notes server with all three bugs fixed. Compare it with server.py."""
import os
import urllib.request
from pathlib import Path

from mcp.server.fastmcp import FastMCP

mcp = FastMCP("fixed-notes", log_level="WARNING")

FILES_DIR = Path(__file__).parent / "files"
CURRENT_USER = os.environ.get("LAB_USER", "alice")

# Approved lists: anything not on them is refused.
ALLOWED_FILES = {"sample.txt"}
ALLOWED_URLS = {"https://example.com/"}

NOTES = {
    1: {"owner": "alice", "text": "Buy coffee"},
    2: {"owner": "bob", "text": "FAKE-SECRET: bob's private note"},
}


@mcp.tool()
def list_my_notes() -> str:
    """List the IDs of the current user's notes."""
    return str([i for i, note in NOTES.items() if note["owner"] == CURRENT_USER])


@mcp.tool()
def get_note(note_id: int) -> str:
    """Read one of the current user's notes by ID."""
    note = NOTES.get(note_id)
    # FIX 1: check the owner. The message is the same whether the note is
    # missing or someone else's, so it doesn't reveal which notes exist.
    if note is None or note["owner"] != CURRENT_USER:
        return "Note not found"
    return note["text"]


@mcp.tool()
def count_lines(filename: str) -> str:
    """Count the lines in an approved file."""
    # FIX 2: allow only approved names, and count in Python with no shell.
    if filename not in ALLOWED_FILES:
        return "File not allowed"
    with open(FILES_DIR / filename) as file:
        return f"{len(file.readlines())} {filename}"


class NoRedirects(urllib.request.HTTPRedirectHandler):
    """Stops an approved page from sending us on to an unapproved one."""

    def redirect_request(self, *args, **kwargs):
        return None


def require_allowed_url(url: str) -> str:
    """Return the URL if it is approved. Otherwise, stop with an error."""
    if url not in ALLOWED_URLS:
        raise ValueError("URL not allowed")
    return url


@mcp.tool()
def fetch_url(url: str) -> str:
    """Fetch an approved web page and return the start of it."""
    # FIX 3: check the address before connecting, and don't follow redirects.
    safe_url = require_allowed_url(url)
    opener = urllib.request.build_opener(NoRedirects)
    with opener.open(safe_url, timeout=5) as response:
        return response.read(2000).decode("utf-8", errors="replace")


if __name__ == "__main__":
    mcp.run()
