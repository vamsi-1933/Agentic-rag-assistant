import time
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from app.db import init_db, close_db, get_mongo_db
from app.schemas import AskRequest, AskResponse
from app.agents.graph import build_graph
from app.logger import save_trace

from fastapi.responses import JSONResponse
from fastapi import Request

graph = None


def get_graph():
    global graph
    if graph is None:
        graph = build_graph()
    return graph


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield
    await close_db()

app = FastAPI(lifespan=lifespan, redirect_slashes=False)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.exception_handler(Exception)
async def catch_all_exception(request: Request, exc: Exception):
    origin = request.headers.get("Origin")
    headers = {}
    if origin:
        headers["Access-Control-Allow-Origin"] = origin
        headers["Access-Control-Allow-Credentials"] = "true"
    return JSONResponse(
        status_code=500,
        content={"detail": f"Internal Server Error: {str(exc)}"},
        headers=headers,
    )

@app.get("/health")
async def health():
    return {"status": "ok"}


@app.post("/v1/ask", response_model=AskResponse)
async def ask(req: AskRequest):
    start = time.perf_counter()
    state = get_graph().invoke({"question": req.question, "rewrite_count": 0})
    latency_ms = round((time.perf_counter() - start) * 1000, 1)

    trace_id = await save_trace(req.question, state, latency_ms)

    return AskResponse(
        trace_id=trace_id,
        answer=state.get("answer", ""),
        citations=state.get("citations", []),
        verified=state.get("verified", False),
        latency_ms=latency_ms,
        trace=state.get("trace", []),
    )


@app.get("/v1/traces")
async def list_traces(limit: int = 50):
    db = get_mongo_db()
    cursor = db.rag_traces.find({}, {"_id": 0}).sort("timestamp", -1).limit(limit)
    traces = []
    async for doc in cursor:
        if "timestamp" in doc and hasattr(doc["timestamp"], "isoformat"):
            doc["timestamp"] = doc["timestamp"].isoformat()
        traces.append(doc)
    return {"count": len(traces), "traces": traces}


@app.get("/v1/traces/{trace_id}")
async def get_trace(trace_id: str):
    db = get_mongo_db()
    doc = await db.rag_traces.find_one({"trace_id": trace_id}, {"_id": 0})
    if not doc:
        raise HTTPException(status_code=404, detail="Trace not found")
    if "timestamp" in doc and hasattr(doc["timestamp"], "isoformat"):
        doc["timestamp"] = doc["timestamp"].isoformat()
    return doc


@app.get("/v1/eval/report")
async def get_eval_report():
    db = get_mongo_db()
    doc = await db.rag_eval_reports.find_one({}, {"_id": 0})
    if not doc:
        raise HTTPException(
            status_code=404,
            detail="No eval report found. Run scripts/eval_rag.py first.",
        )
    if "timestamp" in doc and hasattr(doc["timestamp"], "isoformat"):
        doc["timestamp"] = doc["timestamp"].isoformat()
    return doc