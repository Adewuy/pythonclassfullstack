import os
import json
from dotenv import load_dotenv
import redis
from fastapi import FastAPI, HTTPException
from dune_client.client import DuneClient

load_dotenv()

# --- Config ---
DUNE_QUERY_ID = 5972407
CACHE_TTL = 60 * 60 * 24 * 3  # 3 days in seconds
CACHE_KEY = f"dune:query:{DUNE_QUERY_ID}"

# --- Clients ---
dune_api_key = os.getenv("DUNE_QUERY_API_KEY")
if not dune_api_key:
    raise RuntimeError("DUNE_QUERY_API_KEY environment variable is not set")

dune = DuneClient(dune_api_key)

redis_client = redis.Redis(
    host=os.getenv("REDIS_HOST", "localhost"),
    port=int(os.getenv("REDIS_PORT", 6379)),
    password=os.getenv("REDIS_PASSWORD", None),
    decode_responses=True,
)

@app.get("/data")
def get_query_data():
    try:
        data = get_data()
        return {"source": "cache_or_dune", "row_count": len(data), "rows": data}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/cache")
def bust_cache():
    """Force-clear the cache so next /data call re-fetches from Dune."""
    deleted = redis_client.delete(CACHE_KEY)
    return {"deleted": bool(deleted), "key": CACHE_KEY}


@app.get("/health")
def health():
    return {"status": "ok"}
