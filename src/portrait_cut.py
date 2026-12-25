"""Limpeza dos retratos: fundo branco, linhas soltas, furos do recorte e halo claro na borda."""
import pygame


def shifted(mask, n):
    out = mask.copy()
    for dx, dy in ((n, 0), (-n, 0), (0, n), (0, -n)): out = out.overlap_mask(mask, (dx, dy))
    return out


def cut_white(img):
    """Remove fundo branco ligado a borda (o retrato do oficial Volkov veio sem recorte)."""
    w, h = img.get_size()
    if min(img.get_at((2, 2))[:]) < 235 or min(img.get_at((w - 3, 2))[:]) < 235: return img
    m = pygame.mask.from_threshold(img, (255, 255, 255, 255), (26, 26, 26, 255)); bg = pygame.mask.Mask((w, h))
    for p in ((2, 2), (w - 3, 2), (2, h - 3), (w - 3, h - 3), (2, h // 2), (w - 3, h // 2)):
        if m.get_at(p) and not bg.get_at(p): bg.draw(m.connected_component(p), (0, 0))
    bg.invert(); out = pygame.Surface((w, h), pygame.SRCALPHA)
    return bg.to_surface(out, setsurface=img, unsetcolor=(0, 0, 0, 0))


def fill_holes(img):
    """O recorte de Dunia e Pulqueria furou cabelo, xale e vestido onde a pintura era preta: devolve o preto."""
    w, h = img.get_size(); hole = pygame.mask.from_surface(img, 60); hole.invert(); under = pygame.Surface((w, h), pygame.SRCALPHA)
    if not hole.get_at((0, 0)) or max(img.get_at((0, 0))[:3]) > 40: return img
    fill = hole.copy()
    for p in [(x, 0) for x in range(0, w, 4)] + [(x, y) for y in range(0, h, 4) for x in (0, w - 1)]:
        if fill.get_at(p): fill.erase(hole.connected_component(p), (0, 0))
    if not fill.count(): return img
    for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)): fill.to_surface(under, setcolor=(20, 16, 16, 255), unsetcolor=None, dest=(dx, dy))
    under.blit(img, (0, 0)); return under


def clean(img, limit=700):
    """Devolve o retrato pronto para compor sobre qualquer cenario."""
    w, h = img.get_size(); sc = min(1.0, limit / max(w, h))
    if max(w, h) < 1000: img = fill_holes(img)   # so os retratos de Dunia e Pulqueria tem furos; feitos em tamanho cheio
    if sc < 1.0: img = pygame.transform.smoothscale(img, (int(w * sc), int(h * sc)))
    img = cut_white(img)
    w, h = img.get_size(); m = pygame.mask.from_surface(img, 90)
    row, col = pygame.mask.Mask((w, 1), fill=True), pygame.mask.Mask((1, h), fill=True); m2 = m.copy()   # moldura fina que sobrou da imagem original
    for i in range(14):
        if m.overlap_area(row, (0, i)) > w * 0.75: m2.erase(pygame.mask.Mask((w, 4), fill=True), (0, max(0, i - 1)))
        if m.overlap_area(row, (0, h - 1 - i)) > min(w * 0.985, m.overlap_area(row, (0, h - 16)) * 1.04): m2.erase(row, (0, h - 1 - i))
        for x in (i, w - 1 - i):
            if m.overlap_area(col, (x, 0)) > h * 0.75: m2.erase(pygame.mask.Mask((4, h), fill=True), (max(0, x - 1), 0))
    body = m2.connected_component(); core = shifted(body, 1)
    edge = pygame.transform.gaussian_blur(core.to_surface(setcolor=(255, 255, 255, 255), unsetcolor=(255, 255, 255, 0)), 1)
    out = img.copy(); out.blit(edge, (0, 0), special_flags=pygame.BLEND_RGBA_MULT); return out
