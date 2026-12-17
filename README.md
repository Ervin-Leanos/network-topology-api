# Network Topology & Infrastructure Monitoring API

I built a containerized Python API to inventory devices and infrastructure
in my homelab. It combines ICMP discovery with Proxmox and Docker data
and maps hosting relationships between infrastructure resources.

## How it works

- Discovery and adapters collect device, virtualization, and container data.
- A topology builder represents infrastructure as nodes and hosting relationships.
- PostgreSQL stores device inventory, topology, and synchronization history.
- A background worker refreshes the inventory every five minutes in my homelab deployment.

## Verify the database setup

Requires Docker with Docker Compose. From the project root, run:

```bash
docker compose --env-file .env.example \
  -p topology-portfolio-test -f compose.migrations.yaml \
  run --rm migrations upgrade head
```

This starts an isolated PostgreSQL 16 instance and applies four Alembic
migrations. The command verifies the database schema. The API and
discovery worker have separate startup requirements.

To stop the test project:

```bash
docker compose --env-file .env.example \
  -p topology-portfolio-test -f compose.migrations.yaml down
```

## Sample data and API verification

The `demo/seed.sql` file adds one synthetic device for demonstrations.
In a local smoke test against the fresh PostgreSQL database,
`GET /health` and `GET /database/devices` both returned HTTP 200.
