"""유령 (사용형): 이번 턴 동안 내 말끼리는 부딪히지 않고 통과한다. 상대 말과는 그대로 부딪힌다.
턴이 끝나면 원래대로 돌아오고, 내 말끼리 겹쳐서 멈췄으면 떼어 놓는다."""
from src.augments.base import Augment
from src.physics import separate


class Ghost(Augment):
    timing = "active"

    def on_pick(self, match, team):
        mine = [p for p in match.pieces if p.alive and p.team == team]
        for p in mine:
            p.ghost = True

        def undo(m):
            for p in mine:
                p.ghost = False
            separate(m.pieces)                  # 겹친 채 멈춘 말 정리

        match.add_effect(team, 1, "own", undo)  # 이번 내 턴이 끝나면 풀림


AUGMENT = Ghost
