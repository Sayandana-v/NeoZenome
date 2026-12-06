from fastapi import Request
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)
app_state = {}
import asyncio
from contextlib import asynccontextmanager
from typing import Any

from fastapi import FastAPI, HTTPException, status
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from app.core.config import get_settings
from app.cypher import queries
from app.database.canonical_store import canonical_store
from app.database.neo4j import neo4j_manager
from app.routers import canonical, graph, imports, nodes, relationships, versions
from app.services.canonical_projection import CanonicalProjectionWorker
from app.utils.logging import get_logger

logger = get_logger(__name__)
settings = get_settings()
projection_worker = CanonicalProjectionWorker(canonical_store, neo4j_manager, settings)


async def _canonical_projection_loop() -> None:
    while True:
        try:
            if canonical_store.pool is not None:
                await projection_worker.run_once()
        except asyncio.CancelledError:
            raise
        except Exception:
            logger.exception("Canonical projection poll failed")
        await asyncio.sleep(5)

@asynccontextmanager
async def lifespan(_: FastAPI):
    # Initialize the Neo4j connection pool
    logger.info("Initializing Neo4j connection pool...")
    neo4j_manager.init_driver(settings)
    
    # Automatically create uniqueness constraints and range indexes
    logger.info("Creating uniqueness constraints and indexes...")
    try:
        async with neo4j_manager.get_session() as session:
            await session.execute_write(queries.create_constraints_and_indexes)
        logger.info("Database constraints and indexes initialized successfully.")
    except Exception:
        logger.exception("Failed to initialize database constraints and indexes")

    try:
        await canonical_store.initialize(settings.database_url)
    except Exception:
        logger.exception("Canonical PostgreSQL store is unavailable; canonical routes will return 503")

    projection_task = asyncio.create_task(_canonical_projection_loop())
    try:
        yield
    finally:
        projection_task.cancel()
        try:
            await projection_task
        except asyncio.CancelledError:
            pass

        logger.info("Closing KG database connections...")
        await neo4j_manager.close()
        await canonical_store.close()

app = FastAPI(
    title="AI-RxOS Graph Service",
    description="Core graph CRUD, Cypher execution, and traversal — the Knowledge Graph context's system of record (backs the Graph, Entity Resolution, and Ontology services).",
    version="0.1.0",
    lifespan=lifespan,
    state={},
)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# Wire modern API routers under /api/v1/graph path prefix
app.include_router(nodes.router, prefix="/api/v1/graph")
app.include_router(relationships.router, prefix="/api/v1/graph")
app.include_router(graph.router, prefix="/api/v1/graph")
app.include_router(imports.router, prefix="/api/v1/graph")
app.include_router(versions.router, prefix="/api/v1/graph")
app.include_router(canonical.router)

# Legacy compatibility schemas & routes
class CypherQuery(BaseModel):
    query: str
    parameters: dict[str, Any] = {}

@app.post("/api/v1/graph/query", tags=["Legacy Compatibility"])
async def run_cypher(_: CypherQuery) -> dict[str, list[dict[str, Any]]]:
    """The legacy arbitrary-Cypher surface is disabled to prevent scope bypass."""
    raise HTTPException(
        status_code=status.HTTP_410_GONE,
        detail="arbitrary Cypher execution is disabled; use scoped graph APIs",
    )

# Health routes with rate limiting
@app.get("/healthz", tags=["Health"])
@limiter.limit("100/minute")
def healthz(request: Request) -> dict[str, str]:
    return {"status": "ok", "service": "kg"}


@app.get("/readyz", tags=["Health"])
@limiter.limit("100/minute")
async def readyz(request: Request) -> JSONResponse:
    dependencies: dict[str, dict[str, str]] = {}
    ready = True

    if canonical_store.pool is None:
        ready = False
        dependencies["postgresql"] = {
            "status": "unavailable",
            "detail": "canonical PostgreSQL pool is not initialized",
        }
    else:
        try:
            async with canonical_store.pool.acquire() as conn:
                await conn.fetchval("SELECT 1")
            dependencies["postgresql"] = {"status": "ok"}
        except Exception as exc:
            ready = False
            dependencies["postgresql"] = {
                "status": "unavailable",
                "detail": type(exc).__name__,
            }

    if neo4j_manager.driver is None:
        ready = False
        dependencies["neo4j"] = {
            "status": "unavailable",
            "detail": "Neo4j driver is not initialized",
        }
    else:
        try:
            await asyncio.wait_for(neo4j_manager.driver.verify_connectivity(), timeout=2.0)
            dependencies["neo4j"] = {"status": "ok"}
        except Exception as exc:
            ready = False
            dependencies["neo4j"] = {
                "status": "unavailable",
                "detail": type(exc).__name__,
            }

    return JSONResponse(
        status_code=200 if ready else 503,
        content={
            "status": "ready" if ready else "not_ready",
            "ready": ready,
            "service": "kg",
            "dependencies": dependencies,
        },
    )

@app.get("/health", tags=["Health"])
@limiter.limit("100/minute")
def health(request: Request) -> dict[str, str]:
    return {"status": "ok", "service": "kg"}

@app.get("/api/v1/graph/health", tags=["Health"])
@limiter.limit("100/minute")
def api_health(request: Request) -> dict[str, str]:
    return {"status": "ok", "service": "kg"}



