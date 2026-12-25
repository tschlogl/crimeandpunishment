"""Barras que deslizam ate o valor novo e numeros que sobem quando algo muda."""
import pygame
from ornament import BRASS, BRASS_LO, BRASS_HI


class HudFX:
    def __init__(self): self.shown, self.last, self.floats, self.sid = {}, {}, [], None

    def track(self, state, slots):
        """slots: {chave: (x, cor, positivo_e_bom)}"""
        now = pygame.time.get_ticks()
        if self.sid != id(state): self.sid, self.shown, self.last, self.floats = id(state), {}, {}, []
        for k, (x, col) in slots.items():
            v = getattr(state, k); old = self.last.get(k, v); self.last[k] = v; self.shown.setdefault(k, float(v))
            if v != old:
                n = sum(1 for f in self.floats if f[4] == k); self.floats.append([f'{v - old:+d}' + ('' if k == 'rubles' else '%'), x, now, col, k, n])
            self.shown[k] += (v - self.shown[k]) * 0.09
            if abs(self.shown[k] - v) < 0.3: self.shown[k] = float(v)

    def bar(self, surf, k, x, y, w, col, real):
        sh = self.shown.get(k, real); pygame.draw.rect(surf, (40, 36, 32), (x, y, w, 8), border_radius=4)
        lo, hi = min(sh, real), max(sh, real)
        if hi - lo > 0.5: pygame.draw.rect(surf, (245, 235, 205), (x, y, int(w * hi / 100), 8), border_radius=4)
        pygame.draw.rect(surf, col, (x, y, int(w * lo / 100), 8), border_radius=4)
        if lo > 4: pygame.draw.line(surf, tuple(min(255, c + 70) for c in col), (x + 4, y + 2), (x + int(w * lo / 100) - 4, y + 2), 1)
        for i in range(1, 4): pygame.draw.line(surf, (14, 10, 8), (x + w * i // 4, y + 1), (x + w * i // 4, y + 6), 1)
        pygame.draw.rect(surf, BRASS, (x - 1, y - 1, w + 2, 10), 1, border_radius=5)
        for ex in (x - 4, x + w): pygame.draw.rect(surf, BRASS_LO, (ex, y - 3, 5, 14), border_radius=2); pygame.draw.rect(surf, BRASS_HI, (ex, y - 3, 5, 14), 1, border_radius=2)

    def draw_floats(self, surf, font):
        now = pygame.time.get_ticks(); self.floats = [f for f in self.floats if now - f[2] < 1900]
        for txt, x, t0, col, _, n in self.floats:
            k = (now - t0) / 1900.0; s = font.render(txt, True, col); sh = font.render(txt, True, (8, 7, 6)); a = int(255 * min(1.0, (1 - k) * 2.2))
            s.set_alpha(a); sh.set_alpha(a); y = 66 + 34 * (1 - (1 - k) ** 2) + n * 22; surf.blit(sh, (x + 1, y + 1)); surf.blit(s, (x, y))
