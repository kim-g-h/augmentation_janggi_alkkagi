from src.core.data import piece_stats


class Piece:
    def __init__(self, x, y, team, kind):
        self.x, self.y = float(x), float(y)
        self.team = team
        self.set_kind(kind)
        self.res = 1.0                        # 맞을 때 무게 배율 (전체 저항성+)
        self.ghost = False                    # True면 같은 팀 말과 부딪히지 않고 통과 (유령)
        self.vx = self.vy = 0.0
        self.w = 0.0                          # 회전 (-1 ~ 1). +면 진행 방향이 오른쪽으로 휨 (변화구)
        self.alive = True

    def set_kind(self, kind):
        """말 종류를 정하고 능력치를 balance.json 값으로 (프로모션처럼 다른 말이 될 때도 씀)"""
        s = piece_stats(kind)
        self.kind = kind
        self.parts = [kind]                   # 합친 말이면 [아래 말, 위 말]
        self.r = s["radius"]
        self.m = s["mass"]
        self.f = s["slide"]                   # 매 스텝 속도에 곱함 (1에 가까울수록 잘 미끄러짐)
        self.speed = s["speed"]               # 발사 속도 배율
        self.power = s["power"]               # 부딪힌 상대를 미는 힘 배율
