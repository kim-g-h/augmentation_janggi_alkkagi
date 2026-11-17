"""[고정] TFT 화면과 버튼·조이스틱. 하드웨어 라이브러리는 open_hardware() 안에서만 불러온다
(그래서 노트북에서 시험할 때도 다른 파일들을 그대로 불러올 수 있음)."""
from dataclasses import dataclass, field

# 버튼 이름 → GPIO 핀 이름 (Adafruit 1.3" TFT Bonnet)
PINS = {"up": "D17", "down": "D22", "left": "D27", "right": "D23", "a": "D5", "b": "D6"}
DIRECTIONS = {"up": (0, -1), "down": (0, 1), "left": (-1, 0), "right": (1, 0)}


@dataclass
class Inputs:
    """한 스텝(1/60초) 동안의 입력. a = #5 버튼, b = #6 버튼"""
    taps: list = field(default_factory=list)   # 조이스틱 방향 (처음 누를 때 + 누르고 있으면 반복)
    a_now: bool = False
    a_down: bool = False
    a_up: bool = False
    b_down: bool = False
    left: bool = False                         # 누르고 있는 동안 계속 True
    right: bool = False


class InputReader:
    """버튼의 현재 상태(read_raw)를 매 스텝 Inputs로 바꿈: 눌림/뗌 순간, 조이스틱 반복"""

    def __init__(self, read_raw, repeat_delay, repeat_rate):
        self.read_raw = read_raw
        self.repeat_delay, self.repeat_rate = repeat_delay, repeat_rate
        self.held = {k: None for k in DIRECTIONS}
        self.last_rep = {k: 0.0 for k in DIRECTIONS}
        self.a_prev = self.b_prev = False

    def poll(self, now):
        raw = self.read_raw()
        a_now, b_now = raw["a"], raw["b"]
        inp = Inputs(a_now=a_now, a_down=a_now and not self.a_prev, a_up=self.a_prev and not a_now,
                     b_down=b_now and not self.b_prev, left=raw["left"], right=raw["right"])
        self.a_prev, self.b_prev = a_now, b_now
        for k, d in DIRECTIONS.items():
            if raw[k]:
                if self.held[k] is None:
                    self.held[k] = self.last_rep[k] = now
                    inp.taps.append(d)
                elif now - self.held[k] >= self.repeat_delay and now - self.last_rep[k] >= self.repeat_rate:
                    self.last_rep[k] = now
                    inp.taps.append(d)
            else:
                self.held[k] = None
        return inp


class Screen:
    def __init__(self, disp):
        self.disp = disp

    def show(self, img):
        self.disp.image(img, 180)   # 이 보드는 그림을 180도 돌려야 바로 보임


def open_hardware():
    """화면과 버튼을 열고 (Screen, read_raw)를 돌려줌"""
    import board, digitalio
    from adafruit_rgb_display import st7789

    cs = digitalio.DigitalInOut(board.CE0)
    dc = digitalio.DigitalInOut(board.D25)
    rst = digitalio.DigitalInOut(board.D24)
    bl = digitalio.DigitalInOut(board.D26)
    bl.switch_to_output()
    bl.value = True
    disp = st7789.ST7789(board.SPI(), width=240, height=240, rotation=0,
                         cs=cs, dc=dc, rst=rst, baudrate=24000000,
                         y_offset=80)              # 이 보드는 80줄 건너뛰어야 화면 전체가 보임

    def btn(pin):
        d = digitalio.DigitalInOut(getattr(board, pin))
        d.direction = digitalio.Direction.INPUT
        d.pull = digitalio.Pull.UP
        return d

    buttons = {name: btn(pin) for name, pin in PINS.items()}

    def read_raw():
        return {name: not b.value for name, b in buttons.items()}   # 풀업: 누르면 False

    return Screen(disp), read_raw
