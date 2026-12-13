# What happens when a receipt goes missing?

A customer and two orders enter a PostgreSQL delivery queue twice. Eight concurrent worker requests compete for the orders. One simulated write succeeds just before the worker loses its receipt. The other fails before the write. The test recovers the first by expiring its lease and the second by simulating two operator clicks.

[Read the results](crm/results.json) · [Inspect the queue](crm/schema.sql) · [Read the checks](crm/test.mjs)

## Run the example

Use Node.js 22 or later and PostgreSQL 17 on macOS or Linux as a non-root user. Set PG_BIN to the directory containing initdb, pg_ctl and postgres. On Apple Silicon the optional packaged binary is used by default.

1. Run `npm ci --ignore-scripts` here.
2. Run `node crm/run.mjs` here.
3. Expect 12 checks and three distinct simulated destination records. The test rewrites crm/results.json.

The test creates its own temporary cluster with a private Unix socket and no TCP listener. It removes that cluster when done. It uses synthetic IDs and never contacts a CRM.

## What the example proves

The queue prevents concurrent claims on the same active delivery. A new attempt supersedes an expired one. A stale worker cannot mark that new attempt as failed. The review view exposes the failure and a conditional update prevents two clicks from scheduling two retries.

The destination is an in-memory map with unique external IDs. This is a necessary assumption for the lost-receipt example. A real CRM would need a suitable upsert, an idempotency key or explicit reconciliation before repeating a write. A local queue alone cannot guarantee that a remote create happens once.

This AI-assisted demonstration simulates lease expiry, not an actual process crash. It does not include a production retry scheduler, UI, real CRM calls or a load test.
