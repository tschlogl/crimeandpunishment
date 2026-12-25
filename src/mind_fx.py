"""O pavor visto por dentro: respiracao da vinheta, vultos, olhos, sussurros, tontura. Tudo tem versao suave para quem enjoa."""
import math, random, pygame
from mind import feeling, level, whispers
from search_hud import draw_eye

W, H = 1280, 720
HUE = {'medo': (10, 18, 44), 'panico': (92, 6, 4), 'vertigem': (44, 16, 60), 'paranoia': (48, 26, 4)}


class MindFX:
    def __init__(self, res): self.res, self.vigs, self.words, self.next, self.shade, self.eyes, self.nshade, self.neye = res, {}, [], 0, None, [], 0, 0

    def _vig(self, emo):
        if emo not in self.vigs:
            s = pygame.Surface((64, 36), pygame.SRCALPHA)
            for y in range(36):
                for x in range(64): d = math.hypot((x - 31.5) / 32, (y - 17.5) / 18) / 1.414; s.set_at((x, y), (*HUE[emo], int(235 * max(0.0, (d - 0.30) / 0.70) ** 1.3)))
            self.vigs[emo] = pygame.transform.smoothscale(s, (W, H))
        return self.vigs[emo]

    def _pulse(self, surf, emo, now, k):
        period = {'panico': 520, 'medo': 2600, 'vertigem': 3400, 'paranoia': 1700}[emo]; v = self._vig(emo); v.set_alpha(int(255 * min(1.0, k * (0.72 + 0.28 * math.sin(now / period * 2 * math.pi))))); surf.blit(v, (0, 0))

    def _sway(self, surf, now, k):
        """Tontura: a imagem ondula e se duplica."""
        src = surf.copy(); amp = 13 * k
        for y in range(0, H, 6): surf.blit(src, (int(amp * math.sin(y / 88 + now / 620)), y), (0, y, W, 6))
        src.set_alpha(int(84 * k)); surf.blit(src, (int(20 * k * math.sin(now / 900)), int(9 * k * math.cos(now / 700))))

    def night(self, surf, emo, now, k, soft):
        if emo == 'vertigem' and not soft: self._sway(surf, now, k)
        self._pulse(surf, emo, now, 1.0)

    def _whisper(self, surf, state, now, lv, band):
        if now > self.next and lv > 0.3:
            y = random.randint(*band); side = random.random() < 0.5; f = self.res.f_italic if random.random() < 0.6 else self.res.f_text
            self.words.append((f.render(random.choice(whispers(state)), True, (206, 190, 168)), random.randint(30, 210) if side else random.randint(W - 420, W - 230), y, now)); self.next = now + int(5200 - 3300 * lv) + random.randint(0, 1500)
            if len(self.words) % 2: self.res.play_sfx('sfx_sussurro', 0.12 + 0.2 * lv)
        self.words = [w for w in self.words if now - w[3] < 3600]
        for s, x, y, t0 in self.words: k = (now - t0) / 3600.0; s.set_alpha(int(150 * math.sin(k * math.pi))); surf.blit(s, (x + 14 * math.sin(k * 5), y - 26 * k))

    def _figure(self, surf, now, mpos):
        """Um vulto parado na borda. Some quando voce olha para ele."""
        if self.shade is None and now > self.nshade: self.shade = [random.choice((70, 170, W - 190, W - 90)), now, 0]
        if self.shade is None: return
        x, t0, gone = self.shade
        if not gone and (abs(mpos[0] - x) < 130 and mpos[1] > 200 or now - t0 > 9000): self.shade[2] = gone = now
        a = min(1.0, (now - t0) / 2600.0) * (1 - min(1.0, (now - gone) / 260.0) if gone else 1)
        if gone and now - gone > 260: self.shade, self.nshade = None, now + random.randint(9000, 22000); return
        s = pygame.Surface((38, 100), pygame.SRCALPHA); pygame.draw.ellipse(s, (5, 4, 6, 220), (11, 4, 16, 20)); pygame.draw.rect(s, (5, 4, 6, 220), (6, 2, 26, 6), border_radius=3); pygame.draw.polygon(s, (5, 4, 6, 220), [(12, 24), (26, 24), (35, 44), (33, 100), (5, 100), (3, 44)])
        s = pygame.transform.smoothscale(s, (124, 330)); s.set_alpha(int(205 * a)); surf.blit(s, (x - 62, 160 + int(3 * math.sin(now / 900))))

    def _watchers(self, surf, now, mpos, lv):
        if len(self.eyes) < int(1 + 4 * lv) and now > self.neye: self.eyes.append([random.randint(60, W - 60), random.randint(96, 300), random.randint(9, 17), now]); self.neye = now + 1500
        keep = []
        for e in self.eyes:
            k = (now - e[3]) / 5200.0; d = math.hypot(mpos[0] - e[0], mpos[1] - e[1])
            if k >= 1 or d < 60: continue
            keep.append(e); s = pygame.Surface((60, 44), pygame.SRCALPHA); draw_eye(s, 30, 22, e[2], min(1.0, 5 * math.sin(k * math.pi)), (190, 172, 140), ((mpos[0] - e[0]) / max(1, d), (mpos[1] - e[1]) / max(1, d))); s.set_alpha(120); surf.blit(s, (e[0] - 30, e[1] - 22))
        self.eyes = keep

    def scene(self, surf, state, mpos, soft, talk=False):
        """Camada sobre o cenario durante a exploracao e a conversa."""
        emo, lv, now = feeling(state), level(state), pygame.time.get_ticks()
        if emo == 'calmo': self.words = []; return
        if not soft and not talk:
            if emo == 'vertigem' or emo == 'panico' and lv > 0.9: self._sway(surf, now, 0.18 + 0.32 * lv)
        if not talk:
            if emo in ('medo', 'panico'): self._figure(surf, now, mpos)
            if emo in ('paranoia', 'panico'): self._watchers(surf, now, mpos, lv)
        self._pulse(surf, emo, now, (0.35 + 0.65 * lv) * (0.6 if talk else 1.0)); self._whisper(surf, state, now, lv, (130, 380))
