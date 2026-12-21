"""Bump the version pins in this repo to the latest releases.

Pins:
- memgraph/memgraph-mage:X.Y.Z and memgraph/lab:X.Y.Z (Docker Hub), in skills
- mcp-memgraph==X.Y.Z (PyPI), in the plugin manifests

When any pin changes, the patch of the version all plugin manifests share is
bumped too, so plugin users receive the update. Prints a Markdown summary of the changes.
"""

import json
import re
import subprocess
import sys
import urllib.request
from pathlib import Path

PLAIN = re.compile(r"^\d+\.\d+\.\d+$")
MANIFEST_DIRS = (".claude-plugin", ".codex-plugin", ".cursor-plugin")
VERSION = re.compile(r'"version": "(\d+)\.(\d+)\.(\d+)"')


def manifests():
    """Every plugin manifest: the memgraph plugin at the root, and one plugin per product folder."""
    roots = [Path(".")] + sorted(p for p in Path("skills").iterdir() if p.is_dir())
    return [root / d / "plugin.json" for root in roots for d in MANIFEST_DIRS if (root / d / "plugin.json").exists()]


def bump_plugin_version():
    """Bump the patch of the one version all manifests share. Returns the summary lines."""
    found = manifests()
    versions = {VERSION.search(m.read_text()).groups() for m in found}
    if len(versions) != 1:
        sys.exit(f"The plugin manifests don't share one version: {sorted('.'.join(v) for v in versions)}")
    major, minor, patch = versions.pop()
    bumped = f"{major}.{minor}.{int(patch) + 1}"
    for manifest in found:
        text = manifest.read_text()
        manifest.write_text(VERSION.sub(f'"version": "{bumped}"', text, count=1))
    return [f"- `{m}`: plugin version {major}.{minor}.{patch} → {bumped}" for m in found]


def get_json(url):
    with urllib.request.urlopen(url, timeout=30) as response:
        return json.load(response)


def latest_docker_tag(repo):
    data = get_json(f"https://hub.docker.com/v2/repositories/{repo}/tags?page_size=100&ordering=last_updated")
    tags = [t["name"] for t in data["results"] if PLAIN.match(t["name"])]
    return max(tags, key=lambda v: tuple(map(int, v.split("."))))


def latest_pypi(package):
    return get_json(f"https://pypi.org/pypi/{package}/json")["info"]["version"]


def tracked_files():
    out = subprocess.run(["git", "ls-files"], capture_output=True, text=True, check=True).stdout
    return [Path(p) for p in out.splitlines() if p.endswith((".md", ".json", ".sh", ".yml", ".yaml"))]


def main():
    pins = {
        r"memgraph/memgraph-mage:(\d+\.\d+(?:\.\d+)?)\b(?!\.\d)": ("memgraph/memgraph-mage:{}", latest_docker_tag("memgraph/memgraph-mage")),
        r"memgraph/lab:(\d+\.\d+(?:\.\d+)?)\b(?!\.\d)": ("memgraph/lab:{}", latest_docker_tag("memgraph/lab")),
        r"mcp-memgraph==(\d+\.\d+\.\d+)\b": ("mcp-memgraph=={}", latest_pypi("mcp-memgraph")),
    }
    changes = []
    for path in tracked_files():
        text = path.read_text()
        new = text
        for pattern, (template, latest) in pins.items():
            for old in set(re.findall(pattern, new)):
                if old != latest:
                    changes.append(f"- `{path}`: `{template.format(old)}` → `{template.format(latest)}`")
            new = re.sub(pattern, lambda m: template.format(latest), new)
        if new != text:
            path.write_text(new)

    if not changes:
        print("All pins are up to date.", file=sys.stderr)
        return

    changes += bump_plugin_version()

    print("Bumps the version pins to the latest releases:\n")
    print("\n".join(sorted(set(changes))))
    print("\nRun the `memgraph-start` skill once against the new images before merging.")


if __name__ == "__main__":
    main()
