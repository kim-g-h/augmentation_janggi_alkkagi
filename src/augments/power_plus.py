"""파워+: 내 말 전체가 부딪힌 상대를 mult배 세게 민다 (여러 번 받으면 겹침)"""
from src.augments.base import Augment


class Power(Augment):
    def on_pick(self, match, team):
        for p in match.pieces:
            if p.alive and p.team == team:
                p.power *= self.params["mult"]


AUGMENT = Power
