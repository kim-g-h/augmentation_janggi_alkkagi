"""[고정] 장기판 배치와 화면 좌표. 게임 규칙상 거의 바뀌지 않는 값만 둔다.

판은 가로 9줄(x 0~8) × 세로 10줄(y 0~9). 위쪽이 한, 아래쪽이 초.
"""

# 화면 (1.3" TFT 240×240)
W = H = 240

# 팀
CHO, HAN = 0, 1
TEAM_NAME = ("초", "한")

# 말 종류 (data/balance.json의 pieces 키도 이 글자를 씀)
KING, CHA, PO, MA, SANG, SA, JOL = "K", "R", "C", "H", "E", "A", "P"
LABEL = {
    KING: ("초", "한"), CHA: ("차", "차"), PO: ("포", "포"), MA: ("마", "마"),
    SANG: ("상", "상"), SA: ("사", "사"), JOL: ("졸", "병"),
}

# 판 좌표
COLS, ROWS = 9, 10
GAP = 22                                   # 줄 간격 (px)
OX = (W - GAP * (COLS - 1)) // 2           # 왼쪽 위 교차점
OY = 29
# 나무판 영역: 말의 중심이 여기를 벗어나면 떨어진 것
BX0, BY0 = OX - 12, OY - 12
BX1, BY1 = OX + GAP * (COLS - 1) + 12, OY + GAP * (ROWS - 1) + 12

# 궁성 가운데 (대각선은 가운데 ↔ 네 귀퉁이)
PALACE_CENTERS = ((4, 1), (4, 8))

# 상대 쪽 끝줄 y: 초는 위쪽 끝줄(한 진영), 한은 아래쪽 끝줄(초 진영)
END_ROW_Y = {CHO: OY, HAN: OY + GAP * (ROWS - 1)}

# 조준을 시작하는 방향: 초는 위로, 한은 아래로
AIM_START = (-90.0, 90.0)


def gpos(x, y):
    """판 칸 (x, y) → 화면 좌표"""
    return OX + x * GAP, OY + y * GAP


def palace_lines():
    """궁성 대각선 (가운데, 귀퉁이) 쌍"""
    for cx, cy in PALACE_CENTERS:
        for dx in (-1, 1):
            for dy in (-1, 1):
                yield (cx, cy), (cx + dx, cy + dy)


def initial_board():
    """장기 처음 배치: {(x, y): (팀, 말)}"""
    b = {}
    back = (CHA, MA, SANG, SA, None, SA, SANG, MA, CHA)
    for x, kind in enumerate(back):
        if kind:
            b[(x, 0)] = (HAN, kind)
            b[(x, 9)] = (CHO, kind)
    b[(4, 1)] = (HAN, KING)
    b[(4, 8)] = (CHO, KING)
    for x in (1, 7):
        b[(x, 2)] = (HAN, PO)
        b[(x, 7)] = (CHO, PO)
    for x in (0, 2, 4, 6, 8):
        b[(x, 3)] = (HAN, JOL)
        b[(x, 6)] = (CHO, JOL)
    return b
