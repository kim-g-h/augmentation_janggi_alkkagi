"""축소: 고른 순간 살아 있는 내 말 전체 크기(반지름)를 mult배로 (끝까지 유지).
맞히기 어려워지지만 내가 칠 때 판정도 작아짐. 무게는 그대로, 떨어지는 기준(중심)도 그대로."""
from src.augments.base import Augment


class Shrink(Augment):
    def on_pick(self, match, team):
        for p in match.pieces:
            if p.alive and p.team == team:
                p.r *= self.params["mult"]


AUGMENT = Shrink
