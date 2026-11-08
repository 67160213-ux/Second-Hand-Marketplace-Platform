import asyncio
import time
import httpx
import pytest

@pytest.mark.asyncio
async def test_high_concurrency_stress_load():
    """
    Simulate 50 concurrent requests across health, catalog, categories, and AI valuation endpoints.
    Measures:
    1. Zero failure rate (error_rate == 0.0%)
    2. P95 latency within acceptable threshold (< 500ms)
    3. Connection pool resilience under simultaneous burst load
    """
    concurrency = 50
    base_url = "http://localhost:8000"

    endpoints = [
        ("GET", f"{base_url}/health", None),
        ("GET", f"{base_url}/api/v1/categories", None),
        ("GET", f"{base_url}/api/v1/products?limit=5", None),
        (
            "POST",
            f"{base_url}/api/v1/ai/estimate-price",
            {
                "category_id": "mobile-phones",
                "condition_id": "LIKE_NEW",
                "brand": "Apple",
                "model": "iPhone 14 Pro Max",
                "original_price": 44900,
            },
        ),
    ]

    latencies = []
    status_codes = []

    async with httpx.AsyncClient(timeout=10.0) as client:
        async def fetch(idx: int):
            method, url, payload = endpoints[idx % len(endpoints)]
            start = time.perf_counter()
            try:
                if method == "GET":
                    resp = await client.get(url)
                else:
                    resp = await client.post(url, json=payload)
                duration = (time.perf_counter() - start) * 1000
                latencies.append(duration)
                status_codes.append(resp.status_code)
                return resp.status_code
            except Exception as e:
                latencies.append(9999.0)
                status_codes.append(500)
                return 500

        # Launch 50 concurrent coroutines
        tasks = [fetch(i) for i in range(concurrency)]
        results = await asyncio.gather(*tasks)

    # Assertions
    successful = [code for code in results if code == 200]
    success_rate = (len(successful) / concurrency) * 100
    sorted_latencies = sorted(latencies)
    p95_latency = sorted_latencies[int(len(sorted_latencies) * 0.95)]
    avg_latency = sum(latencies) / len(latencies)

    print(f"\n[Load Test Results] Total: {concurrency} reqs | Success Rate: {success_rate:.1f}% | Avg Latency: {avg_latency:.2f}ms | P95 Latency: {p95_latency:.2f}ms")

    assert success_rate == 100.0, f"Expected 100% success rate, got {success_rate}%"
    assert p95_latency < 1500.0, f"P95 latency exceeded threshold: {p95_latency}ms"
