# Weather API

A production-ready HTTP API built with FastAPI that fetches current weather data for a city using the [Weatherstack API](https://weatherstack.com/).

## Architecture

```
Client -> Nginx (reverse proxy, :80) -> FastAPI/Uvicorn (async, :8000) -> Redis (cache)
                                                                       -> Weatherstack API
```

**Key components:**

- **Nginx** -- reverse proxy and entry point. Supports horizontal scaling via `docker compose up --scale app=N`.
- **FastAPI + Uvicorn** -- async Python web framework with non-blocking I/O throughout.
- **Redis** -- shared cache with connection pooling. Avoids redundant API calls and works across multiple app instances.
- **Weatherstack** -- upstream weather data provider.

## Quickstart

### 1. Clone and configure

```bash
git clone <repo-url> && cd weather-app
cp .env.example .env
```

Edit `.env` and set your Weatherstack API key:

```
WEATHERSTACK_API_KEY=your_api_key_here
```

Get a free API key at: https://weatherstack.com/signup/free

### 2. Run with Docker

```bash
docker compose up --build
```

The API is available at `http://localhost/weather`.

### 3. Try it

```bash
curl "http://localhost/weather?city=London"
```

Response:

```json
{
  "city": "London",
  "country": "United Kingdom",
  "temperature_c": 8,
  "feels_like_c": 6,
  "humidity": 72,
  "wind_speed_kmh": 13,
  "wind_direction": "SW",
  "pressure_mb": 1012,
  "description": "Partly cloudy",
  "observation_time": "02:30 PM"
}
```

### 4. Scale horizontally

```bash
docker compose up --scale app=3
```

This starts 3 app instances behind Nginx. All share the same Redis cache.

## Local Development (without Docker)

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Start a local Redis (e.g. `docker run -p 6379:6379 redis:7-alpine`), then:

```bash
uvicorn app.main:app --reload
```

API docs at: http://localhost:8000/docs

## Configuration

All values are read from the `.env` file. See `.env.example` for the full list.

| Variable | Description |
|---|---|
| `WEATHERSTACK_API_KEY` | Your Weatherstack API key |
| `WEATHERSTACK_BASE_URL` | Weatherstack API base URL |
| `REDIS_HOST` | Redis server hostname |
| `REDIS_PORT` | Redis server port |
| `REDIS_DB` | Redis database number |
| `REDIS_USERNAME` | Redis ACL username |
| `REDIS_PASSWORD` | Redis ACL password |
| `REDIS_MAX_CONNECTIONS` | Redis connection pool size |
| `CACHE_TTL_SECONDS` | Cache time-to-live in seconds |
| `HTTP_CLIENT_TIMEOUT` | Timeout for upstream HTTP calls in seconds |

## Design Patterns

| Pattern | Where | Why |
|---|---|---|
| **Repository** | `CacheRepository` protocol | Abstracts cache backend; swap Redis for in-memory without changing business logic |
| **Dependency Injection** | FastAPI `Depends()` | Endpoints receive services via DI, making them testable and decoupled |
| **Adapter** | `WeatherstackClient` | Translates external API responses into internal domain models |
| **Singleton** | Redis connection pool | One pool created at startup, shared across all requests |
| **Factory** | `redis_connection_pool()` | Centralizes pool creation and configuration |
| **Strategy** | `CacheRepository` protocol | Cache backend can be swapped at configuration time (Redis, in-memory, etc.) |
| **Context Manager** | `redis_connection_pool()` | Guarantees resource cleanup via `async with` / `try/finally` |

## Assumptions and Trade-offs

- **Free-tier Weatherstack**: The free plan only supports HTTP (not HTTPS) and has a 100 requests/month limit. The default cache TTL of 5 minutes mitigates quota consumption.
- **Single endpoint**: The task scope is intentionally small. The architecture supports adding more endpoints without structural changes.
- **No authentication**: The API is open. In production, you would add API key validation or OAuth.

## Production Improvements

Given more time, I would add:

- **Redis Cluster / Sentinel** for high-availability caching and automatic failover
- **Health check endpoint** (`GET /health`) that verifies Redis connectivity
- **Structured logging** (JSON format) for log aggregation (ELK, Datadog, etc.)
- **Rate limiting** at the Nginx level to protect the upstream API quota
- **Prometheus metrics** (`/metrics` endpoint) for monitoring request latency, cache hit rates, and error rates
- **CI/CD pipeline** with linting (ruff), type checking (mypy), and automated tests
- **API versioning** (`/v1/weather`) for backward-compatible evolution
- **Circuit breaker** pattern for Weatherstack calls to handle sustained upstream failures gracefully
- **Kubernetes deployment** with HorizontalPodAutoscaler for production-grade auto-scaling
