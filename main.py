import time
import uuid

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.middleware.cors import CORSMiddleware

ALLOWED_ORIGIN = "https://dash-r5v0py.example.com"
EMAIL = "26ds1000040@ds.study.iitm.ac.in"

app = FastAPI()

# Strict per-origin CORS: only ALLOWED_ORIGIN gets the ACAO header, no wildcards.
app.add_middleware(
    CORSMiddleware,
    allow_origins=[ALLOWED_ORIGIN],
    allow_credentials=False,
    allow_methods=["GET", "OPTIONS"],
    allow_headers=["*"],
)


class TimingRequestIDMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        start = time.perf_counter()
        request_id = str(uuid.uuid4())
        response = await call_next(request)
        elapsed = time.perf_counter() - start
        response.headers["X-Request-ID"] = request_id
        response.headers["X-Process-Time"] = f"{elapsed:.6f}"
        return response


app.add_middleware(TimingRequestIDMiddleware)


@app.get("/stats")
async def get_stats(values: str):
    if values is None or values.strip() == "":
        raise HTTPException(status_code=400, detail="values query parameter is required")

    raw_items = values.split(",")
    parsed = []
    for item in raw_items:
        item = item.strip()
        if item == "":
            continue
        try:
            parsed.append(int(item))
        except ValueError:
            raise HTTPException(status_code=400, detail=f"invalid integer: {item!r}")

    if not parsed:
        raise HTTPException(status_code=400, detail="no valid integers provided")

    count = len(parsed)
    total = sum(parsed)
    minimum = min(parsed)
    maximum = max(parsed)
    mean = total / count

    return JSONResponse(
        {
            "email": EMAIL,
            "count": count,
            "sum": total,
            "min": minimum,
            "max": maximum,
            "mean": mean,
        }
    )


@app.get("/")
async def root():
    return {"status": "ok", "service": "stats-api"}
