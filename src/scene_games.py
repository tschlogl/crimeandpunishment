"""Minigames das cenas do livro. Curtos, ligados ao que acontece, e perder so muda a cena."""
import math, random, pygame
from mind_games import Game, W, H, CX, CY
from scene_games2 import Torn, Candle, Haggle, INK, PAPER
from scene_games3 import Fountains, Cards
from ui_widgets import C_GOLD, C_TEXT, C_SUSP, C_REDEMP, wrap_text


def paper(surf, r):
    pygame.draw.rect(surf, (20, 14, 10), pygame.Rect(r).move(6, 8)); pygame.draw.rect(surf, PAPER, r)
    for i in range(6): pygame.draw.rect(surf, tuple(c - 7 * (6 - i) for c in PAPER), pygame.Rect(r).inflate(-2 * i, -2 * i), 1)


class Duel(Game):
    """Compostura: o pulso sobe sozinho enquanto voce segura e cai quando solta. Fique na faixa calma, que se move com as perguntas."""
    secs = 16.0
    def __init__(self, res): super().__init__(res); self.x, self.v, self.good, self.tot, self.ph, self.trail = 0.5, 0.0, 0.0, 0.0, self.rnd.uniform(0, 6), []
    def zone(self): a = self.t * 0.55 + self.ph; return 0.5 + 0.24 * math.sin(a) + 0.09 * math.sin(a * 2.7), (0.15 if self.easy else 0.105)
    def step(self, dt, mpos, held):
        self.v += ((1.25 if held else -1.15) + 0.35 * math.sin(self.t * 5.1)) * dt; self.v *= 0.985; self.x += self.v * dt
        if not 0 < self.x < 1: self.x = min(1, max(0, self.x)); self.v *= -0.25
        c, w = self.zone(); on = abs(self.x - c) < w; self.trail = (self.trail + [(self.x, c, w)])[-190:]
        if self.t > 1.5: self.tot += dt; self.good += dt * on
        if self.t >= self.secs: self.end(self.score() >= (0.42 if self.easy else 0.55))
    def score(self): return self.good / self.tot if self.tot else 1.0
    def draw(self, surf, now):
        x0, y0, h = CX - 380, 150, 340; pygame.draw.rect(surf, (16, 12, 11), (x0, y0, 760, h)); pygame.draw.rect(surf, (120, 96, 52), (x0, y0, 760, h), 2); Y = lambda v: y0 + h - 8 - v * (h - 16)
        for i, (v, c, w) in enumerate(self.trail): x = x0 + 760 - (len(self.trail) - i) * 4; pygame.draw.line(surf, (46, 62, 54), (x, Y(c + w)), (x, Y(c - w)), 4)
        pts = [(x0 + 760 - (len(self.trail) - i) * 4, Y(v)) for i, (v, _, _) in enumerate(self.trail)]
        if len(pts) > 1: pygame.draw.lines(surf, C_REDEMP if abs(self.x - self.zone()[0]) < self.zone()[1] else C_SUSP, False, pts, 3)
        pygame.draw.circle(surf, C_TEXT, pts[-1] if pts else (x0, y0), 7); self.meter(surf, self.score(), C_REDEMP if self.score() >= 0.55 else C_SUSP)


HEADS = (('Izler apresenta seu jardim de águas', 'Izler presents his mineral garden'), ('Os astecas chegam à cidade', 'The Aztecs arrive in the city'), ('Bartola encanta o público', 'Bartola enchants the public'), ('Massimo: nova apresentação', 'Massimo: a new performance'),
         ('Mulher cai de uma escada', 'Woman falls down a staircase'), ('Comerciante arde pela bebida', 'Tradesman burnt by drink'), ('Incêndio no bairro de Peski', 'Fire in the Peski quarter'), ('Outro incêndio na Petersbúrgskaia', 'Another fire on the Petersburg Side'),
         ('Preço do pão sobe outra vez', 'Bread price rises again'), ('Vapor atrasado em Kronstadt', 'Steamer delayed at Kronstadt'), ('Cão perdido, recompensa', 'Lost dog, reward'), ('Calor bate todas as marcas', 'Heat breaks all records'))
