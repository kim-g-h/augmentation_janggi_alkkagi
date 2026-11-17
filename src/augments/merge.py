"""말 합치기 (사용형): 내 말 2개를 하나로. 큰 말이 아래(같은 크기면 랜덤), 무게·속도·파워는 더한다."""
from src.augments.base import Augment


class Merge(Augment):
    timing = "active"
    pick_count = 2
    pick_label = "합칠 말"
    pick_verb = "합치기"

    def can_offer(self, match, team):
        return match.count(team) >= 2

    def on_pieces(self, match, team, chosen):
        p, q = chosen
        if p.r > q.r or (p.r == q.r and match.rng.random() < 0.5):
            bottom, top = p, q
        else:
            bottom, top = q, p
        bottom.m += top.m
        bottom.speed += top.speed
        bottom.power += top.power
        bottom.parts = bottom.parts + top.parts
        top.alive = False
        return bottom


AUGMENT = Merge
