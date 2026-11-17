"""증강 공통 틀. 새 증강은 이 클래스를 상속해서 필요한 부분만 채우면 된다.

언제 쓰는지 (timing):
  - "instant": 고르자마자 적용
  - "active":  고르면 보유했다가, 내 턴 말 고르기 단계에서 #5로 원하는 때에 사용 (한 턴에 1개)

적용 시점:
  - on_pick:    적용하는 순간 (pick_count == 0)
  - on_pieces:  내 말을 pick_count개 고른 뒤 (pick_count > 0)
  - after_move: 매번 말이 다 멈출 때마다 (이 증강을 고른 팀이 있으면)

정해진 턴 동안만 가는 효과는 match.add_effect(team, turns, side, on_end)로 건다.
  side="own": 아군 턴만 셈, side="enemy": 상대 턴만 셈
  한 턴 = 한 팀이 말을 한 번 쏘고 모든 말이 완전히 멈춘 순간까지
"""


class Augment:
    timing = "instant"      # "instant" 또는 "active"
    pick_count = 0          # 적용할 때 내 말을 몇 개 골라야 하는지 (0이면 바로 적용)
    pick_label = "고를 말"   # 말을 고르는 동안 화면 위에 나오는 말
    pick_verb = "결정"       # 마지막 말을 고를 때 #5 버튼 안내

    def __init__(self, spec):
        self.id = spec["id"]
        self.name = spec["name"]
        self.params = spec.get("params", {})
        self.desc = spec["desc"].format(**self.params)   # 설명의 {mult} 같은 자리에 params 값이 들어감

    def can_offer(self, match, team):
        """이 팀에게 선택지로 보여 줄 수 있는지"""
        return True

    def can_use(self, match, team):
        """사용형일 때, 지금 쓸 수 있는지 (기본은 can_offer와 같음)"""
        return self.can_offer(match, team)

    def on_pick(self, match, team):
        pass

    def on_pieces(self, match, team, chosen):
        pass

    def after_move(self, match, teams, now):
        """화면에 띄울 알림 문구를 돌려주면 2초 동안 보여 줌 (없으면 None)"""
        return None
