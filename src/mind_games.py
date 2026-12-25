"""Quatro provas curtas, uma para cada emocao. Todas terminam sozinhas; perder nunca encerra a partida."""
import math, random, pygame
from search_hud import draw_eye, tube
from ui_widgets import C_GOLD, C_TEXT, C_SUSP, C_REDEMP

W, H = 1280, 720
CX, CY = W // 2, 300


class Game:
    secs, easy, lang = 12.0, False, 0
    def __init__(self, res): self.res, self.t, self.done, self.won, self.last, self.rnd = res, 0.0, False, False, None, random.Random()
    def tick(self, dt, mpos, held):
        if self.done: return
        self.t += dt / 1000.0; self.step(dt / 1000.0, mpos, held); self.last = mpos
        if not self.done and self.t >= self.secs: self.end(True)
    def end(self, won): self.done, self.won = True, won
    def setup(self): pass
    def click(self, pos): pass
    def k(self): return 0.55 if self.easy else 1.0   # opcao de minigames simplificados: tudo pesa quase a metade
    def meter(self, surf, k, col): tube(surf, CX - 190, 560, 380, k, col, 12)


class Still(Game):
    """Medo: alguem para diante da porta. Nao mova o mouse."""
    secs = 10.0
    def __init__(self, res): super().__init__(res); self.noise, self.next = 0.0, 0.3
    def step(self, dt, mpos, held):
        if self.last and self.t > 1.2: self.noise += min(60, math.hypot(mpos[0] - self.last[0], mpos[1] - self.last[1])) * 0.0052 * self.k()
        self.noise = max(0.0, self.noise - dt * 0.09)
        if self.t > self.next and not 3.8 < self.t < 7.0: self.next = self.t + 0.62; self.res.play_sfx('sfx_passos', max(0.15, 1 - abs(self.t - 5.4) / 6))
        if 5.0 < self.t < 5.0 + dt * 1.5: self.res.play_sfx('sfx_batida', 0.9)
        if self.noise >= 1: self.end(False)
    def draw(self, surf, now):
        door = pygame.Rect(CX - 120, 110, 240, 400); pygame.draw.rect(surf, (20, 15, 13), door); pygame.draw.rect(surf, (46, 34, 26), door, 4)
        for py in (134, 324): pygame.draw.rect(surf, (32, 24, 19), (CX - 92, py, 184, 160), 3)
        shake = int(3 * math.sin(now / 24)) if 5.0 < self.t < 5.9 else 0; pygame.draw.circle(surf, (176, 142, 74), (CX + 92 + shake, 322), 8); glow = pygame.Surface((420, 120), pygame.SRCALPHA)
        for i in range(12): pygame.draw.ellipse(glow, (255, 190, 90, 11), (i * 15, i * 4, 420 - i * 30, 120 - i * 8))
        surf.blit(glow, (CX - 210, 452)); pygame.draw.rect(surf, (255, 212, 130), (CX - 114, 507, 228, 6)); p = 0.5 if 3.8 < self.t < 7.0 else (self.t / 3.8 * 0.5 if self.t <= 3.8 else 0.5 + (self.t - 7) / 3 * 0.5); fx = CX - 160 + 320 * p
        for o in (-15, 13): pygame.draw.ellipse(surf, (10, 7, 6), (fx + o - 11, 500 + 2 * math.sin(now / 90 + o), 24, 16))
        self.meter(surf, self.noise, C_SUSP if self.noise > 0.6 else (206, 150, 84))


