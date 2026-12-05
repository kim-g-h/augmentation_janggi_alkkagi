# 장기 알까기

라즈베리파이 5 + 1.3" TFT(240×240) + 조이스틱·버튼 2개로 하는 2인용 장기 알까기.
장기판과 장기말만 쓰고, **상대 말을 전부 판 밖으로 떨어뜨리면 승리**한다.
게임 라이브러리 없이 PIL(그리기) + Blinka(GPIO)만 사용.

## 실행

```bash
cd ~/janggi-alkkagi
source ~/env/bin/activate
python main.py
```

끝내기: 터미널에서 `Ctrl + C`

## 조작

| 장면 | 입력 | 동작 |
|---|---|---|
| 가위바위보 | ←→ / #5 | 고르기 / 결정 (초가 먼저, 한이 다음) |
| 증강 선택 | ↑↓ / #5 | 랜덤 3개 중 고르기 / 결정 |
| 말 고르기 (증강) | 조이스틱 / #5 / #6 | 내 말 이동 / 선택 / 첫 선택 취소 (사용 중이면 목록으로) |
| 말 고르기 | 조이스틱 / #5 / #6 | 쏠 내 말 이동 / 보유 증강 쓰기 / 조준으로 |
| 증강 사용 | ↑↓ / #5 / #6 | 보유 증강 고르기 / 사용 / 안 쓰고 돌아가기 |
| 조준 | ←→ / #5 누르기 / #5 떼기 / #6 | 방향 / 힘 모으기 / 발사 / 말 고르기로 |
| 조준 (변화구 보유) | #5 누른 채 ←→ | 회전 넣기 (→로 넣으면 조준이 →로 돌 때와 같은 쪽으로 휨, 화면 위 파란 게이지) |
| 게임 끝 | #5 | 새 판 |

## 규칙

- 가위바위보로 선공을 정하고, 초 → 한 순서로 증강을 하나씩 고른다.
- 말은 크기별로 무게·미끄러짐·속도·파워가 다르다 (왕 > 차·포·상·마 > 사·졸).
- **왕이 살아 있는 동안** 그 팀 말 전부(왕 포함) 파워가 **5%** 높다. 왕이 떨어지면 바로 사라진다 (프로모션으로 생긴 왕, 왕이 들어간 합친 말도 왕으로 친다). 화면 위 말 개수 앞 왕관이 노랑이면 보너스 켜짐, 회색이면 꺼짐.
- **4라운드마다** (1라운드 = 두 팀이 한 번씩 쏨, 즉 8턴마다) **중간 증강**을 초 → 한 순서로 하나씩 고른다. 지금 라운드는 화면 위 오른쪽 끝 `R3`처럼 표시.
- 한 번 쏜 차례에 **쏜 쪽 손실 없이 상대 말을 4개 이상** 떨어뜨리면, 당한 쪽이 **보너스 증강**을 하나 고른다. 중간 증강과 같은 때면 보너스를 먼저 고른다.
- **한 턴** = 한 팀이 말을 한 번 쏘고 모든 말이 완전히 멈춘 순간까지. 내 팀 턴은 "아군 턴", 상대 팀 턴은 "상대 턴".
- **한 팀이 한 번 고른 증강은 그 팀에게 다시 나오지 않는다** (사용형은 써서 없어져도 마찬가지, 상대 팀은 고를 수 있음). 고를 게 하나도 안 남으면 그 뽑기는 건너뛴다.
- 증강은 두 종류:
  - **즉시형**: 고르자마자 적용 (전체 저항성+, 파워+, 파워 약화, 축소, 프로모션, 변화구)
  - **사용형**: 고르면 보유했다가, 내 턴 말 고르기 단계에서 **#5**로 원하는 때에 사용 (말 합치기, 부동, 유령). **한 턴에 1개**까지. 화면 위 `#5 증강 N`은 지금 쓸 수 있는 개수.

## 폴더 구성

```
main.py              실행 파일
assets/              폰트(fonts/D2Coding.ttc), 이미지(images/)
data/                자주 조절하는 값 (코드 수정 없이 여기만)
  balance.json         말 능력치, 발사·물리 값, 규칙 숫자, 입력 반복 속도
  augments.json        증강 목록 (이름·설명·숫자)
src/core/            [고정] 하드웨어, 장기판 배치·좌표, 데이터·에셋 불러오기, 게임 루프
src/piece.py         말(Piece)
src/physics.py       물리 (이동·충돌·판 밖)
src/augments/        증강 — 하나에 파일 하나
src/scenes/          장면: 가위바위보 → 증강 선택 → 게임 진행 → 게임 끝
src/ui/              색·글자 크기, 공용 그리기
src/match.py         한 판의 공유 상태 (말, 차례, 팀별 증강, 알림)
```

