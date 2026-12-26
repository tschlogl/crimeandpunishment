"""Mais minigames das cenas: a pagina rasgada, o toco de vela e a pechincha."""
import math, random, pygame
from mind_games import Game, CX, CY
from ui_widgets import C_GOLD, C_SUSP, C_REDEMP

INK, PAPER = (44, 32, 24), (206, 188, 150)
ART = (('Toda pessoa que traz uma', 'Every person who brings a'), ('palavra nova, por pequena', 'new word, however small'), ('que seja, há de ser, por sua', 'it may be, must by its very'), ('natureza, um transgressor.', 'nature be a transgressor.'), ('Do contrário, como sairia', 'Otherwise, how could it ever'), ('do trilho de todos os dias?', 'leave the common rut?'))


class Torn(Game):
    """Pagina rasgada: clique em duas tiras para troca-las de lugar."""
    secs = 60.0
    def __init__(self, res):
        super().__init__(res); self.o, self.sel = list(range(6)), None
        while sum(a == b for a, b in enumerate(self.o)) > 1: self.rnd.shuffle(self.o)
    def setup(self): self.secs = 100.0 if self.easy else 60.0
    def step(self, dt, mpos, held):
        if self.t >= self.secs: self.end(False)
    def cell(self, i): return pygame.Rect(CX - 230 + (9 if i % 2 else -9), 112 + i * 70, 460, 64)
    def click(self, pos):
        i = next((i for i in range(6) if self.cell(i).collidepoint(pos)), None)
        if i is None: return
        self.res.play_sfx('sfx_pagina', 0.6)
        if self.sel is None: self.sel = i; return
        self.o[i], self.o[self.sel], self.sel = self.o[self.sel], self.o[i], None
        if self.o == sorted(self.o): self.end(True)
    def draw(self, surf, now):
        for i, k in enumerate(self.o):
            r = self.cell(i).move(14 if self.sel == i else 0, 0); rnd = random.Random(k); top = [(r.x + x, r.y + rnd.randint(0, 7)) for x in range(0, 461, 23)]; bot = [(r.x + x, r.bottom - rnd.randint(0, 7)) for x in range(460, -1, -23)]
            pygame.draw.polygon(surf, PAPER if self.sel != i else (232, 214, 172), top + bot); pygame.draw.polygon(surf, (120, 100, 70), top + bot, 1); s = self.res.f_head.render(ART[k][self.lang], True, INK); surf.blit(s, s.get_rect(center=r.center))


class Candle(Game):
    """O toco de vela: proteja a chama do lado de onde vem o vento."""
    secs = 16.0
    def __init__(self, res): super().__init__(res); self.life, self.side, self.next = 0.8, 0, 1.4
    def step(self, dt, mpos, held):
        if self.t > self.next: self.side = self.rnd.choice([-1, 1]) if not self.side else (-self.side if self.rnd.random() < 0.6 else self.side); self.next = self.t + self.rnd.uniform(1.5, 2.5); self.res.play_sfx('sfx_sussurro', 0.3)
        guard = (mpos[0] - CX) * self.side > 30 and abs(mpos[0] - CX) < 260 and abs(mpos[1] - CY) < 210
        if self.side: self.life = min(1.0, self.life + dt * 0.12) if guard else self.life - dt * 0.34 * self.k()
        if self.life <= 0: self.end(False)
    def draw(self, surf, now):
        g = pygame.Surface((500, 500)); lv = max(0.05, self.life)
        for i in range(18): pygame.draw.circle(g, tuple(int(c * lv) for c in (i * 6, i * 4, i)), (250, 250), 250 - i * 13)
        surf.blit(g, (CX - 250, CY - 250), special_flags=pygame.BLEND_RGB_ADD); lean = -self.side * 26 * (1.15 - lv) + 3 * math.sin(now / 70); h = 30 + 50 * lv
        pygame.draw.rect(surf, (214, 200, 166), (CX - 17, CY + 40, 34, 110)); pygame.draw.ellipse(surf, (120, 92, 46), (CX - 66, CY + 140, 132, 26)); pygame.draw.polygon(surf, (252, 178, 72), [(CX - 13, CY + 30), (CX + lean, CY + 34 - h), (CX + 13, CY + 30)]); pygame.draw.circle(surf, (255, 236, 180), (CX, CY + 26), 10)
        if self.side:
            for i in range(7): x = CX + self.side * (330 - (now / 3 + i * 47) % 210); y = CY - 90 + i * 30; pygame.draw.line(surf, (150, 164, 186), (x, y), (x + self.side * 46, y - 4), 2)
        m = self.last or (CX, CY); d = 1 if m[0] > CX else -1; pygame.draw.arc(surf, (206, 164, 132), (m[0] - 30, m[1] - 60, 60, 120), -1.4 if d > 0 else 1.74, 1.4 if d > 0 else 4.54, 9); self.meter(surf, self.life, C_REDEMP if self.life > 0.35 else C_SUSP)


class Haggle(Game):
    """Pechincha: a oferta sobe, a paciencia acaba. Clique antes que ele guarde a bolsa."""
    secs = 20.0
    def __init__(self, res): super().__init__(res); self.offer, self.limit, self.shake = 1.0, self.rnd.uniform(5.0, 13.0), 0.0
    def step(self, dt, mpos, held):
        self.offer += dt * 0.62; self.shake = max(0.0, 1 - (self.limit - self.t) / (3.4 if self.easy else 2.2))
        if self.t >= self.limit: self.offer = 0; self.end(False)
    def click(self, pos): self.end(True) if self.t > 0.6 else None
    def draw(self, surf, now):
        j = int(5 * self.shake * math.sin(now / 28)); pygame.draw.ellipse(surf, (84, 58, 38), (CX - 90 + j, 250, 180, 190)); pygame.draw.ellipse(surf, (120, 84, 54), (CX - 70 + j, 262, 120, 120)); pygame.draw.rect(surf, (54, 36, 24), (CX - 40 + j, 226, 80, 34), border_radius=8)
        for i in range(int(self.offer)): pygame.draw.ellipse(surf, (150, 122, 54), (CX - 150 + (i % 8) * 38, 470 - (i // 8) * 14, 34, 16)); pygame.draw.ellipse(surf, (222, 192, 104), (CX - 150 + (i % 8) * 38, 467 - (i // 8) * 14, 34, 16))
        s = self.res.f_big.render(f'{int(self.offer)} R', True, C_GOLD); surf.blit(s, s.get_rect(center=(CX, 170))); self.meter(surf, 1 - self.shake, C_REDEMP if self.shake < 0.4 else C_SUSP)
