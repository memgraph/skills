---
name: memgraph-zero-start
description: >-
  Get a new user started with Memgraph Zero: run MemGQL, the federated GQL
  query engine, next to Memgraph in Docker, connect with mgconsole on Bolt
  port 7688, insert a small graph and run the first GQL queries, then point to
  the docs for connecting other data sources. Use when the user asks to get
  started with Memgraph Zero or MemGQL, try federated GQL or Zero ETL locally,
  or run MemGQL in Docker for the first time.
compatibility: Docker and mgconsole. Needs internet access to pull the images.
metadata:
  version: "0.0.1"
  author: memgraph
---

# Get started with Memgraph Zero (MemGQL)

Memgraph Zero queries data where it lives, without ETL. Its first component is
MemGQL, a federated GQL (ISO/IEC 39075) query engine. MemGQL translates GQL
into each backend's own language and runs it there. Clients connect over Bolt
on port 7688 with any Bolt-compatible driver.

This skill follows the
[MemGQL quick start](https://memgraph.com/docs/memgraph-zero/memgql/quick-start.md).
If a step fails or the user wants more, read that page; it is the source of
truth and changes between releases.

## Before you start

- Check that Docker is running: `docker info`.
- Check that `mgconsole` is installed: `mgconsole --version`. If it isn't, see
  the `memgraph-mgconsole-cli` skill or <https://github.com/memgraph/mgconsole>.
- MemGQL uses port 7688 and Memgraph uses 7687. If either is taken, tell the
  user and ask before you change a port.

## 1. Start Memgraph and MemGQL

Create a network, so MemGQL can reach Memgraph by container name:

```bash
docker network create memgql-net
```

Start Memgraph:

```bash
docker run -d --rm \
    --name memgraph-dev \
    --network memgql-net \
    -p 7687:7687 \
    memgraph/memgraph-mage:3.14.0
```

Start MemGQL. It runs in the foreground, so use a second terminal or run it in
the background:

```bash
docker run --rm \
    --name memgql \
    --network memgql-net \
    --stop-timeout 2 \
    -p 7688:7688 \
    --env CONNECTOR_TYPE=memgraph-gql \
    --env MEMGRAPH_URI=memgraph-dev:7687 \
    memgraph/memgql:latest
```

`CONNECTOR_TYPE=memgraph-gql` translates GQL to Cypher for Memgraph. The
default, `memgraph`, passes queries through without translation.

MemGQL sends anonymous usage data to Memgraph. To turn that off, add
`--telemetry-enabled=false` after the image name. See
[Telemetry](https://memgraph.com/docs/memgraph-zero/memgql/telemetry.md).

## 2. Connect

```bash
mgconsole --port 7688
```

## 3. Insert a small graph

GQL creates data with `INSERT`:

```gql
INSERT
  (lana:Developer {name: "Lana", level: "senior", yoe: 12}),
  (marco:Developer {name: "Marco", level: "mid", yoe: 5}),
  (rs:Language {name: "Rust", releaseYear: 2010}),
  (ts:Language {name: "TypeScript", releaseYear: 2012}),
  (lana)-[:WRITES {since: 2018}]->(rs),
  (marco)-[:WRITES {since: 2022}]->(ts),
  (lana)-[:MENTORS]->(marco);
```

## 4. Run the first queries

```gql
MATCH () RETURN count(*);

MATCH (d:Developer WHERE d.yoe > 8) RETURN d.name, d.level;

MATCH (:Developer)-[w:WRITES]->(lang:Language) RETURN lang.name, w.since;

MATCH (d:Developer {name: "Lana"})-[:MENTORS]->{1,3}(mentee:Developer) RETURN mentee.name;
```

The second query filters with `WHERE` inside the pattern, and the last one
uses a quantified path pattern (`{1,3}`). Both are GQL syntax.

MemGQL parses GQL by default and also speaks Cypher. To run one statement as
Cypher, prefix it with `CYPHER`; to switch the session, run
`SET SESSION LANGUAGE CYPHER;`.

## 5. What next

Ask the user what they want to do, then read the matching docs page (add `.md`
to a docs URL for Markdown):

| Goal | Page |
|------|------|
| Connect PostgreSQL, ClickHouse, DuckDB, Iceberg, Neo4j and other sources | <https://memgraph.com/docs/memgraph-zero/memgql/connect> |
| Declare backends and graphs in one schema file | <https://memgraph.com/docs/memgraph-zero/memgql/schema-file> |
| Query several graphs and backends in one query | <https://memgraph.com/docs/memgraph-zero/memgql/multiple-graphs> |
| Check which GQL features and settings are supported | <https://memgraph.com/docs/memgraph-zero/memgql/reference> |
| Run the full Docker Compose setup, with Lab and the MCP server | <https://memgraph.com/docs/memgraph-zero/memgql/complete> |

To see what MemGQL is connected to, run `SHOW CONNECTORS;`, `SHOW GRAPHS;` and
`SHOW SCHEMA;`.

## Clean up

```bash
docker stop memgql memgraph-dev
docker network rm memgql-net
```
