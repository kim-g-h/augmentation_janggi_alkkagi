"""파워 약화: 상대 말 전체가 부딪힌 말을 mult배 약하게 민다 (파워+의 반대, 상대의 파워+와는 곱해짐)"""
from src.augments.base import Augment


class PowerDown(Augment):
    def on_pick(self, match, team):
        for p in match.pieces:
            if p.alive and p.team != team:
                p.power *= self.params["mult"]


AUGMENT = PowerDown
