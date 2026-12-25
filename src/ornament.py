"""Ornamentos de epoca: couro, latao gravado, molduras com cantoneiras e fotografias antigas. Tudo desenhado por codigo e guardado em cache."""
import math, random, pygame

BRASS, BRASS_HI, BRASS_LO = (176, 142, 74), (232, 204, 138), (92, 70, 36)
_cache = {}


def cached(key, fn, cap=160):
    if key not in _cache:
        if len(_cache) >= cap: _cache.pop(next(iter(_cache)))
        _cache[key] = fn()
    return _cache[key]


def _grain(w, h, seed, amp):
    rnd = random.Random(seed); s = pygame.Surface((max(1, w // 3), max(1, h // 3)), pygame.SRCALPHA)
    for _ in range(s.get_width() * s.get_height() // 5):
        c = rnd.choice(((255, 226, 176), (0, 0, 0))); s.set_at((rnd.randrange(s.get_width()), rnd.randrange(s.get_height())), (*c, rnd.randint(2, amp)))
    return pygame.transform.smoothscale(s, (w, h))


def notched(w, h, n, inset=0):
    """Contorno com cantos recortados, como placa de latao."""
    a, b, c, d = inset, inset, w - 1 - inset, h - 1 - inset
    return [(a + n, b), (c - n, b), (c, b + n), (c, d - n), (c - n, d), (a + n, d), (a, d - n), (a, b + n)]


def leather(w, h, rgba, n=7):
    def make():
        s = pygame.Surface((w, h), pygame.SRCALPHA)
        for y in range(h):
            k = 1.16 - 0.34 * (y / max(1, h - 1)); pygame.draw.line(s, (*[min(255, int(c * k)) for c in rgba[:3]], rgba[3] if len(rgba) > 3 else 255), (0, y), (w, y))
        s.blit(_grain(w, h, w * 7 + h, 16), (0, 0)); m = pygame.Surface((w, h), pygame.SRCALPHA); pygame.draw.polygon(m, (255, 255, 255, 255), notched(w, h, n)); s.blit(m, (0, 0), special_flags=pygame.BLEND_RGBA_MIN); return s
    return cached(('leather', w, h, tuple(rgba), n), make)


def plate(surf, rect, hover=False, active=False, accent=None):
    """Placa de botao: couro escuro, filete duplo de latao e losangos quando o mouse esta em cima."""
    r = pygame.Rect(rect)
    def make():
        s = leather(r.w, r.h, (66, 48, 32, 250) if hover else (38, 29, 22, 246), 6).copy(); c = BRASS_HI if hover or active else BRASS
        pygame.draw.lines(s, c, True, notched(r.w, r.h, 6), 1); pygame.draw.lines(s, BRASS_LO, True, notched(r.w, r.h, 5, 3), 1)
        if (hover or active) and r.h >= 26:
            for x in (9, r.w - 10): pygame.draw.polygon(s, accent or BRASS_HI, [(x, r.h // 2 - 4), (x + 4, r.h // 2), (x, r.h // 2 + 4), (x - 4, r.h // 2)])
        return s
    surf.blit(cached(('plate', r.w, r.h, hover, active, accent), make), r.topleft)


def _corner(sz):
    """Cantoneira com voluta."""
    s = pygame.Surface((sz * 3, sz * 3), pygame.SRCALPHA); z = sz * 3
    def curl(cx, cy, r0, a0, turns, d, col, w):
        p = []
        for i in range(40):
            k = i / 39; a = a0 + d * turns * 2 * math.pi * k; r = r0 * (1 - 0.86 * k); p.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        pygame.draw.lines(s, col, False, p, w)
    for off, col, w in ((3, (12, 8, 5, 200), 7), (0, BRASS, 6), (-1, BRASS_HI, 2)):
        pygame.draw.line(s, col, (6 + off, 6 + off), (z, 6 + off), w); pygame.draw.line(s, col, (6 + off, 6 + off), (6 + off, z), w)
        curl(z * 0.50 + off, z * 0.27 + off, z * 0.17, -math.pi / 2, 1.2, 1, col, w); curl(z * 0.27 + off, z * 0.50 + off, z * 0.17, math.pi, 1.2, -1, col, w)
        pygame.draw.circle(s, col, (int(z * 0.27) + off, int(z * 0.27) + off), max(2, z // 22 + (w > 4)))
    return pygame.transform.smoothscale(s, (sz, sz))


def frame(surf, rect, sz=46):
    """Moldura de janela: filetes duplos de latao com cantoneiras."""
    r = pygame.Rect(rect)
    def make():
        s = pygame.Surface((r.w, r.h), pygame.SRCALPHA)
        for i, c in ((0, (14, 10, 7)), (1, BRASS), (2, BRASS_HI), (3, BRASS_LO), (8, BRASS_LO)): pygame.draw.rect(s, c, (i, i, r.w - 2 * i, r.h - 2 * i), 1)
        c = _corner(sz)
        for fx, fy in ((0, 0), (1, 0), (0, 1), (1, 1)): s.blit(pygame.transform.flip(c, fx, fy), (fx * (r.w - sz), fy * (r.h - sz)))
        return s
    surf.blit(cached(('frame', r.w, r.h, sz), make), r.topleft)


def rule(surf, cx, y, w, col=BRASS):
    """Filete tipografico com losango no meio."""
    pygame.draw.line(surf, col, (cx - w // 2, y), (cx - 9, y), 1); pygame.draw.line(surf, col, (cx + 9, y), (cx + w // 2, y), 1)
    pygame.draw.polygon(surf, col, [(cx, y - 4), (cx + 5, y), (cx, y + 4), (cx - 5, y)])
