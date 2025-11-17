import json
from pathlib import Path

CACHE_DIR = Path(__file__).parents[2] / 'data' / 'cache'
CACHE_DIR.mkdir(parents=True, exist_ok=True)

def save_cache(key: str, obj):
    p = CACHE_DIR / f"{key}.json"
    with open(p, 'w', encoding='utf-8') as f:
        json.dump(obj, f, default=str, indent=2)

def load_cache(key: str):
    p = CACHE_DIR / f"{key}.json"
    if not p.exists():
        return None
    with open(p, 'r', encoding='utf-8') as f:
        return json.load(f)
