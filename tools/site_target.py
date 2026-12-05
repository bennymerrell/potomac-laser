#!/usr/bin/env python3
"""Resolve which WordPress site this checkout writes to, and refuse a mismatch.

The line of work comes from the branch: `main` -> live, `staging` -> staging. Any other
branch belongs to whichever of the two it descends from (a branch off staging is staging
work until staging is merged into main).

Two routes reach a site, and at least one must reach this line's site:
- MCP: the checkout's gitignored `.mcp.json` configures the line's Novamira server, pointed
  at the line's host. Configuring the other line's server is refused on either line.
- CLI: a `novamira` CLI profile whose siteUrl is the line's host. CLI profiles are
  machine-wide, so every checkout sees all of them: on the staging line a profile for the
  LIVE host is refused (staging work must have no route to live); on the live line a
  staging profile is only a warning (a stray write to staging harms nobody).

Usage:
  tools/site_target.py                 # print the target as JSON; exit 1 on any mismatch
  tools/site_target.py --home <url>    # also check a home_url() read back from WordPress
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path
from urllib.parse import urlparse


class TargetError(Exception):
    pass


def _git(root: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True)


def _first_ref(root: Path, *names: str) -> str | None:
    for name in names:
        if _git(root, "rev-parse", "--verify", "--quiet", name).returncode == 0:
            return name
    return None


def _is_ancestor(root: Path, ancestor: str, descendant: str) -> bool:
    return _git(root, "merge-base", "--is-ancestor", ancestor, descendant).returncode == 0


def resolve_line(root: Path, branch: str, targets: dict) -> str:
    """Return the target key ('live' / 'staging') this branch belongs to."""
    for key, target in targets.items():
        if branch == target["branch"]:
            return key
    staging = _first_ref(root, targets["staging"]["branch"], "origin/" + targets["staging"]["branch"])
    main = _first_ref(root, targets["live"]["branch"], "origin/" + targets["live"]["branch"])
    if staging and _is_ancestor(root, staging, "HEAD") and not (main and _is_ancestor(root, staging, main)):
        return "staging"
    return "live"


def _host(url: str) -> str:
    host = (urlparse(url).hostname or "").lower()
    return host


def check(
    targets: dict, line: str, mcp_servers: dict, cli_profiles: list | None = None, home: str | None = None
) -> dict:
    """Validate both routes against the resolved line; return the line's usable routes."""
    target = targets[line]
    host = _host(target["site_url"])
    warnings: list[str] = []

    others = [t["server"] for k, t in targets.items() if k != line and t["server"] in mcp_servers]
    if others:
        raise TargetError(
            f"this is {line} work, but .mcp.json also configures {', '.join(others)}; "
            f"remove it so a {line} session cannot reach the other site"
        )
    mcp = None
    server = mcp_servers.get(target["server"])
    if server is not None:
        api_url = (server.get("env") or {}).get("WP_API_URL", "")
        if _host(api_url) != host:
            raise TargetError(
                f"{target['server']} points at {api_url or '(no WP_API_URL)'}, expected {target['site_url']}"
            )
        mcp = {"server": target["server"], "tool": f"mcp__{target['server']}__mcp-adapter-execute-ability"}

    cli = None
    for profile in cli_profiles or []:
        p_host = _host(profile.get("siteUrl", ""))
        other = next((k for k, t in targets.items() if k != line and _host(t["site_url"]) == p_host), None)
        if other == "live":
            raise TargetError(
                f"this is {line} work, but the novamira CLI is logged in to the live site "
                f"(profile {profile.get('name')}); log it out before staging work"
            )
        if other:
            warnings.append(f"novamira CLI profile {profile.get('name')} reaches the {other} site; always pass --site")
        if p_host == host:
            cli = {"site": profile["name"], "command": f"novamira --site {profile['name']}"}

    if mcp is None and cli is None:
        raise TargetError(
            f"no route to {target['site_url']}: .mcp.json lacks {target['server']} and the novamira CLI "
            f"has no profile for it (novamira auth login '{target['site_url']}/' --name {target['cli_site']})"
        )
    if home is not None and _host(home) != host:
        raise TargetError(f"WordPress reports home_url {home}, expected {target['site_url']}; wrong site, stop")
    return {"line": line, "site_url": target["site_url"], "mcp": mcp, "cli": cli, "warnings": warnings}


def cli_profiles() -> list:
    """The novamira CLI's site profiles; empty when the CLI is not installed."""
    try:
        out = subprocess.run(["novamira", "sites", "list", "--json"], capture_output=True, text=True, timeout=60)
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return []
    if out.returncode != 0:
        raise TargetError(f"novamira sites list failed: {out.stderr.strip() or out.stdout.strip()}")
    return json.loads(out.stdout).get("data", [])


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--home", help="home_url() as returned by the connected WordPress site")
    args = parser.parse_args(argv)

    top = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True)
    if top.returncode != 0:
        print("site_target: not inside a git checkout", file=sys.stderr)
        return 1
    root = Path(top.stdout.strip())
    try:
        targets = json.loads((root / "site-targets.json").read_text())["targets"]
        mcp_path = root / ".mcp.json"
        servers = json.loads(mcp_path.read_text()).get("mcpServers", {}) if mcp_path.exists() else {}
        branch = _git(root, "rev-parse", "--abbrev-ref", "HEAD").stdout.strip()
        result = check(targets, resolve_line(root, branch, targets), servers, cli_profiles(), args.home)
    except TargetError as exc:
        print(f"site_target: {exc}", file=sys.stderr)
        return 1
    print(json.dumps({"branch": branch, **result}, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
