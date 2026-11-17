"""data/ 폴더의 JSON 읽기. 값은 게임 중에 이 딕셔너리에서 바로 읽어서, 숫자를 바꾸면 그대로 반영된다."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "data"


def load_json(name):
    with open(DATA_DIR / name, encoding="utf-8") as f:
        return json.load(f)


BALANCE = load_json("balance.json")
AUGMENT_LIST = load_json("augments.json")


def piece_stats(kind):
    """말 종류별 능력치 (balance.json의 default 위에 종류별 값을 덮어씀)"""
    pieces = BALANCE["pieces"]
    return {**pieces["default"], **pieces.get(kind, {})}
