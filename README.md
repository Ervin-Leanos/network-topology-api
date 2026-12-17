# Network Topology & Infrastructure Monitoring API

I built a containerized FastAPI application to inventory homelab devices
and map hosting relationships between infrastructure resources. It combines
ICMP discovery with Proxmox and Docker data and stores device records,
topology, and sync history in PostgreSQL.

## Verify the database demo

From the repository root, run:

```bash
docker compose --env-file .env.example \
  -p topology-portfolio-test -f compose.migrations.yaml \
  run --rm migrations upgrade head
```

The command starts an isolated PostgreSQL 16 instance and applies four
Alembic migrations. The `demo/seed.sql` file provides one synthetic device.
In a separate local API test, `/health` and `/database/devices` both returned
HTTP 200 against the fresh demo database.
