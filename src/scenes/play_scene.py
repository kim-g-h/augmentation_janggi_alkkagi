"""게임 진행: 말 고르기(조이스틱) ↔ 조준(#6), #5 누르고 있으면 힘 모으기·떼면 발사,
말 고르기 단계에서 #5 → 보유한 사용형 증강 쓰기 (한 턴에 1개),
말이 다 멈추면 증강 확인 → 턴 끝(지속 효과 세기) → 승패 → 보너스 증강 → 다음 차례."""
import math

from src.augments import run_after_move
from src.core.board import CHO, HAN, TEAM_NAME, AIM_START
from src.core.data import BALANCE
from src.scenes import Scene
from src.physics import physics, moving
from src.ui import draw as ui, theme

STEP_NAME = {"select": "말 고르기", "aim": "조준", "move": ""}


class PlayScene(Scene):
    def __init__(self, match):
        self.match = match
        self.phase = "select"
        self.sel = match.first_piece(match.turn)
        self.angle = AIM_START[match.turn]
        self.power, self.pdir = 0.0, 1

    @property
    def state(self):
        return self.phase

    def update(self, inp, now):
        m = self.match
        shot = BALANCE["shot"]
        if self.phase == "select":
            for dx, dy in inp.taps:
                self.sel = m.neighbor(self.sel, m.turn, dx, dy)
            if inp.a_down and m.usable_hand(m.turn):
                from src.scenes.augment_scene import AugmentScene
                return AugmentScene(m, m.turn, mode="use", resume=self)   # 보유 증강 쓰기
            if inp.b_down:
                self.angle = AIM_START[m.turn]
                self.power, self.pdir = 0.0, 1
                self.phase = "aim"

        elif self.phase == "aim":
            if inp.left:
                self.angle -= shot["aim_step"]
            if inp.right:
                self.angle += shot["aim_step"]
            if inp.b_down:
                self.power = 0.0
                self.phase = "select"
            elif inp.a_now:
                self.power += self.pdir * shot["charge_step"]
                if self.power >= 1:
                    self.power, self.pdir = 1.0, -1
                elif self.power <= 0:
                    self.power, self.pdir = 0.0, 1
            if inp.a_up and self.phase == "aim":
                speed = max(shot["min_power"], self.power) * shot["max_speed"] * self.sel.speed
                self.sel.vx = math.cos(math.radians(self.angle)) * speed
                self.sel.vy = math.sin(math.radians(self.angle)) * speed
                self.power, self.pdir = 0.0, 1
                m.shot_counts = (m.count(CHO), m.count(HAN))
                self.phase = "move"

        elif self.phase == "move":
            physics(m.pieces)
            if not moving(m.pieces):
                return self.after_move(now)
        return None

    def after_move(self, now):
        from src.scenes.augment_scene import AugmentScene
        from src.scenes.over_scene import OverScene
        m = self.match
        run_after_move(m, now)
        counts = (m.count(CHO), m.count(HAN))   # 이번 공격 결과 (턴 끝 효과가 말을 바꾸기 전)
        m.end_turn(m.turn)               # 한 턴 끝: 쏜 말이 움직이고 모든 말이 멈춘 순간
        enemy = 1 - m.turn
        lost = m.shot_counts[m.turn] - counts[m.turn]
        killed = m.shot_counts[enemy] - counts[enemy]
        if 0 in counts:
            m.winner = None if counts[CHO] == counts[HAN] else (CHO if counts[CHO] else HAN)
            return OverScene(m)
        if lost == 0 and killed >= BALANCE["rules"]["bonus_kills"]:
            # 쏜 쪽 손실 없이 많이 잡음 → 당한 쪽이 보너스 증강
            m.say(f"{killed}개 잡힘! {TEAM_NAME[enemy]} 보너스 증강", now)
            return AugmentScene(m, enemy, bonus=True)
        m.turn = enemy
        self.sel = m.first_piece(m.turn)
        self.phase = "select"
        return None

    def draw(self, img, draw, now):
        m = self.match
        if self.phase in ("select", "aim"):
            ui.ring(draw, self.sel, theme.SELECT_RING)
        if self.phase == "aim":
            length = 20 + self.power * 45
            ex = self.sel.x + math.cos(math.radians(self.angle)) * length
            ey = self.sel.y + math.sin(math.radians(self.angle)) * length
            draw.line((self.sel.x, self.sel.y, ex, ey), fill=theme.AIM_LINE, width=2)
        ui.hud(draw, f"{TEAM_NAME[m.turn]} {STEP_NAME[self.phase]}", theme.HUD_INK[m.turn])
        ui.hud(draw, f"{m.count(CHO)}:{m.count(HAN)}", theme.WHITE, x=100)
        if self.phase == "select":
            n = len(m.usable_hand(m.turn))
            if n:
                ui.hud(draw, f"#5 증강 {n}", theme.GRAY, x=150)
        if self.phase == "aim":
            draw.rectangle((150, 4, 234, 13), outline=theme.GRAY)
            if self.power > 0:
                draw.rectangle((151, 5, 151 + int(82 * self.power), 12), fill=theme.POWER_BAR)
