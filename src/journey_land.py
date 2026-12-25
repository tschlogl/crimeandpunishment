"""Paisagens em camadas das passagens narradas: ceu, nuvens, cidade ou campo, trem e gente caminhando, cada plano na sua velocidade."""
import math, random, pygame
from scene_fx import cloud_strip, soft_dot

W, TOP, BOT = 1280, 44, 586
# (arquivo, escala, base, velocidade, nevoa): a velocidade e em pixels por segundo; nevoa mistura a cor do horizonte
PLANS = {'city': (('city_far', 0.72, 400, 5, 0.42), ('city_mid', 0.66, 520, 16, 0.16), ('city_near', 0.94, 612, 46, 0.0)),
         'rail': (('field_far', 0.80, 432, 8, 0.36), ('field_mid', 0.78, 566, 34, 0.14), ('field_near', 0.74, 676, 190, 0.0)),
         'steppe': (('field_far', 1.20, 566, 6, 0.30), ('field_near', 0.80, 622, 44, 0.0))}


def mirror(img):
    """Junta a pintura com o proprio reflexo: a emenda some e a faixa pode correr sem fim."""
    w, h = img.get_size(); s = pygame.Surface((w * 2, h), pygame.SRCALPHA); s.blit(img, (0, 0)); s.blit(pygame.transform.flip(img, True, False), (w, 0)); return s


class Land:
    def __init__(self, res, kind, sky, weather, seed=0):
        self.at = seed * 397; self.res, self.kind, self.wx = res, kind, weather; top, low = sky; self.low = low; lum = sum(low) / 765
        self.sky = pygame.Surface((W, BOT - TOP + 60))
        for y in range(self.sky.get_height()): k = min(1.0, y / 400) ** 0.8; pygame.draw.line(self.sky, [int(a + (b - a) * k) for a, b in zip(top, low)], (0, y), (W, y))
        glow = soft_dot(210, [int(c * 0.30) for c in low]); self.sky.blit(glow, (770, 40), special_flags=pygame.BLEND_RGB_ADD); disc = [min(255, c + 34) for c in low]
        if weather == 'none': pygame.draw.circle(self.sky, disc, (980, 250), 34)
        self.clouds = [cloud_strip(5, 1800, 230, [min(255, c + 22) for c in low], 80), cloud_strip(8, 1800, 260, [int(c * 0.72) for c in top], 90)]
        self.tint = [int(255 * (0.40 + 0.5 * lum) * (0.55 + 0.45 * c / max(low))) for c in low]; self.layers = []
        for f, sc, base, v, haze in PLANS[kind]: self.layers.append((mirror(self._load(f, sc, haze)), base, v))
        self.train = self._load('train', 0.46, 0.04) if kind == 'rail' else None; self.puffs, self.last = [], 0
        sheet = self._load('walk', 0.44 if kind == 'city' else 0.40, 0.0) if kind != 'rail' else None; w = sheet.get_width() // 8 if sheet else 0
        self.walk = [sheet.subsurface((i * w, 0, w, sheet.get_height())) for i in range(8)] if sheet else []
        self.fog = cloud_strip(3, 1500, 300, [min(255, c + 20) for c in low], 120) if weather == 'fog' else None; self.rain = None
        if weather == 'rain':
            rnd = random.Random(4); self.rain = pygame.Surface((W, 720), pygame.SRCALPHA)
            for _ in range(260):
                x, y, n = rnd.randint(0, W), rnd.randint(0, 720), rnd.randint(14, 30)
                for dy in (0, -720): pygame.draw.line(self.rain, (205, 215, 232, rnd.randint(36, 92)), (x, y + dy), (x - n // 5, y + n + dy), 1)

    def _load(self, name, sc, haze):
        img = pygame.image.load(str(self.res.path(f'jornada/{name}.png'))).convert_alpha(); w, h = img.get_size(); img = pygame.transform.smoothscale(img, (int(w * sc) // 8 * 8, int(h * sc)))
        img.fill([int(c * (1 - haze)) for c in self.tint], special_flags=pygame.BLEND_RGB_MULT)
        if haze: img.fill([int(c * haze) for c in self.low], special_flags=pygame.BLEND_RGB_ADD)
        return img

    def _run(self, surf, strip, x, y):
        w = strip.get_width(); x = int(x % w) - w
        while x < W: surf.blit(strip, (x, y)); x += w

    def draw(self, surf, ts):
        d = 1 if self.kind == 'rail' else -1; surf.set_clip((0, TOP, W, BOT - TOP)); surf.blit(self.sky, (0, TOP))
        self._run(surf, self.clouds[1], ts * 5 * d, 60); self._run(surf, self.clouds[0], ts * 9 * d + 500, 150)
        for i, (im, base, v) in enumerate(self.layers):
            last = i == len(self.layers) - 1
            if last: self._actors(surf, ts, base)
            if self.fog and i: self._run(surf, self.fog, -ts * (7 + 6 * i), base - 250)
            self._run(surf, im, ts * v * d - self.at * (i + 1), base - im.get_height())
        if self.fog: self._run(surf, self.fog, -ts * 24 + 300, 360)
        if self.rain: y = int(ts * 900) % 720; surf.blit(self.rain, (0, y - 720)); surf.blit(self.rain, (0, y))
        surf.set_clip(None)

    def _actors(self, surf, ts, base):
        """Atras do primeiro plano: um rapaz que caminha, quatro condenados presos a mesma corrente ou o trem."""
        if self.kind == 'rail': self._rail(surf, ts); return
        feet = base - (128 if self.kind == 'city' else 92)
        if self.kind == 'city': f = self.walk[int(ts * 7) % 8]; surf.blit(f, (540 - f.get_width() // 2, feet - f.get_height() + 2)); return
        hands = []
        for i in range(4):
            f = self.walk[int(ts * 6 + i * 3) % 8]; x = 420 + i * 118; y = feet + (3, 0, 5, 2)[i]; surf.blit(f, (x - f.get_width() // 2, y - f.get_height())); hands.append((x, y - 22))
        for a, b in zip(hands, hands[1:]):
            sag = 9 + 3 * math.sin(ts * 5 + a[0]); pts = [(a[0] + (b[0] - a[0]) * k / 12, a[1] + (b[1] - a[1]) * k / 12 + sag * math.sin(math.pi * k / 12)) for k in range(13)]; pygame.draw.lines(surf, (26, 22, 22), False, pts, 2)

    def _rail(self, surf, ts):
        x = 250 + 40 * math.sin(ts * 0.13); y = 554 - self.train.get_height() + (1 if int(ts * 9) % 4 == 0 else 0); stack = (x + 0.063 * self.train.get_width(), y + 6)
        if ts - self.last > 0.16: self.last = ts; self.puffs.append((ts, *stack, random.uniform(0.8, 1.3)))
        self.puffs = [p for p in self.puffs if ts - p[0] < 5]
        for t0, px, py, k in self.puffs:
            a = ts - t0; r = int((7 + 13 * a) * k); s = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA); pygame.draw.circle(s, (*[min(255, c + 8) for c in self.low], int(105 * (1 - a / 5))), (r, r), r); surf.blit(s, (int(px + 120 * a) - r, int(py - 26 * a ** 0.7) - r))
        pygame.draw.line(surf, [int(c * 0.35) for c in self.tint], (0, 553), (W, 553), 3); pygame.draw.rect(surf, [int(c * 0.24) for c in self.tint], (0, 556, W, 40)); surf.blit(self.train, (int(x), y))
