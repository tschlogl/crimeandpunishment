"""Vida da tela inicial: correnteza no canal, chama de cada lampiao da pintura e relampagos distantes."""
import math, random, pygame

SRC = (1344, 756)  # tamanho da pintura original; todas as coordenadas abaixo sao dela
WATER = [(392, 392), (470, 402), (600, 442), (722, 480), (1344, 632), (1344, 756), (992, 756), (596, 566), (560, 512), (486, 508), (440, 486), (404, 466)]
SKY = [(0, 0), (870, 0), (834, 52), (740, 72), (578, 180), (430, 280), (330, 300), (270, 262), (190, 200), (0, 60)]
LAMPS = [(130, 279, 92), (199, 324, 46), (257, 340, 26), (1143, 295, 96), (794, 320, 58), (540, 339, 34), (459, 340, 26), (712, 238, 30), (786, 303, 24)]
TOP, STRIP = 385, 3


def _mask(size, pts, blur):
    s = pygame.Surface(SRC, pygame.SRCALPHA); s.fill((255, 255, 255, 0)); pygame.draw.polygon(s, (255, 255, 255, 255), pts)
    return pygame.transform.smoothscale(pygame.transform.gaussian_blur(s, blur), size)


def _glow(r):
    s = pygame.Surface((r * 2, r * 2)); n = max(8, r // 2)
    for i in range(n): k = ((i + 1) / n) ** 2.6; pygame.draw.circle(s, (int(150 * k), int(104 * k), int(50 * k)), (r, r), max(1, int(r * (1 - i / n))))
    return s


class CanalWaterFX:
    def __init__(self, bg, res):
        self.bg, self.res, (self.w, self.h) = bg, res, bg.get_size(); self.k = self.w / SRC[0]; self.y0 = int(TOP * self.h / SRC[1])
        self.mask = _mask((self.w, self.h), WATER, 4).subsurface((0, self.y0, self.w, self.h - self.y0)).copy(); self.sky = _mask((self.w, self.h), SKY, 9)
        self.layer = pygame.Surface(self.mask.get_size(), pygame.SRCALPHA); rnd = random.Random(5)
        self.glints = [[rnd.uniform(400, 1340), rnd.uniform(400, 750), rnd.uniform(14, 52), rnd.uniform(0.6, 1.6), rnd.uniform(0, 6.28)] for _ in range(70)]
        self.glows = {r: _glow(r) for r in {l[2] for l in LAMPS}}; self.next, self.t0, self.bolt, self.boom = 6.0, -9.0, [], True

    def draw(self, surf, t, ox, oy=-4, calm=False):
        self._water(surf, t, ox, oy)
        if not calm: self._storm(surf, t, ox, oy)
        for i, (x, y, r) in enumerate(LAMPS):
            f = 0.80 + 0.12 * math.sin(t * 6.1 + i * 2.3) * math.sin(t * 1.7 + i) + 0.08 * math.sin(t * 13.0 + i * 4.1); g = self.glows[r]
            g.set_alpha(int(255 * max(0.0, min(1.0, f)))); surf.blit(g, (ox + int(x * self.k) - r, oy + int(y * self.k) - r), special_flags=pygame.BLEND_RGB_ADD)

    def _water(self, surf, t, ox, oy):
        """Cada faixa da pintura desliza um pouco para os lados; perto do olhar a onda e maior."""
        lw, lh = self.layer.get_size(); self.layer.fill((0, 0, 0, 0))
        for y in range(0, lh, STRIP):
            d = y / lh; dx = (1.2 + 5.5 * d) * math.sin(t * 1.5 + y * (0.20 - 0.11 * d)) + 1.6 * d * math.sin(t * 2.7 - y * 0.07); dy = int(1.5 * d * math.sin(t * 1.1 + y * 0.05))
            self.layer.blit(self.bg, (int(dx), y), (0, min(self.h - STRIP, self.y0 + y + dy), lw, STRIP))
        for x, y, w, spd, ph in self.glints:
            s = 0.5 + 0.5 * math.sin(t * spd + ph); d = (y - 390) / 360
            if s < 0.35: continue
            rw = int(w * (0.4 + d) * s); cx = int((x + math.sin(t * 0.7 + ph) * 12) * self.k); cy = int(y * self.k) - self.y0
            pygame.draw.line(self.layer, (150, 138, 112) if ph < 3.1 else (112, 124, 120), (cx - rw, cy), (cx + rw, cy), 1)
        self.layer.blit(self.mask, (0, 0), special_flags=pygame.BLEND_RGBA_MULT); surf.blit(self.layer, (ox, oy + self.y0))

    def _storm(self, surf, t, ox, oy):
        if t > self.next:
            x, y = random.uniform(330, 640), 0; self.bolt = [(x, y)]
            while y < 235: y += random.uniform(12, 30); x += random.uniform(-20, 20); self.bolt.append((x, y))
            self.t0, self.next, self.boom = t, t + random.uniform(11, 24), False
        dt = t - self.t0
        if not self.boom and dt > 1.3: self.boom = True; self.res.play_sfx('sfx_trovao', 0.55)
        if dt > 0.9: return
        a = max(0.0, math.exp(-dt * 7) + 0.8 * math.exp(-abs(dt - 0.24) * 16)); fl = self.sky.copy(); fl.fill((176, 190, 222, int(min(1.0, a) * 105)), special_flags=pygame.BLEND_RGBA_MULT)
        if dt < 0.42 and a > 0.2:
            pts = [(int(x * self.k), int(y * self.k)) for x, y in self.bolt]; b = pygame.Surface((self.w, self.h), pygame.SRCALPHA)
            for w, c in ((7, 40), (3, 120), (1, 245)): pygame.draw.lines(b, (226, 234, 255, int(c * min(1.0, a))), False, pts, w)
            b.blit(self.sky, (0, 0), special_flags=pygame.BLEND_RGBA_MULT); surf.blit(b, (ox, oy))
        surf.blit(fl, (ox, oy))
