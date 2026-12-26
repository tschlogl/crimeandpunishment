"""Vida do cenario: luz do periodo, chama de lampioes, poeira, chuva, nevoa, fumaca, febre e leve paralaxe do mouse."""
import math, random, pygame
from game_state import SCENES, match_asset

W, H, MX, MY = 1280, 720, 26, 16
OUT = ('Haymarket', 'Bridge', 'Courtyard', 'Garden')
TINT = {'out': {'Morning': (255, 252, 244), 'Afternoon': (255, 240, 212), 'Evening': (196, 184, 204), 'Night': (92, 104, 148)},
        'in': {'Morning': (250, 248, 244), 'Afternoon': (255, 240, 218), 'Evening': (206, 188, 184), 'Night': (138, 132, 156)}}
WARM = (255, 176, 84)
# (x, y, raio) relativos a pintura, sobre as fontes de luz que existem nela
LIGHTS = {'bg_tavern.png': [(0.24, 0.28, 120), (0.77, 0.27, 130), (0.085, 0.34, 90), (0.945, 0.31, 90), (0.405, 0.34, 80), (0.50, 0.37, 60)],
          'bg_sonya_room.png': [(0.535, 0.55, 190)], 'bg_svidrigailov.png': [(0.835, 0.57, 110), (0.25, 0.775, 90)], 'bg_pulcheria.png': [(0.62, 0.36, 70)]}
NIGHT_LIGHTS = {'bg_bridge.png': [(0.45, 0.345, 130), (0.313, 0.37, 80), (0.724, 0.365, 90), (0.503, 0.375, 50)], 'bg_garret.png': [(0.058, 0.23, 130)],
                'bg_porfiry_office.png': [(0.352, 0.56, 130)], 'bg_police_station.png': [(0.856, 0.60, 120), (0.60, 0.44, 60)], 'bg_katerina.png': [(0.89, 0.57, 110)],
                'bg_stairwell.png': [(0.758, 0.44, 120)], 'bg_pawnbroker_apt.png': [(0.48, 0.48, 120), (0.81, 0.447, 50)], 'bg_haymarket.png': [(0.944, 0.455, 80), (0.138, 0.452, 80), (0.961, 0.402, 60), (0.768, 0.478, 50), (0.198, 0.471, 50)],
                'bg_courtyard.png': [(0.305, 0.487, 120), (0.602, 0.236, 60)], 'bg_pawnbroker_building.png': [(0.362, 0.415, 170)],
                'bg_kitchen.png': [(0.535, 0.55, 150), (0.80, 0.585, 90)], 'bg_garden.png': [(0.523, 0.505, 50), (0.612, 0.505, 50)]}
MOON = {'Evening': (222, 210, 220), 'Night': (244, 244, 255)}   # a pintura noturna ja e escura: so um tom por cima


def load_place(res, f, t):
    """Pintura do lugar no periodo t. De madrugada usa a versao noturna; ao entardecer, um meio-termo entre as duas. Devolve (imagem, e_noturna)."""
    img = pygame.image.load(str(res.path('cenarios/' + f))).convert(); p = res.path('cenarios/noite/' + f.replace('.png', '.jpg'))
    if t not in MOON or not p.exists(): return img, False
    n = pygame.image.load(str(p)).convert()
    if t == 'Night': return n, True
    img = pygame.transform.smoothscale(img, n.get_size()); n.set_alpha(150); img.blit(n, (0, 0)); return img, True


