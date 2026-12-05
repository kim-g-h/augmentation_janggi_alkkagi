"""변화구: 고른 뒤부터 조준할 때 #5를 누른 채 조이스틱 ←→로 회전을 넣을 수 있다.
회전이 있는 말은 날아가며 휘고, 처음 부딪히면 회전이 사라진다 (휘는 정도는 balance.json physics.curve).
조작은 play_scene이 이 증강을 가졌는지(match.owned) 보고 켠다."""
from src.augments.base import Augment


class Curve(Augment):
    pass


AUGMENT = Curve
