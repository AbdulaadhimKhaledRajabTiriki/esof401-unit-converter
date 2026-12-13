import json
import logging
import math
import os
import sys
import time
from datetime import datetime, timezone

from fastapi import FastAPI, HTTPException, Request, Response
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest

STUDENT_NAME = os.getenv("STUDENT_NAME", "Abdulaadhim Khaled Rajab Tiriki, Moaad Sifelesllam Eruwab")
STUDENT_ID = os.getenv("STUDENT_ID", "20222022783, 20222022782")


class JsonFormatter(logging.Formatter):
    def format(self, record):
        return json.dumps({
            "time": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "message": record.getMessage(),
            "student": STUDENT_NAME,
            "student_id": STUDENT_ID,
        })


handler = logging.StreamHandler(sys.stdout)
handler.setFormatter(JsonFormatter())
logger = logging.getLogger("converter")
logger.setLevel(logging.INFO)
logger.addHandler(handler)
logger.propagate = False

CONVERSIONS = {
    ("km", "miles"): lambda v: v * 0.621371,
    ("miles", "km"): lambda v: v / 0.621371,
    ("kg", "pounds"): lambda v: v * 2.20462,
    ("pounds", "kg"): lambda v: v / 2.20462,
    ("celsius", "fahrenheit"): lambda v: v * 9 / 5 + 32,
    ("fahrenheit", "celsius"): lambda v: (v - 32) * 5 / 9,
}

REQUEST_COUNT = Counter("app_requests_total", "Total requests", ["path", "status"])
REQUEST_TIME = Histogram("app_request_duration_seconds", "Response time", ["path"])

app = FastAPI(title="Unit Converter API")


@app.middleware("http")
async def count_requests(request: Request, call_next):
    start = time.perf_counter()
    response = await call_next(request)
    path = request.url.path
    if path != "/metrics":
        REQUEST_COUNT.labels(path=path, status=response.status_code).inc()
        REQUEST_TIME.labels(path=path).observe(time.perf_counter() - start)
    return response


@app.get("/")
def home():
    logger.info("Home page requested")
    return {"app": "Unit Converter API", "student": STUDENT_NAME, "student_id": STUDENT_ID}


@app.get("/health")
def health():
    logger.info("Health check requested")
    return {"status": "healthy"}


@app.get("/convert")
def convert(value: float, from_unit: str, to_unit: str):
    conversion = CONVERSIONS.get((from_unit, to_unit))
    if conversion is None:
        logger.warning(f"Unsupported conversion: {from_unit} to {to_unit}")
        raise HTTPException(status_code=400, detail="Unsupported conversion")

    result = conversion(value)
    if not math.isfinite(result):
        logger.error(f"Conversion failed: value {value} gives an invalid number")
        raise HTTPException(status_code=500, detail="Conversion failed")

    logger.info(f"Converted {value} {from_unit} to {result} {to_unit}")
    return {"value": value, "from": from_unit, "to": to_unit, "result": result}


@app.get("/metrics")
def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)