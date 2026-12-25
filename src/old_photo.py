"""Fotografia de epoca: sepia, passe-partout de papel, sombra e leve inclinacao, para a imagem pertencer a pagina."""
import pygame
from ornament import cached, _grain


def _sepia(img):
    g = pygame.transform.grayscale(img); g.fill((255, 226, 184, 255), special_flags=pygame.BLEND_RGBA_MULT); g.fill((26, 15, 4, 0), special_flags=pygame.BLEND_RGBA_ADD); return g


def _print(res, rel, w, h, oval, color):
    """A imagem impressa: fundo de estudio, figura em sepia e bordas gastas."""
    s = pygame.Surface((w, h), pygame.SRCALPHA)
    for y in range(h): k = 1 - 0.45 * (y / h); pygame.draw.line(s, (int(178 * k), int(148 * k), int(108 * k), 255), (0, y), (w, y))
    if rel.startswith('cenarios/'): src = res.image(rel, (w, max(h, w * 9 // 16))); pos = src.get_rect(center=(w // 2, h // 2)) if src else None
    else:
        src = res.image(rel, (int(w * 1.32), int(h * 1.12)), True)
        if src is not None: pos = src.get_rect(midtop=(w // 2, int(h * 0.06)))
    if src is None: return s
    fig = _sepia(src)
    if color: hint = src.copy(); hint.set_alpha(color); fig.blit(hint, (0, 0))
    s.blit(fig, pos); s.blit(_grain(w, h, w + h, 34), (0, 0)); vig = pygame.Surface((32, 32), pygame.SRCALPHA)
    for y in range(32):
        for x in range(32):
            d = ((x - 15.5) ** 2 + (y - 15.5) ** 2) ** 0.5 / 21.9; vig.set_at((x, y), (30, 16, 6, int(170 * max(0, d - 0.5) * 2)))
    s.blit(pygame.transform.smoothscale(vig, (w, h)), (0, 0)); m = pygame.Surface((w * 2, h * 2), pygame.SRCALPHA)
    (pygame.draw.ellipse if oval else pygame.draw.rect)(m, (255, 255, 255, 255), m.get_rect()); s.blit(pygame.transform.smoothscale(m, (w, h)), (0, 0), special_flags=pygame.BLEND_RGBA_MIN); return s


def photo(res, rel, size, tilt=0.0, oval=True, color=70, clip=False):
    """Cartao pronto (com sombra) para colar na pagina. None se a imagem nao existe."""
    if not res.path(rel).exists(): return None
    def make():
        w, h = size; card = pygame.Surface((w, h), pygame.SRCALPHA); card.fill((226, 208, 172, 255)); card.blit(_grain(w, h, 5, 26), (0, 0))
        pygame.draw.rect(card, (150, 118, 72), (0, 0, w, h), 1); pygame.draw.rect(card, (176, 140, 84), (6, 6, w - 12, h - 12), 1)
        iw, ih = w - 26, h - 30; pr = _print(res, rel, iw, ih, oval, color); card.blit(pr, (13, 13)); r = pygame.Rect(12, 12, iw + 2, ih + 2)
        (pygame.draw.ellipse if oval else pygame.draw.rect)(card, (120, 88, 46), r, 2); pygame.draw.line(card, (150, 118, 72), (w // 2 - 22, h - 10), (w // 2 + 22, h - 10), 1)
        pad = 18; out = pygame.Surface((w + pad * 2, h + pad * 2), pygame.SRCALPHA); sh = pygame.Surface(out.get_size(), pygame.SRCALPHA)
        pygame.draw.rect(sh, (30, 16, 6, 150), (pad + 5, pad + 7, w, h)); out.blit(pygame.transform.gaussian_blur(sh, 6), (0, 0)); out.blit(card, (pad, pad))
        if clip:
            for c, o in (((60, 44, 26), 1), ((206, 176, 112), 0)): x = pad + w // 2 - 6 + o; pygame.draw.lines(out, c, False, [(x, pad + 26), (x, pad - 8), (x + 12, pad - 8), (x + 12, pad + 34), (x + 4, pad + 34), (x + 4, pad)], 2)
        return pygame.transform.rotozoom(out, tilt, 1.0) if tilt else out
    return cached(('photo', rel, size, tilt, oval, color, clip), make)


def medallion(res, rel, size=(206, 270)):
    """So a imagem oval, para encaixar na moldura que ja existe pintada na capa do dossie."""
    if not res.path(rel).exists(): return None
    return cached(('medal', rel, size), lambda: _print(res, rel, *size, True, 80))
