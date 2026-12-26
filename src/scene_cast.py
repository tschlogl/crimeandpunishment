"""Quem esta no lugar aparece em pe na cena: silhueta na luz do momento, nome ao passar o mouse e clique para conversar."""
import math, pygame
from game_state import CHARS_DIR, match_asset, npc_label
from ornament import BRASS, BRASS_HI, plate
from ui_widgets import C_GOLD

SIZE = {'razumikhin': 0.70, 'katerina': 0.97, 'sonya': 0.95, 'ilya': 0.98}   # Razumikhin foi pintado mais de perto
SLOTS = {1: (1010,), 2: (890, 1110), 3: (790, 965, 1140)}
FEET, TALL = 560, 470


class SceneCast:
    def __init__(self, res): self.res, self.cache, self.sizes, self.rects, self.t0, self.sig = res, {}, {}, [], 0, None

    def sprite(self, who, light, lit):
        k = (who, tuple(light), lit)
        if k not in self.cache:
            if len(self.cache) > 14: self.cache.clear(); self.sizes.clear()
            src = self.res.image(f'personagens/{who}/{who}_corpo.png')
            if not src: return None
            src = src.subsurface(src.get_bounding_rect(40)); h = int(TALL * 0.94 * SIZE.get(who, 1.0)); im = pygame.transform.smoothscale(src, (int(src.get_width() * h / src.get_height()), h)).convert_alpha()
            m = [int(min(255, c * 0.62 + (96 if lit else 50))) for c in light]; im.fill((*m, 255), special_flags=pygame.BLEND_RGBA_MULT); fade = pygame.Surface(im.get_size(), pygame.SRCALPHA); fade.fill((255, 255, 255, 255))
            for y in range(90): pygame.draw.line(fade, (255, 255, 255, int(255 * (y / 90) ** 1.3)), (0, h - 1 - y), (im.get_width(), h - 1 - y))
            im.blit(fade, (0, 0), special_flags=pygame.BLEND_RGBA_MULT); self.cache[k] = im
        return self.cache[k]

    def breath(self, who, im, h):
        """Respiracao: o corpo cresce ou encolhe ate dois pixels. Guarda as cinco alturas em vez de escalar a cada quadro."""
        k = (who, id(im), h)
        if k not in self.sizes:
            if len(self.sizes) > 40: self.sizes.clear()
            self.sizes[k] = pygame.transform.scale(im, (im.get_width(), h))
        return self.sizes[k]

    def draw(self, surf, state, light, mpos):
        ppl = state.npcs_here()[:3]; now = pygame.time.get_ticks(); sig = (state.location, state.turn_idx, state.day, tuple(ppl)); self.rects = []
        if sig != self.sig: self.sig, self.t0 = sig, now
        a = min(1.0, (now - self.t0) / 900)
        for n, x in zip(ppl, SLOTS.get(len(ppl), ())):
            who = match_asset(CHARS_DIR, n, 'razumikhin'); im = self.sprite(who, light, False)
            if not im: continue
            top = FEET - TALL + int(TALL * 0.06); r = im.get_rect(midtop=(x, top)); hit = r.inflate(-r.w // 4, -60).move(0, -20); hov = hit.collidepoint(mpos)
            if hov: im = self.sprite(who, light, True)
            b = self.breath(who, im, r.h + round(2 * math.sin(now / 640 + x))); b.set_alpha(int(255 * a) if a < 1 else None); surf.blit(b, b.get_rect(midbottom=(x, r.bottom))); self.rects.append((n, hit))
            if hov:
                t = self.res.f_ui.render(npc_label(n, state.lang == 'pt'), True, C_GOLD); q = pygame.Rect(0, 0, t.get_width() + 44, 34); q.midtop = (x, top - 40); plate(surf, q, True); surf.blit(t, t.get_rect(center=q.center))
                pygame.draw.polygon(surf, BRASS_HI, [(x - 6, q.bottom + 2), (x + 6, q.bottom + 2), (x, q.bottom + 9)]); pygame.draw.polygon(surf, BRASS, [(x - 6, q.bottom + 2), (x + 6, q.bottom + 2), (x, q.bottom + 9)], 1)

    def hit(self, pos): return next((n for n, r in reversed(self.rects) if r.collidepoint(pos)), None)
