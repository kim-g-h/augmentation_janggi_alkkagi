"""장기 알까기 실행: python main.py  (끝내기: Ctrl + C)"""
from src.core.data import BALANCE
from src.core.hardware import InputReader, open_hardware
from src.core.loop import Game, run
from src.match import Match
from src.scenes.rps_scene import RpsScene
import src.augments  # noqa: F401  증강 파일이 data/augments.json과 짝이 맞는지 시작할 때 검사


def main():
    screen, read_raw = open_hardware()
    match = Match()
    inputs = InputReader(read_raw, BALANCE["input"]["repeat_delay"], BALANCE["input"]["repeat_rate"])
    run(Game(match, inputs, RpsScene(match)), screen)


if __name__ == "__main__":
    main()
