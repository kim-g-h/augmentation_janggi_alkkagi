"""승리/무승부 표시, #5로 새 판 (가위바위보부터)"""
from src.core.board import TEAM_NAME
from src.scenes import Scene
from src.ui import draw as ui, theme


class OverScene(Scene):
    def __init__(self, match):
        self.match = match

    @property
    def state(self):
        return "over"

    def update(self, inp, now):
        if inp.a_down:
            from src.scenes.rps_scene import RpsScene
            self.match.reset()
            return RpsScene(self.match)
        return None

    def draw(self, img, draw, now):
        w = self.match.winner
        msg = "무승부" if w is None else f"{TEAM_NAME[w]} 승리!"
        ui.hud(draw, f"{msg}  #5 다시", theme.YELLOW)
