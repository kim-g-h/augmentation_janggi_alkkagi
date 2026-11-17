"""전체 저항성+: 내 말 전체가 맞을 때만 무게를 mult배로 계산 (내가 칠 때 미는 힘은 그대로, 여러 번 받으면 겹침)"""
from src.augments.base import Augment


class Resist(Augment):
    def on_pick(self, match, team):
        for p in match.pieces:
            if p.alive and p.team == team:
                p.res *= self.params["mult"]


AUGMENT = Resist
