"""색과 글자 크기"""

BG = (30, 30, 40)
WOOD = (230, 190, 120)
LINE = (90, 60, 30)
FACE = (245, 235, 210)            # 말 바탕
MERGED_BASE = (190, 170, 130)     # 합친 말의 아래 말(받침)
TEAM_INK = ((0, 110, 60), (200, 30, 30))   # 말 글자·테두리: 초 초록, 한 빨강
HUD_INK = ((90, 220, 140), (200, 30, 30))  # 화면 위 글자: 초는 어두운 배경에서 잘 보이게 밝은 초록

WHITE = (255, 255, 255)
GRAY = (200, 200, 200)
DESC = (190, 190, 190)
YELLOW = (255, 220, 0)
PANEL = (20, 20, 30)
ITEM = (35, 35, 45)
ITEM_PICKED = (60, 60, 75)
ITEM_LINE = (110, 110, 110)

SELECT_RING = (255, 200, 0)
FIRST_PICK_RING = (0, 220, 255)
AIM_LINE = (40, 90, 255)
POWER_BAR = (255, 90, 60)

HUD_SIZE = 13
BIG_SIZE = 16


def piece_font_size(radius):
    """말 크기에 맞는 글자 크기"""
    return {11: 14, 10: 13, 8: 11}.get(radius, max(9, radius + 3))
