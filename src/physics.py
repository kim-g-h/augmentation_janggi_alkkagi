"""말의 이동·충돌·판 밖 판정. 숫자는 data/balance.json의 physics에서 읽는다."""
import math

from src.core.board import BX0, BY0, BX1, BY1, KING
from src.core.data import BALANCE


def physics(pieces):
    ph = BALANCE["physics"]
    live = [p for p in pieces if p.alive]
    # 변화구: 회전(w)이 있으면 속력은 그대로 두고 진행 방향만 조금씩 꺾음. 회전은 점점 줄어듦
    for p in live:
        if p.w:
            a = ph["curve"] * p.w
            c, s = math.cos(a), math.sin(a)
            p.vx, p.vy = p.vx * c - p.vy * s, p.vx * s + p.vy * c
            p.w *= ph["spin_decay"]
            if abs(p.w) < 0.01:
                p.w = 0.0
    # 빠를수록 잘게 나눠 움직이면서 충돌 확인 (빠른 말이 다른 말을 뚫고 지나가지 않게)
    fastest = max((math.hypot(p.vx, p.vy) for p in live), default=0.0)
    n = max(1, math.ceil(fastest / ph["max_move"]))
    for _ in range(n):
        for p in live:
            p.x += p.vx / n
            p.y += p.vy / n
        collide(live, king_teams(live))
        for p in live:
            if not (BX0 <= p.x <= BX1 and BY0 <= p.y <= BY1):
                p.alive = False
                p.vx = p.vy = 0.0
        live = [p for p in live if p.alive]

    for p in live:
        p.vx *= p.f
        p.vy *= p.f
        if abs(p.vx) < ph["stop"] and abs(p.vy) < ph["stop"]:
            p.vx = p.vy = 0.0
            p.w = 0.0


def king_teams(live):
    """왕이 살아 있는 팀들 (합친 말 안에 왕이 있어도 포함)"""
    return {p.team for p in live if KING in p.parts}


def collide(live, kings=()):
    # 무게가 다른 원끼리 탄성 충돌. 공격한 말의 파워만큼 상대를 더 세게 밀고,
    # 공격한 말은 뒤로 튕김 (튕기는 정도는 상대가 무거울수록 커지고, 내가 무거울수록 작아짐)
    # 왕이 살아 있는 팀(kings)의 말은 파워가 rules.king_power배
    bounce = BALANCE["physics"]["bounce"]
    king_power = BALANCE["rules"]["king_power"]
    for i in range(len(live)):
        a = live[i]
        for j in range(i + 1, len(live)):
            b = live[j]
            if a.team == b.team and (a.ghost or b.ghost):
                continue                      # 유령: 같은 팀끼리는 통과
            dx, dy = b.x - a.x, b.y - a.y
            dist = math.hypot(dx, dy)
            if 0 < dist < a.r + b.r:
                nx, ny = dx / dist, dy / dist
                rel = (a.vx - b.vx) * nx + (a.vy - b.vy) * ny
                if rel > 0:
                    a.w = b.w = 0.0               # 회전은 처음 부딪히는 순간 사라짐
                    a_in = a.vx * nx + a.vy * ny
                    b_in = -(b.vx * nx + b.vy * ny)
                    a_attacks = a_in >= b_in
                    # 맞는 쪽만 저항성(res)만큼 무겁게 계산
                    ma = a.m * (1.0 if a_attacks else a.res)
                    mb = b.m * (b.res if a_attacks else 1.0)
                    imp = 2 * rel / (1 / ma + 1 / mb)
                    pa = a.power * (king_power if a.team in kings else 1.0)
                    pb = b.power * (king_power if b.team in kings else 1.0)
                    push_a = imp * (pb if not a_attacks else 1.0) / ma
                    push_b = imp * (pa if a_attacks else 1.0) / mb
                    a.vx -= push_a * nx
                    a.vy -= push_a * ny
                    b.vx += push_b * nx
                    b.vy += push_b * ny
                    # 튕겨 나오는 속도는 들어온 속도보다 빨라지지 않게 제한
                    if a_attacks:
                        k = bounce * 2 * mb / (ma + mb)
                        a.vx -= k * rel * nx
                        a.vy -= k * rel * ny
                        back = -(a.vx * nx + a.vy * ny)
                        if back > a_in:
                            a.vx += (back - a_in) * nx
                            a.vy += (back - a_in) * ny
                    else:
                        k = bounce * 2 * ma / (ma + mb)
                        b.vx += k * rel * nx
                        b.vy += k * rel * ny
                        back = b.vx * nx + b.vy * ny
                        if back > b_in:
                            b.vx -= (back - b_in) * nx
                            b.vy -= (back - b_in) * ny
                overlap = a.r + b.r - dist
                share = a.m + b.m
                a.x -= nx * overlap * b.m / share
                a.y -= ny * overlap * b.m / share
                b.x += nx * overlap * a.m / share
                b.y += ny * overlap * a.m / share


def separate(pieces, rounds=30):
    """멈춰 있는 채로 겹친 말들을 떼어 놓음 (가벼운 말이 더 많이 비킴, 속도는 안 바꿈).
    밀려서 판 밖으로 나간 말은 떨어진다. 유령 효과가 끝날 때처럼 겹침을 정리할 때 쓴다."""
    live = [p for p in pieces if p.alive]
    for _ in range(rounds):
        moved = False
        for i, a in enumerate(live):
            for b in live[i + 1:]:
                if a.team == b.team and (a.ghost or b.ghost):
                    continue
                dx, dy = b.x - a.x, b.y - a.y
                dist = math.hypot(dx, dy)
                overlap = a.r + b.r - dist
                if overlap <= 1e-6:
                    continue
                nx, ny = (dx / dist, dy / dist) if dist > 0 else (1.0, 0.0)
                share = a.m + b.m
                a.x -= nx * overlap * b.m / share
                a.y -= ny * overlap * b.m / share
                b.x += nx * overlap * a.m / share
                b.y += ny * overlap * a.m / share
                moved = True
        if not moved:
            break
    for p in live:
        if not (BX0 <= p.x <= BX1 and BY0 <= p.y <= BY1):
            p.alive = False
            p.vx = p.vy = 0.0


def moving(pieces):
    return any(p.alive and (p.vx or p.vy) for p in pieces)


def count(pieces, team):
    return sum(1 for p in pieces if p.alive and p.team == team)