class Balance(Game):
    """Vertigem: o poco da escada gira. Mantenha o cursor sobre a chama que oscila."""
    secs = 13.0
    def __init__(self, res): super().__init__(res); self.grip, self.ph = 0.75, self.rnd.uniform(0, 6)
    def flame(self): a = self.t * (0.75 + self.t * 0.03) + self.ph; return CX + (150 + 5 * self.t) * math.sin(a) + 50 * math.sin(a * 2.3), CY + 105 * math.cos(a * 0.83) + 26 * math.sin(a * 1.9)
    def step(self, dt, mpos, held):
        f = self.flame(); near = math.hypot(mpos[0] - f[0], mpos[1] - f[1]) < 58; free = self.t < 1.6; self.grip = min(1.0, self.grip + dt * 0.22) if near else self.grip - (0 if free else dt * 0.27 * self.k())
        if self.grip <= 0: self.end(False)
    def draw(self, surf, now):
        for i in range(15, 0, -1):
            r = 24 * i * (1 + 0.05 * math.sin(self.t * 1.7 + i * 0.4)); a = self.t * 0.33 + i * 0.21 * math.sin(self.t * 0.5 + 0.6); c = 12 + i * 4
            pts = [(CX + r * 1.35 * math.cos(a + j * math.pi / 2), CY + r * math.sin(a + j * math.pi / 2)) for j in range(4)]; pygame.draw.polygon(surf, (c // 2 + 4, c // 3 + 4, c // 2 + 6), pts); pygame.draw.polygon(surf, (c + 34, c + 22, c + 18), pts, 2)
        x, y = self.flame(); s = pygame.Surface((160, 160))
        for i in range(12): pygame.draw.circle(s, (i * 9, i * 6, i * 2), (80, 80), 80 - i * 6)
        surf.blit(s, (x - 80, y - 80), special_flags=pygame.BLEND_RGB_ADD); f = 3 * math.sin(now / 60); pygame.draw.ellipse(surf, (250, 170, 66), (x - 9, y - 26 + f, 18, 42)); pygame.draw.ellipse(surf, (255, 240, 180), (x - 4, y - 8 + f, 8, 20)); self.meter(surf, self.grip, C_REDEMP if self.grip > 0.35 else C_SUSP)


class Eyes(Game):
    """Paranoia: olhos se abrem no escuro. Encare cada um ate ele se fechar."""
    secs, MAX = 16.0, 8
    def __init__(self, res): super().__init__(res); self.eyes, self.nxt = [], 0.3
    def step(self, dt, mpos, held):
        if self.t > self.nxt and self.t < self.secs - 1.5:
            self.nxt = self.t + max(0.55, 1.35 - self.t * 0.055) / self.k()
            for _ in range(20):
                p = (self.rnd.randint(150, W - 150), self.rnd.randint(100, 500))
                if all(math.hypot(p[0] - e[0], p[1] - e[1]) > 120 for e in self.eyes): self.eyes.append([*p, self.rnd.randint(24, 46), 0.0, 0.0]); self.res.play_sfx('sfx_sussurro', 0.25); break
        for e in self.eyes:
            on = math.hypot(mpos[0] - e[0], mpos[1] - e[1]) < e[2] + 18; e[4] = e[4] + dt if on else max(0.0, e[4] - dt); e[3] = max(0.0, 1 - e[4] / 0.42) if on else min(1.0, e[3] + dt * 2.2)
        self.eyes = [e for e in self.eyes if e[4] < 0.42]
        if len(self.eyes) >= self.MAX: self.end(False)
    def draw(self, surf, now):
        m = self.last or (CX, CY)
        for x, y, r, o, _ in self.eyes: d = max(1, math.hypot(m[0] - x, m[1] - y)); draw_eye(surf, x, y, r, max(0.05, o), (222, 206, 180), ((m[0] - x) / d, (m[1] - y) / d), (134, 44, 30))
        self.meter(surf, len(self.eyes) / self.MAX, C_SUSP if len(self.eyes) > 5 else (206, 150, 84))


class Breath(Game):
    """Panico: segure (espaco ou mouse) enquanto o circulo cresce, solte enquanto ele encolhe."""
    HALF, secs = 2.6, 2.6 * 8 + 0.8
    def __init__(self, res): super().__init__(res); self.good, self.tot, self.ph = 0.0, 0.0, -1
    def step(self, dt, mpos, held):
        t = self.t - 0.8
        if t < 0: return
        ph = int(t / self.HALF); inn = ph % 2 == 0
        if ph != self.ph: self.ph = ph; self.res.play_sfx('sfx_inspira' if inn else 'sfx_expira', 0.8)
        frac = t / self.HALF - ph
        if frac > 0.14: self.tot += dt; self.good += dt * (held == inn)
        if self.t >= self.secs: self.end(self.score() >= 0.66 * (0.8 if self.easy else 1))
    def score(self): return self.good / self.tot if self.tot else 1.0
    def draw(self, surf, now):
        t = max(0.0, self.t - 0.8); ph = int(t / self.HALF); k = t / self.HALF - ph; k = 0.5 - 0.5 * math.cos(math.pi * k); k = k if ph % 2 == 0 else 1 - k; r = int(56 + 110 * k); sc = self.score(); col = tuple(int(a + (b - a) * min(1, max(0, (sc - 0.3) / 0.5))) for a, b in zip((214, 74, 62), (150, 206, 190)))
        for i in range(5): pygame.draw.circle(surf, tuple(int(c * (0.16 + 0.05 * i)) for c in col), (CX, CY), r + 34 - i * 8)
        pygame.draw.circle(surf, col, (CX, CY), r, 3); pygame.draw.circle(surf, (120, 100, 70), (CX, CY), 166, 1); beat = math.exp(-((now % 620) / 620) * 6); pygame.draw.circle(surf, (150, 30, 28), (CX, CY), int(18 + 10 * beat * (1.4 - sc)))
        s = self.res.f_title.render(self.cue[0 if ph % 2 == 0 else 1], True, C_TEXT if self.t > 0.5 else C_GOLD); surf.blit(s, s.get_rect(center=(CX, 508))); self.meter(surf, sc, C_REDEMP if sc >= 0.66 else C_SUSP)
    cue = ('Segure', 'Solte')


GAMES = {'still': Still, 'balance': Balance, 'eyes': Eyes, 'breath': Breath}
