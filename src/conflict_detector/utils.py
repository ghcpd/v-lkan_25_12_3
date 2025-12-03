import json
from typing import Iterable, Iterator, Dict, Any
from .models import Record


def read_jsonl(path: str) -> Iterator[Dict[str, Any]]:
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            yield json.loads(line)


def write_jsonl(path: str, objs: Iterable[Dict[str, Any]]) -> None:
    with open(path, "w", encoding="utf-8") as f:
        for obj in objs:
            f.write(json.dumps(obj, ensure_ascii=False) + "\n")


def load_records(path: str) -> Iterator[Record]:
    for raw in read_jsonl(path):
        yield Record.from_raw(raw)
