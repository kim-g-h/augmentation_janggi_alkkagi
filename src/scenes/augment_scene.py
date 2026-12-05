"""증강 고르기·사용하기.
- 뽑기(mode="draft"): 랜덤 몇 개 중 하나 (반드시 고름). 시작 때와 중간 증강은 초 → 한, 보너스는 당한 팀 하나.
  queue에 남은 (팀, 제목)이 있으면 이어서 고르고, 다 고르면 next_turn 팀 차례로 게임을 이어 간다.
  고르자마자 적용(instant)이거나, 사용형(active)이면 보유 목록(match.hand)에 넣어 둔다.
  화면이 뜬 뒤 잠깐(input.screen_lock)은 #5를 무시하고, 고르면 "초 ○○ 획득" 알림을 잠깐(rules.pick_notice) 보여 준다.
- 사용(mode="use"): 내 턴 말 고르기 단계에서 #5 → 보유한 사용형 증강 중 하나를 쓴다 (한 턴에 1개).
  #6이면 안 쓰고 돌아감.
고른 증강이 말을 골라야 하면(말 합치기 등) 이어서 조이스틱으로 내 말을 고른다."""
from src.augments import draw_options
from src.core.board import TEAM_NAME, H
from src.core.data import BALANCE
from src.scenes import Scene
from src.ui import draw as ui, theme


def next_draft(match, queue, next_turn):
    """queue [(팀, 제목), ...]에서 고를 증강이 남아 있는 첫 뽑기 장면.
    다 가져서 고를 게 없는 팀은 건너뛰고, 남은 뽑기가 없으면 next_turn 팀 차례로 게임"""
    from src.scenes.play_scene import PlayScene
    queue = list(queue)
    while queue:
        (team, title), queue = queue[0], queue[1:]
        scene = AugmentScene(match, team, title=title, queue=queue, next_turn=next_turn)
        if scene.options:
            return scene
    match.turn = next_turn
    return PlayScene(match)


