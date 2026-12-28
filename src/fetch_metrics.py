import requests
from typing import Any, Dict, Optional

MEMPOOL_BASE = "https://mempool.space/api"
BITNODES_LATEST = "https://bitnodes.io/api/v1/snapshots/latest/"


def safe_get(url: str, timeout: int = 10) -> Optional[Any]:
    try:
        resp = requests.get(url, timeout=timeout)
        resp.raise_for_status()
        return resp.json()
    except requests.RequestException as exc:
        print(f"[WARN] Failed to fetch {url}: {exc}")
        return None


def collect_bitcoin_telemetry() -> Dict[str, Any]:
    return {
        "mining_pools_1w": safe_get(f"{MEMPOOL_BASE}/v1/mining/pools/1w"),
        "recent_blocks": safe_get(f"{MEMPOOL_BASE}/v1/blocks"),
        "recommended_fees": safe_get(f"{MEMPOOL_BASE}/v1/fees/recommended"),
        "mempool": safe_get(f"{MEMPOOL_BASE}/mempool"),
        "difficulty_adjustment": safe_get(f"{MEMPOOL_BASE}/v1/difficulty-adjustment"),
        "lightning_stats": safe_get(f"{MEMPOOL_BASE}/v1/lightning/statistics/latest"),
        "btc_prices": safe_get(f"{MEMPOOL_BASE}/v1/prices"),
        "bitnodes_snapshot": safe_get(BITNODES_LATEST, timeout=8),
    }