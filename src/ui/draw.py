"""공용 그리기: 판, 말, 선택 테두리, 화면 위 글자, 패널, 알림"""
from PIL import Image, ImageDraw

from src.core import assets
from src.core.board import BX0, BY0, BX1, BY1, COLS, ROWS, W, H, gpos, palace_lines
from src.ui import theme


def hud_font():
    return assets.font(theme.HUD_SIZE)


def big_font():
    return assets.font(theme.BIG_SIZE)


def draw_board(draw):
    draw.rectangle((0, 0, W, H), fill=theme.BG)
    draw.rectangle((BX0, BY0, BX1, BY1), fill=theme.WOOD)
    for x in range(COLS):
        draw.line((*gpos(x, 0), *gpos(x, ROWS - 1)), fill=theme.LINE)
    for y in range(ROWS):
        draw.line((*gpos(0, y), *gpos(COLS - 1, y)), fill=theme.LINE)
    for center, corner in palace_lines():
        draw.line((*gpos(*corner), *gpos(*center)), fill=theme.LINE)


_board = None


def board_image():
    """판 그림: 게임 내내 안 바뀌니까 처음에 한 번만 그려 두고 재사용"""
    global _board
    if _board is None:
        _board = Image.new("RGB", (W, H))
        draw_board(ImageDraw.Draw(_board))
    return _board


def draw_piece(img, p):
    if len(p.parts) == 1:
        assets.paste_center(img, assets.sprite(p.team, p.kind, r=p.r), p.x, p.y)   # 실제 크기(p.r)대로
        return
    # 합친 말: 아래 말을 살짝 아래로 비켜서 받침처럼 깔고, 위 말을 올림
    assets.paste_center(img, assets.sprite(p.team, p.parts[0], base=True, r=p.r), p.x, p.y + 3)
    assets.paste_center(img, assets.sprite(p.team, p.parts[-1]), p.x, p.y - 1)


def draw_world(img, draw, match):
    """판과 살아 있는 말 (모든 장면의 바탕). 판 그림을 통째로 붙여서 이전 화면을 덮어 지움"""
    img.paste(board_image())
    for p in match.pieces:
        if p.alive:
            draw_piece(img, p)


def ring(draw, p, color):
    draw.polygon(assets.octagon(p.x, p.y, p.r + 3), outline=color, width=2)


def hud(draw, text, fill, x=4):
    draw.text((x, 1), text, font=hud_font(), fill=fill)


def panel(draw, box):
    draw.rectangle(box, fill=theme.PANEL, outline=theme.YELLOW, width=2)


def item_box(draw, box, picked):
    draw.rectangle(box, fill=theme.ITEM_PICKED if picked else theme.ITEM,
                   outline=theme.YELLOW if picked else theme.ITEM_LINE, width=2)


def center_text(draw, y, text, font, fill):
    draw.text((W // 2, y), text, font=font, fill=fill, anchor="mm")


def draw_notice(draw, match, now):
    if now < match.notice_until:
        draw.rectangle((30, 106, 210, 134), fill=theme.PANEL, outline=theme.YELLOW, width=2)
        center_text(draw, 120, match.notice, hud_font(), theme.YELLOW)
