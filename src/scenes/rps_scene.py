"""가위바위보로 선공 정하기: 초가 먼저 고르고(숨김), 한이 고른 뒤 결과를 2초 보여 줌. 비기면 다시."""
from src.core.board import CHO, HAN, TEAM_NAME, W
from src.scenes import Scene
from src.ui import draw as ui, theme

RPS = ("가위", "바위", "보")


def rps_winner(cho, han):
    """가위(0) < 바위(1) < 보(2) < 가위. 이긴 팀, 비기면 None"""
    if cho == han:
        return None
    return CHO if (cho - han) % 3 == 1 else HAN


class RpsScene(Scene):
    def __init__(self, match):
        self.match = match
        self.restart()

    def restart(self):
        self.team, self.pick, self.choice = CHO, 1, [None, None]
        self.showing, self.result, self.show_until = False, None, 0.0

    @property
    def state(self):
        return "rps_show" if self.showing else "rps"

    def update(self, inp, now):
        if not self.showing:
            for dx, dy in inp.taps:
                if dx:
                    self.pick = (self.pick + dx) % 3
            if inp.a_down:
                self.choice[self.team] = self.pick
                if self.team == CHO:
                    self.team, self.pick = HAN, 1
                else:
                    self.result = rps_winner(*self.choice)
                    self.show_until = now + 2.0
                    self.showing = True
        elif now >= self.show_until:
            if self.result is None:
                self.restart()
            else:
                from src.scenes.augment_scene import next_draft
                self.match.first = self.result
                return next_draft(self.match, [(CHO, "증강 선택"), (HAN, "증강 선택")], self.result)
        return None

    def draw(self, img, draw, now):
        big, small = ui.big_font(), ui.hud_font()
        ui.hud(draw, "선공 정하기", theme.WHITE)
        ui.panel(draw, (16, 62, 224, 178))
        if not self.showing:
            ui.center_text(draw, 80, f"{TEAM_NAME[self.team]} 가위바위보", big, theme.HUD_INK[self.team])
            for i, name in enumerate(RPS):
                x0 = 28 + i * 64
                ui.item_box(draw, (x0, 100, x0 + 56, 136), i == self.pick)
                draw.text((x0 + 28, 118), name, font=big, fill=theme.WHITE, anchor="mm")
            hint = "초는 골랐어요 · ←→ #5" if self.team == HAN else "←→ 고르기 · #5 결정"
            ui.center_text(draw, 160, hint, small, theme.GRAY)
        else:
            c, h = self.choice
            ui.center_text(draw, 88, f"초 {RPS[c]}  vs  한 {RPS[h]}", big, theme.WHITE)
            if self.result is None:
                ui.center_text(draw, 132, "비김! 다시", big, theme.YELLOW)
            else:
                ui.center_text(draw, 132, f"{TEAM_NAME[self.result]} 선공!", big, theme.HUD_INK[self.result])
