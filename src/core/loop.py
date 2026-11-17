"""[고정] 게임 루프: 진행은 1초에 60번, 그리기는 1초에 20번. 장면(Scene)을 바꿔 가며 진행한다."""
import time
from PIL import Image, ImageDraw

from src.core.board import W, H
from src.ui import draw as ui

STEP = 1 / 60
FPS = 20


class Game:
    def __init__(self, match, inputs, first_scene):
        self.match = match
        self.inputs = inputs
        self.scene = first_scene

    def step(self, now):
        nxt = self.scene.update(self.inputs.poll(now), now)
        if nxt is not None:
            self.scene = nxt

    def render(self, img, draw, now):
        ui.draw_world(img, draw, self.match)
        self.scene.draw(img, draw, now)
        if self.scene.show_notice:
            ui.draw_notice(draw, self.match, now)


def run(game, screen):
    img = Image.new("RGB", (W, H))
    draw = ImageDraw.Draw(img)
    prev = time.monotonic()
    acc = 0.0
    try:
        while True:
            now = time.monotonic()
            acc += now - prev
            prev = now
            if acc > 0.25:          # 너무 밀리면 따라잡지 않고 버림
                acc = 0.0
            while acc >= STEP:
                game.step(now)
                acc -= STEP
            game.render(img, draw, now)
            screen.show(img)
            time.sleep(max(0, 1 / FPS - (time.monotonic() - now)))
    except KeyboardInterrupt:
        draw.rectangle((0, 0, W, H), fill=(0, 0, 0))
        screen.show(img)