def soft_dot(r, col):
    s = pygame.Surface((r * 2, r * 2)); n = max(6, r // 3)
    for i in range(n):
        k = ((i + 1) / n) ** 2.2; pygame.draw.circle(s, [int(c * k) for c in col], (r, r), max(1, int(r * (1 - i / n))))
    return s


def cloud_strip(seed, w=1500, h=300, col=(190, 195, 205), peak=70):
    rnd = random.Random(seed); s = pygame.Surface((w // 10, h // 10), pygame.SRCALPHA); s.fill((*col, 0))
    for _ in range(70):
        x, y, r = rnd.randint(0, w // 10), rnd.randint(8, h // 10 - 8), rnd.randint(4, 9)
        for dx in (-w // 10, 0, w // 10):
            t = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA); pygame.draw.circle(t, (*col, peak // 5), (r, r), r); s.blit(t, (x + dx - r, y - r))
    n = w // 10; wide = pygame.Surface((n + 24, h // 10), pygame.SRCALPHA); [wide.blit(s, (x, 0)) for x in (12 - n, 12, 12 + n)]   # margem com a outra ponta: a emenda some
    big = pygame.transform.smoothscale(pygame.transform.gaussian_blur(wide, 3), (w + 240, h)); return big.subsurface((120, 0, w, h)).copy()


class SceneFX:
    def __init__(self, res):
        self.res, self.cache, self.px, self.py = res, {}, 0.0, 0.0; rnd = random.Random(7); self.rnd = random.Random()
        self.dust = [[rnd.uniform(0, W), rnd.uniform(70, H), rnd.uniform(4, 14), rnd.uniform(0, 6.28), rnd.choice((2, 3, 4))] for _ in range(34)]
        self.dots = {r: soft_dot(r, (120, 104, 74)) for r in (2, 3, 4)}; self.glows = {}
        self.rain = pygame.Surface((W, H), pygame.SRCALPHA)
        for _ in range(230):
            x, y, l = rnd.randint(0, W), rnd.randint(0, H), rnd.randint(12, 26)
            for dy in (0, -H): pygame.draw.line(self.rain, (190, 205, 225, rnd.randint(40, 95)), (x, y + dy), (x - l // 5, y + l + dy), 1)
        self.fog, self.smoke = cloud_strip(1), cloud_strip(2, col=(170, 150, 120), peak=50)
        self.vig, self.red = self._edge((0, 0, 0), 175), self._edge((96, 8, 6), 190); self.last_beat = 0

    def _edge(self, col, peak):
        s = pygame.Surface((64, 36), pygame.SRCALPHA)
        for y in range(36):
            for x in range(64):
                d = math.hypot((x - 31.5) / 32, (y - 17.5) / 18) / 1.414; s.set_at((x, y), (*col, int(peak * max(0.0, (d - 0.42) / 0.58) ** 1.6)))
        return pygame.transform.smoothscale(s, (W, H))

    def tint(self, state):
        kind = 'out' if any(k in state.location for k in OUT) else 'in'; return TINT[kind][state.turns[state.turn_idx]]

    def base(self, state):
        f = match_asset(SCENES, state.location, 'bg_garret.png'); t = state.turns[state.turn_idx]; k = (f, t)
        if k not in self.cache:
            if len(self.cache) >= 3: self.cache.pop(next(iter(self.cache)))
            img, dark = load_place(self.res, f, t); img = pygame.transform.smoothscale(img, (W + 2 * MX, H + 2 * MY)); img.fill(MOON[t] if dark else self.tint(state), special_flags=pygame.BLEND_RGB_MULT); self.cache[k] = img
        return f, t, self.cache[k]

    def glow(self, r, lvl):
        k = (r, lvl)
        if k not in self.glows: self.glows[k] = soft_dot(r, [int(c * (0.16 + 0.035 * lvl)) for c in WARM])
        return self.glows[k]

    def draw(self, surf, state, mpos, calm=False):
        now = pygame.time.get_ticks(); ts = now / 1000.0; f, t, bg = self.base(state)
        self.px += ((mpos[0] / W - 0.5) * -2 - self.px) * 0.05; self.py += ((mpos[1] / H - 0.5) * -2 - self.py) * 0.05
        ox = -MX + self.px * 14 + 7 * math.sin(ts / 3.6); oy = -MY + self.py * 8 + 4 * math.sin(ts / 5.1); surf.blit(bg, (int(ox), int(oy)))
        lights = LIGHTS.get(f, []) + (NIGHT_LIGHTS.get(f, []) if t in ('Evening', 'Night') else [])
        for i, (rx, ry, r) in enumerate(lights):
            fl = 0.5 + 0.28 * math.sin(ts * 7.3 + i * 1.9) * math.sin(ts * 2.1 + i) + 0.22 * math.sin(ts * 12.7 + i * 3.1); g = self.glow(r, int(max(0.0, min(1.0, fl)) * 7))
            surf.blit(g, (int(ox + rx * bg.get_width()) - r, int(oy + ry * bg.get_height()) - r), special_flags=pygame.BLEND_RGB_ADD)
        out = any(k in state.location for k in OUT)
        if 'tavern' in f or 'porfiry' in f:
            for sp, yy in ((9, 120), (-6, 300)): self._strip(surf, self.smoke, ts * sp, yy)
        if out and t in ('Morning', 'Night') or 'Bridge' in state.location: self._strip(surf, self.fog, ts * 14, 330); self._strip(surf, self.fog, -ts * 9 + 400, 450)
        if out and t == 'Evening':
            y = int(ts * 940) % H; surf.blit(self.rain, (0, y - H)); surf.blit(self.rain, (0, y))
        elif not out:
            for d in self.dust:
                x = (d[0] + ts * d[2] * 0.8 + 16 * math.sin(ts * 0.4 + d[3])) % W; y = 66 + (d[1] - ts * d[2] * 0.35 + 10 * math.sin(ts * 0.7 + d[3])) % (H - 66)
                surf.blit(self.dots[d[4]], (int(x), int(y)), special_flags=pygame.BLEND_RGB_ADD)
        surf.blit(self.vig, (0, 0)); self._fever(surf, state, now)

    def _strip(self, surf, strip, off, y):
        w = strip.get_width(); x = -int(off % w); surf.blit(strip, (x, y))
        if x + w < W: surf.blit(strip, (x + w, y))

    def _fever(self, surf, state, now):
        lvl = max(state.suspicion - 65, state.traits.get('paranoia', 0) - 70, 0) / 35.0
        if lvl <= 0: return
        period = int(1250 - 450 * min(1.0, lvl)); ph = (now % period) / period
        beat = math.exp(-ph * 9) + 0.7 * math.exp(-abs(ph - 0.22) * 16); self.red.set_alpha(int(min(1.0, lvl + 0.25) * (70 + 150 * min(1.0, beat)))); surf.blit(self.red, (0, 0))
        if now // period != self.last_beat: self.last_beat = now // period; self.res.play_sfx('sfx_coracao', min(1.0, 0.25 + 0.5 * lvl))
