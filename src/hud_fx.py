"""Barras que deslizam ate o valor novo e numeros que sobem quando algo muda."""
import math, pygame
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
        """Tubo de vidro com latao nas pontas: o liquido sobe devagar, brilha e ferve quando passa de 70."""
        sh = self.shown.get(k, real); lo, hi = min(sh, real), max(sh, real); now = pygame.time.get_ticks(); H = 10
        pygame.draw.rect(surf, (18, 13, 11), (x, y, w, H), border_radius=5); fw = int(w * lo / 100)
        if hi - lo > 0.5: pygame.draw.rect(surf, (245, 235, 205), (x, y + 1, int(w * hi / 100), H - 2), border_radius=4)
        if fw > 3:
            hot = 0.5 + 0.5 * math.sin(now / 170) if real >= 70 and k == 'suspicion' else 0
            for i in range(H - 2): q = (0.52, 0.8, 1.12, 1.25, 1.05, 0.88, 0.7, 0.5)[i] + 0.25 * hot; d = 2 if i in (0, H - 3) else 0; pygame.draw.line(surf, [min(255, int(c * q)) for c in col], (x + 1 + d, y + 1 + i), (x + fw - 1 - d, y + 1 + i))
            gx = x + (now // 14) % max(60, w * 3)
            if gx < x + fw - 6: pygame.draw.line(surf, [min(255, c + 90) for c in col], (gx, y + 2), (gx + 5, y + 2), 2)
        pygame.draw.line(surf, (120, 108, 92), (x + 5, y + 2), (x + w - 6, y + 2), 1) if fw < 6 else None
        for i in range(1, 4): pygame.draw.line(surf, BRASS_LO, (x + w * i // 4, y + H - 3), (x + w * i // 4, y + H), 1)
        pygame.draw.rect(surf, BRASS, (x - 1, y - 1, w + 2, H + 2), 1, border_radius=6)
        for ex in (x - 5, x + w): pygame.draw.rect(surf, BRASS_LO, (ex, y - 3, 6, H + 6), border_radius=2); pygame.draw.rect(surf, BRASS_HI, (ex, y - 3, 6, H + 6), 1, border_radius=2)

    def draw_floats(self, surf, font):
        now = pygame.time.get_ticks(); self.floats = [f for f in self.floats if now - f[2] < 1900]
        for txt, x, t0, col, _, n in self.floats:
            k = (now - t0) / 1900.0; s = font.render(txt, True, col); sh = font.render(txt, True, (8, 7, 6)); a = int(255 * min(1.0, (1 - k) * 2.2))
            s.set_alpha(a); sh.set_alpha(a); y = 66 + 34 * (1 - (1 - k) ** 2) + n * 22; surf.blit(sh, (x + 1, y + 1)); surf.blit(s, (x, y))


def thread(surf, x, y, w, pct):
    """O vinculo como o fio vermelho do icone: frouxo quando se e estranho, esticado quando se confia."""
    k = max(0.0, min(1.0, pct / 100)); sag = 13 * (1 - k) ** 1.2; pts = [(x + w * i / 24, y + sag * math.sin(math.pi * i / 24)) for i in range(25)]; n = max(2, int(1 + 24 * k))
    for a, b in zip(pts[n - 1::2], pts[n::2]): pygame.draw.line(surf, (110, 96, 88), a, b, 1)
    pygame.draw.lines(surf, (40, 8, 10), False, [(a, b + 1) for a, b in pts[:n]], 3); pygame.draw.lines(surf, (214, 58, 58), False, pts[:n], 2); pygame.draw.circle(surf, (240, 120, 104), pts[n - 1], 3)
    for e in (pts[0], pts[-1]): pygame.draw.circle(surf, BRASS_LO, e, 4); pygame.draw.circle(surf, BRASS_HI, e, 4, 1)
