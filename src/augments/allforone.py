from src.augments.base import Augment
from src.core.board import KING, OX, OY, GAP, initial_board
from src.piece import Piece

def king_spot(team):
    for(x,y), (t, kind) in initial_board().items():
        if t == team and kind == KING:
            return OX + x * GAP , OY + y * GAP

class Allforone(Augment):
    timing = "active"
    def on_pick(self, match, team):
        def start(m):
                self.gather(m, team)
        match.add_effect(team, 1, "own", start)
    def gather(self, match, team):
        mine = [p for p in match.pieces if p.alive and p.team == team]
        saved = [(p,p.x,p.y) for p in mine]
        for p in mine:
            p.alive = False

        x,y = king_spot(team)
        big = Piece(x, y, team, KING)
        big.m = sum(p.m for p in mine)
        big.r = self.params["radius"]
        match.pieces.append(big)

        def scatter(m):
            if not big.alive: 
                return
            m.pieces.remove(big)
            for p, px, py in saved:
                p.x, p.y,p.vx, p.vy = px, py, 0.0, 0.0
                p.alive = True
            
        
        
        
        match.add_effect(team, 1, "enemy", scatter)





AUGMENT = Allforone