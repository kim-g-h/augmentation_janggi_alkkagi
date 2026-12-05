"""한 판의 공유 상태: 말, 차례, 선공, 팀별 증강, 알림. 장면들이 같이 쓴다."""
import random

from src.core.board import CHO, HAN, OX, OY, GAP, W, H, initial_board
from src.piece import Piece
from src.physics import count


class Match:
    def __init__(self, rng=None):
        self.rng = rng or random.Random()
        self.reset()

    def reset(self):
        self.pieces = [Piece(OX + x * GAP, OY + y * GAP, team, kind)
                       for (x, y), (team, kind) in initial_board().items()]
        self.turn = CHO
        self.first = None                    # 가위바위보로 정한 선공
        self.owned = {CHO: [], HAN: []}      # 팀별로 고른 증강 id
        self.hand = {CHO: [], HAN: []}       # 아직 안 쓴 사용형 증강
        self.turn_count = 0                  # 끝난 턴 수
        self.used_turn = {CHO: -1, HAN: -1}  # 사용형 증강을 마지막으로 쓴 턴 (한 턴에 1개)
        self.effects = []                    # 지속 효과 (add_effect)
        self.shot_counts = (16, 16)          # 쏘기 직전 남은 말 (초, 한)
        self.winner = None
        self.notice, self.notice_until = "", 0.0

    def count(self, team):
        return count(self.pieces, team)

    @property
    def round(self):
        """지금 몇 라운드째인지 (1라운드 = 두 팀이 한 번씩 쏨)"""
        return self.turn_count // 2 + 1

    def add_effect(self, team, turns, side, on_end):
        """team이 건 효과를 turns턴 동안 유지하고, 끝나는 순간 on_end(match)를 실행.
        side="own"이면 team의 턴만, "enemy"면 상대 팀의 턴만 센다.
        한 턴 = 한 팀이 말을 한 번 쏘고 모든 말이 완전히 멈춘 순간까지."""
        if side not in ("own", "enemy"):
            raise ValueError('side는 "own" 또는 "enemy"')
        self.effects.append({"team": team, "left": turns, "side": side, "on_end": on_end})

    def end_turn(self, shooter):
        """한 턴이 끝남 (shooter가 쏜 말이 움직이고 모든 말이 완전히 멈춘 순간)"""
        self.turn_count += 1
        for e in list(self.effects):
            if (e["side"] == "own") == (shooter == e["team"]):
                e["left"] -= 1
                if e["left"] <= 0:
                    self.effects.remove(e)
                    e["on_end"](self)

    def usable_hand(self, team):
        """이번 턴에 쓸 수 있는 사용형 증강 (이번 턴에 이미 썼으면 없음)"""
        if self.used_turn[team] == self.turn_count:
            return []
        return [a for a in self.hand[team] if a.can_use(self, team)]

    def say(self, text, now, seconds=2.0):
        """화면 가운데 알림"""
        self.notice, self.notice_until = text, now + seconds

    def first_piece(self, team):
        """처음 고를 말: 내 말 중 판 가운데에 가장 가까운 것"""
        mine = [p for p in self.pieces if p.alive and p.team == team]
        return min(mine, key=lambda p: abs(p.x - W / 2) + abs(p.y - H / 2))

    def neighbor(self, cur, team, dx, dy):
        """cur에서 (dx, dy) 방향으로 가장 가까운 내 말. 없으면 cur 그대로"""
        best, best_score = cur, None
        for p in self.pieces:
            if not p.alive or p.team != team or p is cur:
                continue
            ex, ey = p.x - cur.x, p.y - cur.y
            ahead = ex * dx + ey * dy
            if ahead <= 0:
                continue
            side = abs(ex * dy - ey * dx)
            score = ahead + 2 * side
            if best_score is None or score < best_score:
                best, best_score = p, score
        return best