CRIME = (('Usurária e irmã mortas em casa', 'Pawnbroker and sister killed at home'), ('Pintor de paredes é interrogado', 'House painter questioned'), ('Penhores: polícia chama os donos', 'Pledges: police call the owners'))


class Headlines(Game):
    """Jornal: achar as tres noticias do crime no meio das outras."""
    secs = 26.0
    def __init__(self, res):
        super().__init__(res); it = [(h, False) for h in self.rnd.sample(HEADS, 9)] + [(h, True) for h in CRIME]; self.rnd.shuffle(it); self.found, self.bad = set(), 0
        self.cells = [(pygame.Rect(CX - 390 + (i % 3) * 262, 116 + (i // 3) * 108, 252, 100), h, c) for i, (h, c) in enumerate(it)]
    def setup(self): self.secs = 40.0 if self.easy else 26.0
    def step(self, dt, mpos, held):
        if self.t >= self.secs: self.end(False)
    def click(self, pos):
        for i, (r, h, c) in enumerate(self.cells):
            if r.collidepoint(pos) and i not in self.found:
                if c: self.found.add(i); self.res.play_sfx('sfx_pagina', 0.8)
                else: self.bad += 1; self.t += 2.5; self.res.play_sfx('sfx_batida', 0.3)
        if len(self.found) == 3: self.end(True)
    def draw(self, surf, now):
        paper(surf, (CX - 410, 84, 820, 486)); rnd = random.Random(7)
        for i, (r, h, c) in enumerate(self.cells):
            ls = wrap_text(h[self.lang], self.res.f_press, r.w - 16)
            for j, l in enumerate(ls): surf.blit(self.res.f_press.render(l, True, INK), (r.x + 8, r.y + 4 + j * 18))
            for k in range(len(ls) * 18 + 12, 94, 8): pygame.draw.line(surf, (142, 126, 98), (r.x + 8, r.y + k), (r.x + 8 + rnd.randint(150, 232), r.y + k))
            if i in self.found: pygame.draw.ellipse(surf, (150, 34, 26), r.inflate(-4, -30).move(0, -14), 3)
            elif self.last and r.collidepoint(self.last): pygame.draw.rect(surf, (120, 92, 56), r, 1)


class Stone(Game):
    """Esconder o roubo: segure para erguer a pedra, solte quando alguem aparecer no portao."""
    secs = 24.0
    def __init__(self, res): super().__init__(res); self.up, self.walk, self.next, self.seen = 0.0, -1.0, 2.6, 0.0
    def step(self, dt, mpos, held):
        if self.walk < 0 and self.t > self.next: self.walk = 0.0; self.res.play_sfx('sfx_passos', 0.7)
        if self.walk >= 0:
            self.walk += dt / 2.6
            if self.walk >= 1: self.walk = -1.0; self.next = self.t + self.rnd.uniform(1.4, 2.8)
        if held: self.up += dt * (0.13 if not self.easy else 0.17)
        if held and 0.22 < self.walk < 0.8: self.seen += dt * (0.95 * self.k())
        if self.seen >= 1: self.end(False)
        elif self.up >= 1: self.end(True)
        elif self.t >= self.secs: self.end(False)
    def draw(self, surf, now):
        pygame.draw.rect(surf, (30, 27, 27), (CX - 420, 100, 840, 420)); pygame.draw.rect(surf, (58, 50, 44), (CX - 420, 420, 840, 100))
        for i in range(12): pygame.draw.line(surf, (44, 38, 35), (CX - 420 + i * 70, 100), (CX - 420 + i * 70, 420), 2)
        pygame.draw.rect(surf, (118, 124, 134) if self.walk < 0 else (150, 140, 116), (CX + 150, 200, 150, 220)); pygame.draw.rect(surf, (70, 56, 40), (CX + 150, 200, 150, 220), 6)
        if self.walk >= 0: x = CX + 160 + 130 * self.walk; pygame.draw.circle(surf, (14, 12, 12), (x, 262), 17); pygame.draw.polygon(surf, (14, 12, 12), [(x - 22, 418), (x - 15, 280), (x + 15, 280), (x + 22, 418)])
        lift = 46 * min(1, self.up * 1.3); pygame.draw.ellipse(surf, (12, 9, 8), (CX - 300, 440, 220, 50)); pygame.draw.polygon(surf, (112, 104, 98), [(CX - 310, 470), (CX - 280, 412 - lift), (CX - 130, 400 - lift), (CX - 70, 468)]); pygame.draw.polygon(surf, (150, 140, 130), [(CX - 280, 412 - lift), (CX - 130, 400 - lift), (CX - 150, 424 - lift), (CX - 270, 432 - lift)])
        self.meter(surf, self.up, C_GOLD); pygame.draw.rect(surf, C_SUSP, (CX - 190, 582, int(380 * min(1, self.seen)), 5))


class Crowd(Game):
    """Praca cheia: seguir o desconhecido sem esbarrar em ninguem."""
    secs = 18.0
    def __init__(self, res): super().__init__(res); self.y, self.ppl, self.nxt, self.hits, self.inv = CY, [], 0.6, 0, 0.0
    def step(self, dt, mpos, held):
        self.y += (max(130, min(510, mpos[1])) - self.y) * min(1, dt * 7); self.inv = max(0.0, self.inv - dt)
        if self.t > self.nxt and self.t < self.secs - 2: self.nxt = self.t + max(0.34, 0.72 - self.t * 0.018) / self.k(); self.ppl.append([CX + 460, int(max(130, min(510, self.y + self.rnd.randint(-40, 40)))) if self.rnd.random() < 0.45 else self.rnd.randint(130, 510), self.rnd.uniform(210, 330), self.rnd.randint(0, 3)])
        for p in self.ppl: p[0] -= p[2] * dt
        self.ppl = [p for p in self.ppl if p[0] > CX - 470]
        if not self.inv and any(math.hypot(p[0] - (CX - 260), p[1] - self.y) < 33 for p in self.ppl): self.hits += 1; self.inv = 1.0; self.res.play_sfx('sfx_batida', 0.4)
        if self.hits >= 4: self.end(False)
    def man(self, surf, x, y, col, hat=False):
        pygame.draw.ellipse(surf, (10, 8, 8), (x - 20, y + 14, 40, 14)); pygame.draw.ellipse(surf, col, (x - 17, y - 10, 34, 34)); pygame.draw.circle(surf, tuple(min(255, c + 46) for c in col), (x, y - 14), 10)
        if hat: pygame.draw.ellipse(surf, (18, 14, 14), (x - 14, y - 24, 28, 12))
    def draw(self, surf, now):
        surf.set_clip((CX - 440, 100, 880, 440)); surf.fill((54, 46, 40))
        for i in range(-1, 14):
            for j in range(9): pygame.draw.rect(surf, (64, 55, 48), ((CX - 440 + i * 70 - int(self.t * 120) % 70 + (j % 2) * 35), 100 + j * 50, 66, 46), 1)
        for p in self.ppl: self.man(surf, p[0], p[1], ((86, 66, 50), (70, 74, 86), (96, 56, 48), (74, 82, 62))[p[3]])
        self.man(surf, CX + 190 + 20 * math.sin(self.t), CY + 130 * math.sin(self.t * 0.6), (36, 32, 34), True)
        if not self.inv or int(now / 90) % 2: self.man(surf, CX - 260, self.y, (120, 92, 60))
        surf.set_clip((0, 48, W, H - 96)); self.meter(surf, self.hits / 4, C_SUSP if self.hits > 1 else C_GOLD)


MORE = {'duel': Duel, 'headlines': Headlines, 'stone': Stone, 'crowd': Crowd, 'torn': Torn, 'candle': Candle, 'haggle': Haggle, 'fountains': Fountains, 'cards': Cards}
