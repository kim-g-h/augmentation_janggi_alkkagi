"""프로모션: 졸(병)·사가 상대 쪽 끝줄(반 칸 안)에 멈추면 왕으로 바뀐다. 말이 다 멈출 때마다 확인."""
from src.augments.base import Augment
from src.core.board import END_ROW_Y, GAP, KING, SA, JOL, TEAM_NAME
from src.systems.physics import physics


def promote(pieces, teams):
    """teams의 졸·사 중 상대 끝줄에 멈춘 것을 왕으로 바꾸고, 바뀐 말 목록을 돌려줌"""
    done = []
    for p in pieces:
        if (p.alive and p.team in teams and len(p.parts) == 1 and p.kind in (SA, JOL)
                and abs(p.y - END_ROW_Y[p.team]) <= GAP / 2):
            p.set_kind(KING)
            done.append(p)
    return done


class Promotion(Augment):
    def after_move(self, match, teams, now):
        done = promote(match.pieces, teams)
        if not done:
            return None
        physics(match.pieces)          # 커진 왕이 옆 말과 겹치면 떼어 놓기
        return f"{TEAM_NAME[done[0].team]} 왕 승급!"


AUGMENT = Promotion
