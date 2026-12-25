"""Retratos vivos: recorte limpo, respiracao, entrada, troca suave de emocao e tremor na raiva."""
import math, threading, pygame
from game_state import CHARS_DIR, match_asset
from portrait_cut import clean

BOX = (490, 560)
TINTS = {'raiva': (255, 212, 205), 'desconfiado': (248, 224, 205), 'triste': (210, 224, 250), 'preocupado': (222, 232, 250), 'aliviado': (255, 244, 218)}


def feather(img, side=26):
    w, h = img.get_size(); mk = pygame.Surface((w, h), pygame.SRCALPHA); mk.fill((255, 255, 255, 255))
    for b in range(side):
        a = int(255 * (b / side) ** 1.2)
        pygame.draw.line(mk, (255, 255, 255, a), (b, 0), (b, h)); pygame.draw.line(mk, (255, 255, 255, a), (w - 1 - b, 0), (w - 1 - b, h))
    img.blit(mk, (0, 0), special_flags=pygame.BLEND_RGBA_MULT); return img


class PortraitFX:
    def __init__(self, res):
        self.res, self.cache, self.raw = res, {}, {}; self.reset('', 'neutro')

    def reset(self, npc, emo):
        self.npc, self.emo, self.prev, self.t0, self.te = npc, emo, None, pygame.time.get_ticks(), 0
        if npc: threading.Thread(target=self._warm, args=(match_asset(CHARS_DIR, npc, 'razumikhin'),), daemon=True).start()

    def _warm(self, folder):
        """Prepara as emocoes em segundo plano para a troca de rosto nao engasgar."""
        keep = {k: v for k, v in list(self.raw.items()) if k[0] == folder}; self.raw = keep
        for sfx in ('neutro', *TINTS):
            try: self.load(folder, sfx, keep)
            except (pygame.error, OSError): return

    def load(self, folder, sfx, raw):
        if (folder, sfx) not in raw:
            p = self.res.path(f'personagens/{folder}/{folder}_{sfx}.png')
            raw[folder, sfx] = clean(pygame.image.load(str(p)).convert_alpha()) if p.exists() else None
        return raw[folder, sfx]

    def set_emotion(self, emo):
        if emo != self.emo: self.prev, self.emo = self.emo, emo
        self.te = pygame.time.get_ticks()

    def sprite(self, emo, light):
        folder = match_asset(CHARS_DIR, self.npc, 'razumikhin'); k = (folder, emo, light)
        if k not in self.cache:
            img = used = None
            for sfx in (emo, 'neutro', 'preocupado', 'corpo'):
                img, used = self.load(folder, sfx, self.raw), sfx
                if img: break
            if img is None: return None
            sc = min(BOX[0] / img.get_width(), BOX[1] / img.get_height()); img = pygame.transform.smoothscale(img, (int(img.get_width() * sc), int(img.get_height() * sc)))
            img = feather(img); mix = [int(c * 0.55 + 255 * 0.45) for c in light]
            if used != emo and emo in TINTS: mix = [m * t // 255 for m, t in zip(mix, TINTS[emo])]
            img.fill((*mix, 255), special_flags=pygame.BLEND_RGBA_MULT)
            if len(self.cache) > 12: self.cache.pop(next(iter(self.cache)))
            self.cache[k] = img
        return self.cache[k]

    def draw(self, surf, cx, bottom, light=(255, 255, 255), talking=False, listening=False):
        now = pygame.time.get_ticks(); t = min(1.0, (now - self.t0) / 650.0); ease = 1 - (1 - t) ** 3; mixp = min(1.0, (now - self.te) / 420.0) if self.prev else 1.0
        dx = 0
        if self.emo == 'raiva' and self.te and now - self.te < 420: dx = int(6 * math.sin(now / 17.0) * (1 - (now - self.te) / 420.0))
        ts = now / 1000.0; br = math.sin(ts * (2.3 if self.emo in ('raiva', 'preocupado') else 1.55)); bob = 2.2 * abs(math.sin(ts * 8.5)) if talking else 0
        if mixp >= 1.0: self.prev = None
        for emo, al in ([(self.prev, 1.0)] if self.prev else []) + [(self.emo, mixp)]:
            spr = self.sprite(emo, light)
            if not spr: continue
            w, h = spr.get_size(); s = pygame.transform.smoothscale(spr, (w, int(h * (1.004 + 0.006 * br)))); a = int(255 * al * ease)
            if listening: s.fill((206, 204, 214, 255), special_flags=pygame.BLEND_RGBA_MULT)
            s.set_alpha(a); surf.blit(s, (cx - w // 2 + dx + int(60 * (1 - ease)), bottom - s.get_height() + 8 - int(bob)))
