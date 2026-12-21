"""Check the repository layout: skills/<product>/<name>/SKILL.md, bundles and plugin manifests."""

import json
import re
import sys
from pathlib import Path

errors = []
skills = sorted(p.parent for p in Path("skills").glob("*/*/SKILL.md"))

for stray in Path("skills").glob("*/SKILL.md"):
    errors.append(f"{stray}: a skill must be in skills/<product>/<name>/")

names = {}
for skill in skills:
    match = re.search(r"^name:\s*(\S+)\s*$", (skill / "SKILL.md").read_text(), re.M)
    name = match.group(1) if match else None
    if name != skill.name:
        errors.append(f"{skill}: frontmatter name {name!r} differs from the folder name")
    if skill.name in names:
        errors.append(f"{skill}: the name is also used by {names[skill.name]}")
    names[skill.name] = skill
    if skill.parent.name == "zero" and not skill.name.startswith("memgraph-zero-"):
        errors.append(f"{skill}: a Zero skill's name starts with memgraph-zero-")

readme = Path("README.md").read_text()
for name in names:
    if f"| {name} |" not in readme:
        errors.append(f"README.md: no row for {name} in the skills tables")

for bundle in sorted(Path("bundles").glob("*.json")):
    for path in json.loads(bundle.read_text())["skills"]:
        if Path(path) not in skills:
            errors.append(f"{bundle}: {path} is not a skill folder")

versions = {}
for manifest in sorted([*Path(".").glob(".*-plugin/plugin.json"), *Path("skills").glob("*/.*-plugin/plugin.json")]):
    data = json.loads(manifest.read_text())
    versions[str(manifest)] = data.get("version")
    target = manifest.parent.parent / data.get("skills", "skills")
    if not any(skill.parent.resolve() == target.resolve() for skill in skills):
        errors.append(f"{manifest}: \"skills\" points at {target}, which holds no skills")
if len(set(versions.values())) > 1:
    errors.append(f"The plugin manifests don't share one version: {versions}")

if errors:
    sys.exit("\n".join(errors))
print(f"{len(skills)} skills, {len(list(Path('bundles').glob('*.json')))} bundles and {len(versions)} manifests are consistent.")