## data/balance.json 값

말 종류 글자: `K` 왕, `C` 차, `P` 포, `M` 마, `S` 상, `A` 사, `J` 졸. `default`는 따로 적지 않은 말(차·포·마·상)에 쓰인다.

| 값 | 뜻 |
|---|---|
| pieces.*.radius | 말 크기(반지름, px) |
| pieces.*.mass | 무게 (무거울수록 덜 밀림) |
| pieces.*.slide | 매 스텝 속도에 곱하는 값 (1에 가까울수록 잘 미끄러짐) |
| pieces.*.speed | 발사 속도 배율 |
| pieces.*.power | 부딪힌 상대를 미는 힘 배율 |
| shot.max_speed | 최대 발사 속도 (px/스텝) |
| shot.min_power | 가장 약하게 쏠 때 힘 (0~1) |
| shot.charge_step | #5를 누르고 있을 때 힘이 차는 속도 |
| shot.aim_step | 조준이 한 스텝에 도는 각도 |
| shot.spin_step | 변화구: #5를 누른 채 ←→일 때 한 스텝에 바뀌는 회전 (회전은 -1~1) |
| physics.bounce | 부딪힌 뒤 공격한 말이 튕기는 정도 |
| physics.stop | 이 속도보다 느리면 멈춘 것으로 봄 |
| physics.max_move | 한 번에 움직이는 최대 거리 (빠른 말이 뚫고 지나가지 않게) |
| physics.curve | 회전 1일 때 한 스텝에 꺾이는 각도 (라디안, 클수록 많이 휨) |
| physics.spin_decay | 매 스텝 회전에 곱하는 값 (작을수록 휘는 게 빨리 끝남) |
| rules.aug_choices | 증강 선택 때 보여 줄 개수 |
| rules.bonus_kills | 보너스 증강 조건 (한 번에 잡힌 개수) |
| rules.mid_aug_rounds | 몇 라운드마다 중간 증강을 고르는지 (1라운드 = 두 팀이 한 번씩) |
| rules.king_power | 왕이 살아 있는 팀의 파워 배율 (1.05 = 5% 높음) |
| rules.pick_notice | 증강을 고른 뒤 "초 ○○ 획득" 알림을 보여 주는 시간(초) |
| input.repeat_delay / repeat_rate | 조이스틱을 누르고 있을 때 반복 시작 시간 / 간격 |
| input.screen_lock | 증강 뽑기·게임 끝 화면이 뜬 뒤 버튼을 무시하는 시간(초). 말이 멈출 때 누른 #5로 모르고 골라지거나 넘어가는 것 방지 |

## 새 증강 추가하기

1. `data/augments.json`에 한 항목 추가
   ```json
   {"id": "shield", "name": "방패", "desc": "왕 무게 {mult}배", "params": {"mult": 2.0}}
   ```
   `desc`의 `{mult}` 자리에는 `params` 값이 들어간다.
2. `src/augments/shield.py` (파일 이름 = id)
   ```python
   from src.augments.base import Augment

   class Shield(Augment):
       # timing = "active"                     → 뽑으면 보유, #5로 원하는 때에 사용 (기본 "instant": 바로 적용)
       def on_pick(self, match, team):          # 적용하는 순간
           ...
       # pick_count = 2 + on_pieces(...)       → 말을 골라서 적용
       # after_move(self, match, teams, now)   → 말이 다 멈출 때마다
       # can_use(self, match, team)            → 사용형일 때 지금 쓸 수 있는지

   AUGMENT = Shield
   ```
   정해진 턴 동안만 가는 효과는 `match.add_effect(team, 턴 수, side, on_end)`로 건다.
   `side="own"`이면 아군 턴만, `"enemy"`면 상대 턴만 세고, 다 지나면 `on_end(match)`가 불린다.
   ```python
   def on_pick(self, match, team):
       mine = [p for p in match.pieces if p.alive and p.team == team]
       for p in mine: p.res *= 2                              # 효과 시작
       def undo(m):
           for p in mine: p.res /= 2                          # 효과 끝
       match.add_effect(team, 1, "enemy", undo)               # 상대 턴 1번 동안
   ```

id에 맞는 파일이 없으면 게임 시작 때 바로 알려 준다.

## 이미지 바꾸기

`assets/images/pieces/{cho|han}_{말 글자}.png` (예: `cho_K.png`)를 넣으면 그 말은 그 그림으로 그려진다.
없으면 코드로 그린 말을 쓴다. 화면이 작아서 **말 크기(지름 17~23px)에 맞춘 픽셀 아트**가 가장 선명하다.
