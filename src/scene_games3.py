"""Minigames dos encontros: as fontes do Jardim de Verao e as tres cartas de Hermann."""
import math, pygame
from mind_games import Game, CX, CY
from ui_widgets import C_GOLD, C_REDEMP

PAPER, INK, DUST, WATER = (206, 188, 150), (70, 54, 40), (150, 108, 62), (104, 146, 176)


class Fountains(Game):
    """Planta da cidade: tres fontes tem de alcancar todas as pracas empoeiradas. Clique poe uma fonte; a quarta tira a mais antiga."""
    secs = 45.0
    def __init__(self, res): super().__init__(res); self.put, self.r = [], 96
    def setup(self):
        self.r = 118 if self.easy else 96; self.secs = 80.0 if self.easy else 45.0; self.box = pygame.Rect(CX - 330, CY - 180, 660, 360); r = self.rnd; self.sq = []
        for x in (-205, 0, 205):   # tres grupos de pracas: cada um cabe no alcance de uma fonte
            c = (CX + x + r.randint(-30, 30), CY + r.randint(-70, 70)); a0 = r.uniform(0, 6.28); self.sq += [(c[0] + 66 * math.cos(a0 + k * 2.09), c[1] + 66 * math.sin(a0 + k * 2.09)) for k in range(3)]
    def wet(self, p): return any(math.hypot(p[0] - x, p[1] - y) <= self.r for x, y in self.put)
    def step(self, dt, mpos, held):
        if self.t >= self.secs: self.end(False)
    def click(self, pos):
        if not self.box.collidepoint(pos): return
        self.put = (self.put + [pos])[-3:]; self.res.play_sfx('sfx_pena', 0.7)
        if all(self.wet(p) for p in self.sq): self.end(True)
    def draw(self, surf, now):
        b = self.box; pygame.draw.rect(surf, (20, 14, 10), b.move(7, 9)); pygame.draw.rect(surf, PAPER, b); pygame.draw.rect(surf, INK, b, 2)
        for i in range(1, 8): pygame.draw.line(surf, (184, 164, 126), (b.x + i * b.w // 8, b.y), (b.x + i * b.w // 8 - 40, b.bottom), 7)
        for i in range(1, 5): pygame.draw.line(surf, (184, 164, 126), (b.x, b.y + i * b.h // 5), (b.right, b.y + i * b.h // 5 - 18), 7)
        veil = pygame.Surface(b.size, pygame.SRCALPHA); ghost = [self.last] if self.last and b.collidepoint(self.last) else []
        for i, (x, y) in enumerate(self.put + ghost): pygame.draw.circle(veil, (*WATER, 92 if i < len(self.put) else 40), (x - b.x, y - b.y), self.r); pygame.draw.circle(veil, (*INK, 120), (x - b.x, y - b.y), self.r, 1)
        surf.blit(veil, b)
        for i, p in enumerate(self.sq):
            w = self.wet(p); q = pygame.Rect(0, 0, 30, 30); q.center = p; pygame.draw.rect(surf, (92, 124, 84) if w else DUST, q); pygame.draw.rect(surf, INK, q, 2)
            if not w: pygame.draw.circle(surf, (196, 160, 112), (int(p[0] + 9 * math.sin(now / 420 + i)), int(p[1] - 4)), 6)
        for x, y in self.put:
            pygame.draw.circle(surf, INK, (x, y), 10); pygame.draw.circle(surf, (214, 230, 240), (x, y), 7)
            for k in range(6): a = k * 1.047; d = 12 + (now / 40 + k * 5) % 14; pygame.draw.circle(surf, WATER, (int(x + d * math.cos(a)), int(y + d * math.sin(a))), 2)
        self.meter(surf, sum(self.wet(p) for p in self.sq) / len(self.sq), C_REDEMP)


class Cards(Game):
    """Tres, sete, as: decore onde esta o as, siga as cartas viradas e escolha."""
    secs = 40.0
    def __init__(self, res): super().__init__(res); self.pos, self.moves, self.i, self.k0, self.pickd = [0, 1, 2], [], 0, 0.0, None
    def setup(self):
        self.n, self.v = (5, 0.62) if self.easy else (8, 0.42); last = None; self.ace = self.rnd.randrange(3); self.end_t = None
        for _ in range(self.n): m = self.rnd.choice([x for x in ((0, 1), (1, 2), (0, 2)) if x != last]); self.moves.append(m); last = m
    def step(self, dt, mpos, held):
        if self.t > 2.4 and self.i < self.n:
            self.k0 += dt / self.v
            if self.k0 >= 1: a, b = self.moves[self.i]; self.pos = [b if p == a else a if p == b else p for p in self.pos]; self.i += 1; self.k0 = 0.0; self.res.play_sfx('sfx_pagina', 0.35)
        if self.end_t is not None and self.t > self.end_t: self.end(self.pickd == self.ace)
        if self.t >= self.secs - 0.1 and self.end_t is None: self.end(False)
    def place(self, c):
        x = CX + (self.pos[c] - 1) * 220; y = CY + 10
        if self.i < self.n and self.k0:
            a, b = self.moves[self.i]
            if self.pos[c] in (a, b): o = b if self.pos[c] == a else a; k = self.k0 * self.k0 * (3 - 2 * self.k0); x += (o - self.pos[c]) * 220 * k; y += (-1 if self.pos[c] == a else 1) * 70 * math.sin(math.pi * k)
        return pygame.Rect(int(x) - 75, int(y) - 110, 150, 220)
    def click(self, pos):
        if self.i < self.n or self.pickd is not None: return
        self.pickd = next((c for c in range(3) if self.place(c).collidepoint(pos)), None)
        if self.pickd is not None: self.end_t = self.t + 1.5; self.res.play_sfx('sfx_pagina', 0.8)
    def spade(self, surf, x, y, s, col):
        for d in (-1, 1): pygame.draw.circle(surf, col, (int(x + d * s * 0.42), int(y + s * 0.22)), int(s * 0.46))
        pygame.draw.polygon(surf, col, [(x - s * 0.86, y + s * 0.1), (x, y - s), (x + s * 0.86, y + s * 0.1)]); pygame.draw.polygon(surf, col, [(x, y + s * 0.2), (x - s * 0.34, y + s), (x + s * 0.34, y + s)])
    def draw(self, surf, now):
        others = [c for c in range(3) if c != self.ace]
        for c in sorted(range(3), key=lambda c: self.place(c).y):
            r = self.place(c); up = self.t < 2.0 or self.pickd is not None; pygame.draw.rect(surf, (12, 8, 8), r.move(6, 8), border_radius=10); pygame.draw.rect(surf, (226, 212, 180) if up else (92, 28, 28), r, border_radius=10); pygame.draw.rect(surf, (60, 44, 34), r, 2, border_radius=10)
            if up:
                f = 'A' if c == self.ace else '37'[others.index(c)]; s = self.res.f_big.render(f, True, (34, 26, 26)); surf.blit(s, (r.x + 12, r.y + 6)); self.spade(surf, r.centerx, r.centery + 14, 34, (34, 26, 26))
            else:
                pygame.draw.rect(surf, (190, 150, 84), r.inflate(-18, -18), 2, border_radius=6)
                for k in range(-2, 3): pygame.draw.line(surf, (128, 58, 48), (r.x + 14, r.centery + k * 36 + 20), (r.right - 14, r.centery + k * 36 - 20), 2)
            if self.pickd == c or (self.i >= self.n and self.pickd is None and self.last and r.collidepoint(self.last)): pygame.draw.rect(surf, C_GOLD, r.inflate(8, 8), 3, border_radius=12)
