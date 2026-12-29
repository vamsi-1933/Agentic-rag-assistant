# LLM Routing and Caching

## LLM routing
Routing sends simple tasks to cheap models and complex tasks to strong models. This reduces cost while maintaining quality for hard queries.

## Routing policies
- Always-Cheap: always use the cheapest model
- Always-Strong: always use the strongest model
- Auto-Router: classify intent and choose the cheapest model that can handle the task

## Caching
Exact caching stores responses keyed by normalized prompt hash. Semantic caching stores responses keyed by embedding similarity. Cache hits return in milliseconds at zero cost.

## Cache invalidation
Use a TTL to expire cached responses. Never cache failed responses.

## Observability
Log route, model, latency, cost, and cache status for every request.