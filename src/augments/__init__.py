"""증강 모음: data/augments.json의 id마다 같은 이름의 파일(src/augments/<id>.py)을 불러와 연결한다.
파일이 없거나 AUGMENT가 없으면 게임 시작 때 바로 알려 준다."""
import importlib

from src.core.board import CHO, HAN
from src.core.data import AUGMENT_LIST, BALANCE


def load(specs):
    augments = []
    for spec in specs:
        name = f"{__name__}.{spec['id']}"
        try:
            module = importlib.import_module(name)
        except ModuleNotFoundError as e:
            if e.name == name:
                raise RuntimeError(f"data/augments.json의 '{spec['id']}'에 맞는 "
                                   f"src/augments/{spec['id']}.py 파일이 없어요") from None
            raise
        cls = getattr(module, "AUGMENT", None)
        if cls is None:
            raise RuntimeError(f"src/augments/{spec['id']}.py 맨 아래에 AUGMENT = 클래스이름 이 필요해요")
        augments.append(cls(spec))
    return augments


AUGMENTS = load(AUGMENT_LIST)
BY_ID = {a.id: a for a in AUGMENTS}


def draw_options(match, team):
    """이 팀이 고를 수 있는 증강 중 랜덤으로 몇 개 (개수는 balance.json의 rules.aug_choices).
    한 팀이 이미 고른 증강은 다시 나오지 않음 (사용형은 써서 없어져도 마찬가지)"""
    usable = [a for a in AUGMENTS if a.id not in match.owned[team] and a.can_offer(match, team)]
    return match.rng.sample(usable, min(BALANCE["rules"]["aug_choices"], len(usable)))


def run_after_move(match, now):
    """말이 다 멈췄을 때: 각 증강의 after_move를 그 증강을 가진 팀들에 대해 실행"""
    for aug in AUGMENTS:
        teams = [t for t in (CHO, HAN) if aug.id in match.owned[t]]
        if teams:
            msg = aug.after_move(match, teams, now)
            if msg:
                match.say(msg, now)
