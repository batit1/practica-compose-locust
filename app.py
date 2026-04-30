from aiohttp import web, ClientSession
import os
import redis
import time

REDIS_HOST = os.getenv("REDIS_HOST", "redis")
REDIS_PORT = int(os.getenv("REDIS_PORT", "6379"))
CACHE_KEY = "cat_fact"

def get_redis_client():
    return redis.Redis(host=REDIS_HOST, port=REDIS_PORT, decode_responses=True)

async def fetch_external_data():
    url = "https://catfact.ninja/fact"
    async with ClientSession() as session:
        async with session.get(url, timeout=10) as response:
            data = await response.json()
            return data["fact"]

async def health(request):
    return web.json_response({"status": "ok"})

async def fact(request):
    start = time.time()
    r = get_redis_client()
    cached = r.get(CACHE_KEY)
    if cached:
        return web.json_response({"source": "cache", "fact": cached, "time": round(time.time() - start, 4)})
    fact_text = await fetch_external_data()
    r.setex(CACHE_KEY, 30, fact_text)
    return web.json_response({"source": "remote", "fact": fact_text, "time": round(time.time() - start, 4)})

async def fact_no_cache(request):
    start = time.time()
    fact_text = await fetch_external_data()
    return web.json_response({"source": "remote_no_cache", "fact": fact_text, "time": round(time.time() - start, 4)})

app = web.Application()
app.add_routes([
    web.get("/health", health),
    web.get("/fact", fact),
    web.get("/fact/no-cache", fact_no_cache),
])

web.run_app(app, host="0.0.0.0", port=8080)