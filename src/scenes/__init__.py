class Scene:
    """화면 단위. update는 다음 장면을 돌려주면 그 장면으로 바뀜 (그대로면 None)"""
    show_notice = True      # 화면 가운데 알림을 이 장면 위에 띄울지

    @property
    def state(self):
        """지금 단계 이름 (시험·디버그용)"""
        return type(self).__name__

    def update(self, inp, now):
        return None

    def draw(self, img, draw, now):
        pass