class AugmentScene(Scene):
    def __init__(self, match, team, mode="draft", resume=None,
                 title="증강 선택", queue=(), next_turn=None):
        self.match, self.team = match, team
        self.mode = mode
        self.title = title           # 뽑기 화면 제목: 증강 선택 / 보너스 증강 / 중간 증강
        self.queue = list(queue)     # 이어서 고를 [(팀, 제목), ...]
        self.next_turn = next_turn   # 다 고른 뒤 차례인 팀
        self.resume = resume     # 사용 모드: 끝나면 돌아갈 게임 장면
        if mode == "use":
            self.options = match.usable_hand(team)
        else:
            self.options = draw_options(match, team)
        self.pick = 0
        self.aug = None          # 고른 증강 (말을 고르는 중일 때)
        self.chosen = []         # 고른 말들
        self.cursor = None
        self.opened = None       # 화면이 처음 뜬 시각
        self.leave_at = None     # 뽑기: 획득 알림을 보여 주고 넘어갈 시각
        self.note = ""           # 뽑기: 화면이 뜰 때 떠 있던 알림 (보너스·승급). 목록이 알림을 가리니 제목 아래에 보여 줌

    @property
    def state(self):
        if self.aug is not None:
            return "merge"
        return "use" if self.mode == "use" else "aug"

    @property
    def show_notice(self):
        # 증강 목록 위에는 알림을 띄우지 않음 (고른 뒤 획득 알림만)
        return self.aug is not None or self.leave_at is not None

    def leave(self, now):
        """뽑기에서 고른 뒤: 획득 알림을 잠깐 보여 주고 다음으로"""
        wait = BALANCE["rules"]["pick_notice"]
        if wait <= 0:
            return self.finish()
        self.leave_at = now + wait
        return None

    def update(self, inp, now):
        if self.opened is None:
            self.opened = now
            if self.mode == "draft" and now < self.match.notice_until:
                self.note = self.match.notice
        if self.leave_at is not None:
            return self.finish() if now >= self.leave_at else None
        if self.mode == "draft" and now - self.opened < BALANCE["input"]["screen_lock"]:
            return None      # 말이 멈추는 순간 누른 #5로 모르고 골라지지 않게 잠깐 입력을 무시
        if self.aug is None:
            for dx, dy in inp.taps:
                if dy:
                    self.pick = (self.pick + dy) % len(self.options)
            if self.mode == "use" and inp.b_down:
                return self.resume                       # 안 쓰고 돌아감
            if inp.a_down:
                aug = self.options[self.pick]
                if self.mode == "draft":
                    self.match.owned[self.team].append(aug.id)
                    self.match.say(f"{TEAM_NAME[self.team]} {aug.name} 획득", now,
                                   BALANCE["rules"]["pick_notice"])
                    if aug.timing == "active":
                        self.match.hand[self.team].append(aug)
                        return self.leave(now)
                if aug.pick_count:
                    self.aug, self.chosen = aug, []
                    self.cursor = self.match.first_piece(self.team)
                else:
                    aug.on_pick(self.match, self.team)
                    return self.leave(now) if self.mode == "draft" else self.finish(aug)
        else:
            for dx, dy in inp.taps:
                self.cursor = self.match.neighbor(self.cursor, self.team, dx, dy)
            if inp.b_down:
                if not self.chosen and self.mode == "use":
                    self.aug = None                      # 증강 목록으로 돌아감
                self.chosen = []
            elif inp.a_down and self.cursor not in self.chosen:
                self.chosen.append(self.cursor)
                if len(self.chosen) == self.aug.pick_count:
                    self.aug.on_pieces(self.match, self.team, self.chosen)
                    return self.finish(self.aug)
        return None

    def finish(self, used=None):
        """사용 모드면 게임으로 돌아감. 뽑기 모드면 다음 팀이 고르거나, 다 골랐으면 next_turn 팀 차례로"""
        m = self.match
        if self.mode == "use":
            m.hand[self.team].remove(used)
            m.used_turn[self.team] = m.turn_count
            if not self.resume.sel.alive:                # 고르던 말이 합쳐져 사라졌으면
                self.resume.sel = m.first_piece(self.team)
            return self.resume
        return next_draft(m, self.queue, self.next_turn)

    def draw(self, img, draw, now):
        big, small = ui.big_font(), ui.hud_font()
        ink = theme.HUD_INK[self.team]
        if self.aug is None:
            use = self.mode == "use"
            ui.hud(draw, "증강 사용" if use else "증강 선택", theme.WHITE)
            n = len(self.options)
            extra = 16 if self.note else 0       # 보너스·승급 알림 한 줄
            height = n * 38 + 66 + extra
            top = (H - height) // 2
            ui.panel(draw, (16, top, 224, top + height))
            if use:
                title = f"{TEAM_NAME[self.team]} 보유 증강"
            else:
                title = f"{TEAM_NAME[self.team]} {self.title}"
            ui.center_text(draw, top + 16, title, big, ink)
            if self.note:
                ui.center_text(draw, top + 33, self.note, small, theme.YELLOW)
            top += extra
            for i, aug in enumerate(self.options):
                y0 = top + 32 + i * 38
                ui.item_box(draw, (28, y0, 212, y0 + 34), i == self.pick)
                name = aug.name + (" (사용형)" if aug.timing == "active" and not use else "")
                draw.text((36, y0 + 3), name, font=big, fill=theme.WHITE)
                draw.text((36, y0 + 20), aug.desc, font=small, fill=theme.DESC)
            hint = "↑↓ 고르기 · #5 사용 · #6 취소" if use else "↑↓ 고르기 · #5 결정"
            ui.center_text(draw, top + n * 38 + 50, hint, small, theme.GRAY)
        else:
            for p in self.chosen:
                ui.ring(draw, p, theme.FIRST_PICK_RING)
            ui.ring(draw, self.cursor, theme.SELECT_RING)
            n = len(self.chosen) + 1
            ui.hud(draw, f"{TEAM_NAME[self.team]} {self.aug.pick_label} {n}/{self.aug.pick_count}", ink)
            if not self.chosen:
                hint = "#5 선택 #6 뒤로" if self.mode == "use" else "#5 선택"
            elif n == self.aug.pick_count:
                hint = f"#5 {self.aug.pick_verb} #6 취소"
            else:
                hint = "#5 선택 #6 취소"
            ui.hud(draw, hint, theme.GRAY, x=118)
