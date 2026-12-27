# MCP Security Lab

A deliberately vulnerable MCP server, with proofs of concept that confirm each bug.

**Warning:** for local learning only. Do not deploy it or connect it to an AI client you use for real work. All secrets in it are fake.

| Tool | Vulnerability | CWE |
|---|---|---|
| `get_note` | Broken authorization | CWE-639 |
| `count_lines` | Command injection | CWE-78 |
| `fetch_url` | Server-side request forgery (SSRF) | CWE-918 |

## Run it

Needs Python 3.10 or newer, on macOS or Linux.

    python3 -m venv .venv
    .venv/bin/pip install -r requirements.txt
    .venv/bin/python poc.py

## Scan it

Three custom Semgrep rules in `rules/` look for these bugs in Python MCP servers.

    semgrep scan --metrics=off --config rules/mcp-security.yaml server.py
    semgrep --test rules/

The first command should report 3 findings. The second checks the rules against safe and unsafe examples.

Known limits: the rules can miss inputs passed in unusual ways, and the owner check rule only recognizes a direct `record["owner"]` check. Every finding needs a manual review.

## The fixed version

`server_fixed.py` has the same tools with all three bugs fixed. Run the same attacks against it:

    .venv/bin/python poc.py server_fixed.py

It should end with `0 of 3 vulnerabilities confirmed`.
