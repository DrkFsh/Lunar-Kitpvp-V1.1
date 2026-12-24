import json
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"

def path(name: str) -> Path:
    DATA.mkdir(parents=True, exist_ok=True)
    return DATA / name

def load(name: str, default):
    p = path(name)
    if not p.exists():
        return default
    try:
        return json.loads(p.read_text())
    except Exception:
        return default

def save(name: str, data) -> None:
    path(name).write_text(json.dumps(data, indent=2))
