# Memgraph Agent Skills

Agent Skills that teach coding agents to work with the Memgraph graph database:
Cypher, data modeling, indexes, algorithms, query modules, Lab styling and
GraphRAG. Users install them as the `memgraph` plugin (Claude Code, Codex) or
with `npx skills add memgraph/skills`; see the README.

This file is for agents changing this repository. To use Memgraph in a
project, install the skills instead.

## Layout

- `skills/<name>/SKILL.md`: one skill per folder, following the
  [Agent Skills specification](https://agentskills.io/specification). The
  frontmatter `name` matches the folder name, and `description` says what the
  skill does and when to use it; agents load a skill from its description
  alone, so name the requests that should trigger it.
- `skills/<name>/references/`: longer material the skill links to and the
  agent reads only when needed. `skills/<name>/scripts/`: scripts the skill
  runs.
- `.claude-plugin/plugin.json` and `.codex-plugin/plugin.json`: the `memgraph`
  plugin, with every skill and the two MCP servers (Memgraph docs and
  Memgraph). `.cursor-plugin/plugin.json` is the same plugin for Cursor. Keep
  the `version` equal in all three.
- `.lab-plugin/`, `.lens-plugin/`, `.lore-plugin/`: skill sets for Memgraph
  Lab, Lens and Lore. Each lists its skills by path, so a new skill reaches
  those products only if you add it to their list.
- `README.md`: the install steps and the skills table.

## Make a change

- Check every Memgraph fact a skill states (syntax, procedure names, flags,
  defaults, output) against the current docs at
  [memgraph.com/docs](https://memgraph.com/docs) (add `.md` to a page URL for
  Markdown) or by running it on the pinned `memgraph/memgraph-mage` image.
  Agents follow a skill literally, so a wrong line becomes wrong code.
- Link to docs pages instead of copying long reference material that changes
  between releases.
- A new skill gets a row in the README's skills table.
- When a change should reach plugin users, bump the patch `version` in
  `.claude-plugin/plugin.json`, `.codex-plugin/plugin.json` and
  `.cursor-plugin/plugin.json`.
- Leave the Docker image tags and the `mcp-memgraph` pin to the weekly
  `bump-version-pins` workflow, which also bumps the plugin version.

## Validate

```bash
uv sync
uv run skills-ref validate skills/<skill-directory>
```

CI runs the same check on every skill for each pull request.
