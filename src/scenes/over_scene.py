"""승리/무승부 표시, #5로 새 판 (가위바위보부터).
화면이 뜬 뒤 잠깐(input.screen_lock)은 #5를 무시해서, 마지막 말이 멈출 때 누른 #5로 결과를 못 보고 넘어가지 않게 한다."""
from src.core.board import TEAM_NAME
from src.core.data import BALANCE
from src.scenes import Scene
from src.ui import draw as ui, theme


class OverScene(Scene):
    def __init__(self, match):
        self.match = match
        self.opened = None       # 화면이 처음 뜬 시각

    @property
    def state(self):
        return "over"

    def update(self, inp, now):
        if self.opened is None:
            self.opened = now
        if now - self.opened < BALANCE["input"]["screen_lock"]:
            return None
        if inp.a_down:
            from src.scenes.rps_scene import RpsScene
            self.match.reset()
            return RpsScene(self.match)
        return None

    def draw(self, img, draw, now):
        w = self.match.winner
        msg = "무승부" if w is None else f"{TEAM_NAME[w]} 승리!"
        ui.hud(draw, f"{msg}  #5 다시", theme.YELLOW)
