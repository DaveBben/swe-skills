# Long-form ADR

Adds two sections to the short form when fuller context matters (hazards, incidents, or cross-system boundary shifts):
* **The problem:** the concrete incident, constraint or workload that forced a decision (with numbers).
* **What it buys:** the measurable improvement, operational safety or reversibility gained.

```markdown
# Protect the add-on pool with a concurrency cap, not a timeout

**Decision:** Previews makes at most one render call at a time per editor tab and keeps a soft site-wide cap. It does not rely on a timeout, because a timeout cannot bound concurrent pool usage.

**Detector:** `tests/test_render.py::test_one_render_per_tab` asserts one call per `/render`, rejection over the cap, and TTL recovery of a leaked slot. No test asserts the cap number yet.

## Alternatives rejected
- A timeout: already 30 s, and it bounds one call rather than concurrency.
- Abandon the thread after a deadline: the network call still holds a pool worker (agent note).
- A strict global limit in cache: the cache has no atomic counter; Redis is deferred past beta.

## The problem
Every add-on shares `ADDON_HOST_WORKERS` threads (default 5), and each live preview render blocks one. Multiple editors typing at once saturated the pool and took the site down.

## What it buys
Load drops to roughly one call per active editor with no new dependencies, and `PREVIEWS_ENABLED` can disable it immediately.

## What it gives up
- The site-wide limit is soft and can briefly exceed the cap.
- A single call can still hold a worker for up to 30 s; measure real editor concurrency before general rollout to decide whether Redis is needed.

**Story:** #41.
```
