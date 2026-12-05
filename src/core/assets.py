"""assets/ 폴더의 폰트·이미지 불러오기와 말 스프라이트.

말 스프라이트: assets/images/pieces/{cho|han}_{말}.png 가 있으면 그 그림을 쓰고,
없으면 코드로 그린 말을 처음 한 번만 그려서 재사용한다 (매 프레임엔 붙여 넣기만).
"""
import math
from PIL import Image, ImageDraw, ImageFont

from src.core.board import LABEL
from src.core.data import ROOT, piece_stats
from src.ui import theme

ASSETS = ROOT / "assets"
FONT_FILE = ASSETS / "fonts" / "D2Coding.ttc"
SYSTEM_FONT = "/usr/share/fonts/truetype/naver-d2coding/D2Coding-Ver1.3.2-20180524-all.ttc"
PIECE_IMAGES = ASSETS / "images" / "pieces"
TEAM_FILE = ("cho", "han")

_fonts, _images, _sprites = {}, {}, {}


def font(size):
    if size not in _fonts:
        for path in (FONT_FILE, SYSTEM_FONT):
            try:
                _fonts[size] = ImageFont.truetype(str(path), size)
                break
            except OSError:
                continue
        else:
            _fonts[size] = ImageFont.load_default()
    return _fonts[size]


def image(path):
    """assets 안의 이미지 (없으면 None)"""
    key = str(path)
    if key not in _images:
        try:
            _images[key] = Image.open(path).convert("RGBA")
        except OSError:
            _images[key] = None
    return _images[key]


def octagon(cx, cy, r):
    return [(cx + r * math.cos(math.radians(22.5 + 45 * k)),
             cy + r * math.sin(math.radians(22.5 + 45 * k))) for k in range(8)]


def _drawn(team, kind, base, r):
    """코드로 그린 말 (base=True면 합친 말의 받침), 반지름 r"""
    c = math.ceil(r) + 2
    img = Image.new("RGBA", (2 * c + 1, 2 * c + 1), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    ink = theme.TEAM_INK[team]
    d.polygon(octagon(c, c, r), fill=theme.MERGED_BASE if base else theme.FACE, outline=ink)
    if not base:
        size = theme.piece_font_size(round(r))
        d.text((c, c + 1), LABEL[kind][team], font=font(size), fill=ink, anchor="mm")
    return img


def sprite(team, kind, base=False, r=None, ghost=False):
    ##말 그림 (RGBA, 가운데가 말의 중심).
    ##r을 주면 그 크기로 (부동의 큰 말처럼 balance.json과 다른 크기), 없으면 종류별 기본 크기
    normal = piece_stats(kind)["radius"]
    r = normal if r is None else r
    key = (team, kind, base, r)
    if key not in _sprites:
        png = image(PIECE_IMAGES / f"{TEAM_FILE[team]}_{kind}.png")
        if png is None:
            _sprites[key] = _drawn(team, kind, base, r)
        elif r == normal:
            _sprites[key] = png
        else:                                    # 그림 파일을 크기 비율만큼 늘이거나 줄임
            k = r / normal
            size = (max(1, round(png.width * k)), max(1, round(png.height * k)))
            _sprites[key] = png.resize(size, Image.LANCZOS)
    if not ghost:
        return _sprites[key]
    gkey = key + ("ghost",)                      # 유령: 같은 그림을 반투명하게 (한 번만 만들어 둠)
    if gkey not in _sprites:
        img = _sprites[key].copy()
        img.putalpha(img.getchannel("A").point(lambda v: int(v * theme.GHOST_ALPHA)))
        _sprites[gkey] = img
    return _sprites[gkey]


def paste_center(canvas, img, x, y):
    canvas.paste(img, (int(round(x)) - img.width // 2, int(round(y)) - img.height // 2), img)
