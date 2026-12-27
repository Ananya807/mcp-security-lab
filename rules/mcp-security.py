"""Test cases for mcp-security.yaml. Semgrep reads this file; nobody runs it.

"ruleid" means the rule must warn on the next line. "ok" means it must not.
"""
import os
import shlex
import subprocess
import urllib.request

import requests


@mcp.tool()
def shell_bad(filename: str) -> str:
    # ruleid: mcp-command-injection
    return subprocess.run(f"wc -l {filename}", shell=True).stdout


@mcp.tool()
def shell_bad_two_steps(filename: str = "a.txt") -> str:
    command = "wc -l " + filename
    # ruleid: mcp-command-injection
    os.system(command)


@mcp.tool()
async def shell_bad_async(filename: str) -> str:
    # ruleid: mcp-command-injection
    return subprocess.run(f"wc -l {filename}", shell=True).stdout


@mcp.tool()
def shell_ok_list(filename: str) -> str:
    # ok: mcp-command-injection
    return subprocess.run(["wc", "-l", "--", filename]).stdout


@mcp.tool()
def shell_ok_fixed_command(filename: str) -> str:
    # ok: mcp-command-injection
    return subprocess.run("ls | wc -l", shell=True).stdout


@mcp.tool()
def shell_ok_quoted(filename: str) -> str:
    # ok: mcp-command-injection
    return subprocess.run(f"wc -l {shlex.quote(filename)}", shell=True).stdout


@mcp.tool()
def fetch_bad(url: str) -> str:
    # ruleid: mcp-ssrf
    return urllib.request.urlopen(url, timeout=5).read()


@mcp.tool()
def fetch_bad_requests(host: str) -> str:
    # ruleid: mcp-ssrf
    return requests.get(f"https://{host}/status").text


@mcp.tool()
def fetch_ok_fixed_address(url: str) -> str:
    # ok: mcp-ssrf
    return requests.get("https://example.com/status").text


@mcp.tool()
def fetch_ok_checked(url: str) -> str:
    safe_url = require_allowed_url(url)
    # ok: mcp-ssrf
    return urllib.request.urlopen(safe_url, timeout=5).read()


# ruleid: mcp-missing-owner-check
@mcp.tool()
def note_bad(note_id: int) -> str:
    note = NOTES.get(note_id)
    return note["text"]


# ok: mcp-missing-owner-check
@mcp.tool()
def note_ok(note_id: int) -> str:
    note = NOTES.get(note_id)
    if note is None or note["owner"] != CURRENT_USER:
        return "Note not found"
    return note["text"]
