"""Trajeto pela cidade: posicao dos lugares na gravura, custo da viagem e a linha tracejada que a carruagem percorre."""
import math, pygame

# posicao dentro do quadro do mapa (730x510), sobre ruas e canais da gravura
COORDS = {'Stairwell':(240,276),'Garret':(218,262),'Courtyard':(334,316),'Haymarket':(388,258),'Tavern':(440,322),'Bridge':(291,186),'Apartment Building':(170,366),'Pawnbroker':(100,334),'Sonya':(104,196),'Katerina':(152,150),'Porfiry':(566,150),'Police Station':(484,196),'Pulcheria':(560,284),'Lodging':(78,274),'Kitchen':(186,292),'Garden':(500,32)}
INK = (112, 26, 22)
TRIP = (650, 2.6, 1700)  # base ms, ms por pixel, teto


def loc_xy(name):
    for k, xy in COORDS.items():
        if k in name: return xy
    return (388, 258)


HOUSE = ('Garret', 'Stairwell', 'Kitchen')


def home(l): return 'Garret' if any(k in l for k in HOUSE) else l


def same_house(a, b): return home(a) == home(b) == 'Garret'


def travel_cost(src, dst, exits, streets=0):
    """0 no mesmo quarteirao, 1 ou 2 periodos conforme a distancia. Quem conhece as ruas (nivel 3) corta caminho."""
    if src == dst or dst in exits or home(src) == home(dst) or (home(dst) == 'Garret' and 'Haymarket' in src) or (home(src) == 'Garret' and 'Haymarket' in dst): return 0
    (x1, y1), (x2, y2) = loc_xy(src), loc_xy(dst); c = 1 if math.hypot(x2 - x1, y2 - y1) < 400 else 2
    return max(1, c - 1) if streets >= 3 else c


def path(a, b, n=48):
    """Curva suave entre dois pontos, como rota riscada a pena."""
    (x1, y1), (x2, y2) = a, b; d = math.hypot(x2 - x1, y2 - y1) or 1; k = min(46, d * 0.18); mx, my = (x1 + x2) / 2 + (y2 - y1) / d * k, (y1 + y2) / 2 - (x2 - x1) / d * k
    return [((1 - t) ** 2 * x1 + 2 * t * (1 - t) * mx + t * t * x2, (1 - t) ** 2 * y1 + 2 * t * (1 - t) * my + t * t * y2) for t in (i / n for i in range(n + 1))]


def dashed(surf, pts, col, w, phase=0.0, upto=1.0):
    for i in range(int((len(pts) - 1) * upto)):
        if int(i - phase) % 4 < 2: pygame.draw.line(surf, col, pts[i], pts[i + 1], w)


def duration(a, b): return min(TRIP[2], TRIP[0] + TRIP[1] * math.hypot(a[0] - b[0], a[1] - b[1]))


def spots(p, w, h):
    """Lugares possiveis para o nome em volta de um pino, do melhor para o pior."""
    x, y = p; return [(x - w // 2, y + 15), (x - w // 2, y - 17 - h), (x - w - 16, y - h // 2), (x + 18, y - h // 2), (x - w - 10, y + 12), (x + 12, y + 12), (x - w - 10, y - 14 - h), (x + 12, y - 14 - h), (x - w // 2, y + 38), (x - w // 2, y - 40 - h)]


def place_labels(items, blocked, area):
    """Encaixa cada nome sem cobrir pinos, retratos nem outros nomes. items: (chave, ponto, largura, altura)."""
    out, used = {}, list(blocked)
    for k, p, w, h in items:
        best = min((pygame.Rect(x, y, w, h).clamp(area) for x, y in spots(p, w, h)), key=lambda r: sum(r.clip(b).w * r.clip(b).h for b in used)); out[k] = best; used.append(best.inflate(4, 4))
    return out


def compass(sheet, size):
    """A rosa dos ventos da propria gravura, que fica fora do recorte, num medalhao de pergaminho."""
    n = size * 2; c = pygame.transform.smoothscale(sheet.subsurface((26, 408, 300, 300)), (n, n)); m = pygame.Surface((n, n), pygame.SRCALPHA); pygame.draw.circle(m, (255, 255, 255, 255), (size, size), size - 4)
    s = c.convert_alpha(); s.blit(m, (0, 0), special_flags=pygame.BLEND_RGBA_MIN); pygame.draw.circle(s, (92, 70, 40), (size, size), size - 3, 5); pygame.draw.circle(s, (196, 160, 92), (size, size), size - 5, 2); return pygame.transform.smoothscale(s, (size, size))


def ease(k): return k * k * (3 - 2 * k)


def carriage(surf, x, y, left, t):
    """Pequena carruagem em silhueta."""
    s = pygame.Surface((46, 30), pygame.SRCALPHA); c = (34, 20, 14); b = math.sin(t / 60.0)
    pygame.draw.circle(s, (246, 226, 176, 210), (23, 15), 14); pygame.draw.circle(s, INK, (23, 15), 14, 1)
    pygame.draw.polygon(s, c, [(13, 9 + b), (25, 9 + b), (27, 17 + b), (14, 17 + b)]); pygame.draw.line(s, c, (27, 16 + b), (33, 14 + b), 1); pygame.draw.rect(s, (246, 226, 176), (17, 10 + b, 4, 4))
    for wx in (16, 24): pygame.draw.circle(s, c, (wx, 20), 3, 1)
    pygame.draw.ellipse(s, c, (29, 13 + b, 6, 4)); pygame.draw.line(s, c, (30, 16), (29 + b, 20), 1); pygame.draw.line(s, c, (34, 16), (35 - b, 20), 1)
    surf.blit(pygame.transform.flip(s, left, False), (int(x) - 23, int(y) - 15))
