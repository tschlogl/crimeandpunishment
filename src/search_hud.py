"""Andamento da busca: relogio, fosforos, passos, multidao ou o olhar de quem vigia."""
import math, pygame
from ornament import BRASS, BRASS_HI, BRASS_LO, cached
from ui_widgets import C_GOLD, C_MUTED, C_SUSP, C_REDEMP, wrap_text

HOW = {'calm': ('Busca tranquila', 'Quiet search'), 'dark': ('No escuro', 'In the dark'), 'crowd': ('Entre a multidão', 'Among the crowd'), 'steps': ('Passos se aproximam', 'Footsteps approach'), 'watched': ('Sob vigilância', 'Under watch')}
TIP = {'calm': ('Segure o botão do mouse para vasculhar.', 'Hold the mouse button to rummage.'), 'dark': ('Só a chama mostra a cena. Segure para vasculhar.', 'Only the flame shows the scene. Hold to rummage.'), 'crowd': ('Cada canto vazio chama atenção. Segure para vasculhar.', 'Every empty corner draws attention. Hold to rummage.'),
       'steps': ('Feche a janela antes que cheguem. Segure para vasculhar.', 'Close the window before they arrive. Hold to rummage.'), 'watched': ('Solte o botão quando o olho se abrir.', 'Let go when the eye opens.')}


def tube(surf, x, y, w, k, col, h=10):
    """Medidor de vidro com pontas de latao."""
    pygame.draw.rect(surf, (18, 13, 10), (x, y, w, h), border_radius=h // 2); fw = int((w - 4) * max(0.0, min(1.0, k)))
    if fw > 2: pygame.draw.rect(surf, col, (x + 2, y + 2, fw, h - 4), border_radius=h // 2); pygame.draw.line(surf, tuple(min(255, c + 60) for c in col), (x + 4, y + 3), (x + max(4, fw - 3), y + 3), 1)
    pygame.draw.rect(surf, BRASS, (x, y, w, h), 1, border_radius=h // 2)
    for ex in (x - 3, x + w - 2): pygame.draw.rect(surf, BRASS_LO, (ex, y - 2, 5, h + 4), border_radius=2); pygame.draw.rect(surf, BRASS_HI, (ex, y - 2, 5, h + 4), 1, border_radius=2)


def draw_eye(surf, cx, cy, rx, opened, col=(226, 214, 190), look=(0, 0), iris=(120, 70, 40)):
    ry = max(1, int(rx * 0.52 * opened)); box = pygame.Rect(cx - rx, cy - ry, rx * 2, ry * 2)
    if opened > 0.12:
        pygame.draw.ellipse(surf, col, box); ir = min(ry, int(rx * 0.42)); px, py = cx + int(look[0] * rx * 0.35), cy + int(look[1] * ry * 0.3)
        pygame.draw.circle(surf, iris, (px, py), ir); pygame.draw.circle(surf, (8, 6, 5), (px, py), max(1, ir // 2)); pygame.draw.circle(surf, (250, 246, 232), (px - ir // 3, py - ir // 3), max(1, ir // 6))
    pygame.draw.ellipse(surf, (52, 36, 24), box.inflate(4, 4), 3) if opened > 0.12 else pygame.draw.arc(surf, BRASS, (cx - rx, cy - rx // 2, rx * 2, rx), math.pi, 2 * math.pi, 2)


def _watch(surf, cx, cy, r, k, now):
    pygame.draw.circle(surf, BRASS_LO, (cx, cy), r + 4); pygame.draw.circle(surf, BRASS_HI, (cx, cy), r + 4, 1); pygame.draw.circle(surf, (226, 214, 186), (cx, cy), r)
    for i in range(12): a = i * math.pi / 6; pygame.draw.line(surf, (60, 44, 30), (cx + (r - 6) * math.sin(a), cy - (r - 6) * math.cos(a)), (cx + (r - 2) * math.sin(a), cy - (r - 2) * math.cos(a)), 2 if i % 3 == 0 else 1)
    a = 2 * math.pi * (1 - k); pygame.draw.line(surf, (40, 28, 20), (cx, cy), (cx + (r - 9) * math.sin(a), cy - (r - 9) * math.cos(a)), 3); a = now / 1000 * math.pi / 3
    pygame.draw.line(surf, (150, 40, 34), (cx, cy), (cx + (r - 6) * math.sin(a), cy - (r - 6) * math.cos(a)), 1); pygame.draw.circle(surf, (40, 28, 20), (cx, cy), 3)


def draw_rule(surf, res, run, x, y, w, pt, now):
    """Desenha o instrumento da regra e devolve o y seguinte."""
    r = run.rule; cx = x + w // 2; cap = ''
    if r in ('calm', 'steps'):
        k = run.secs_left() / run.p['secs']; _watch(surf, cx, y + 40, 34, k, now if k else 0); late = r == 'steps' and k < 0.35; tube(surf, x + 8, y + 88, w - 16, k, (196, 74, 60) if late else (206, 164, 84)); s = f'{run.secs_left():.0f}s'
        cap = (f'Recompensa do lugar: {s}' if pt else f'Reward of the place: {s}') if r == 'calm' and k else ('Sem pressa: só não há mais bônus.' if pt else 'No rush: only the bonus is gone.') if r == 'calm' else (f'Chegam em {s}' if pt else f'They arrive in {s}'); y += 104
    elif r == 'dark':
        for i in range(run.p['matches']):
            mx, on = cx + (i - 1) * 40, i < run.matches; pygame.draw.line(surf, (178, 138, 88) if on else (70, 58, 48), (mx, y + 66), (mx, y + 24), 4); burn = on and i == run.matches - 1; pygame.draw.circle(surf, (170, 50, 36) if on else (46, 38, 34), (mx, y + 22), 5)
            if burn: f = math.sin(now / 70); pygame.draw.ellipse(surf, (250, 170, 66), (mx - 6, y - 2 + f, 12, 24)); pygame.draw.ellipse(surf, (255, 240, 180), (mx - 3, y + 8 + f, 6, 12))
        tube(surf, x + 8, y + 78, w - 16, run.light(), (240, 160, 70)); cap = f'Fósforos: {run.matches}' if pt else f'Matches: {run.matches}'; y += 94
    elif r == 'crowd':
        for i in range(run.p['tries']):
            on = i < run.tries; ex = cx + int((i - (run.p['tries'] - 1) / 2) * 40); col = (188, 150, 88) if on else (60, 50, 44); pygame.draw.circle(surf, col, (ex, y + 18), 8); pygame.draw.polygon(surf, col, [(ex - 13, y + 54), (ex - 9, y + 30), (ex + 9, y + 30), (ex + 13, y + 54)])
        cap = f'Descuidos possíveis: {run.tries}' if pt else f'Slips allowed: {run.tries}'; y += 66
    else:
        ph, k = run.gaze(); o = 0.05 if ph == 0 else k * 0.6 if ph == 1 else 1.0; draw_eye(surf, cx, y + 34, 46, o, look=(math.sin(now / 500), 0)); a = run.attention; tube(surf, x + 8, y + 74, w - 16, a / 100, C_SUSP if a > 60 else (206, 130, 74))
        cap = (('Distraído', 'Looking away'), ('Está erguendo os olhos...', 'Raising the eyes...'), ('OLHANDO PARA VOCÊ', 'LOOKING AT YOU'))[ph][0 if pt else 1]; y += 90
    s = res.f_ui.render(cap, True, C_SUSP if r == 'watched' and run.gaze()[0] == 2 else C_GOLD); surf.blit(s, s.get_rect(midtop=(cx, y))); y += 26
    for l in wrap_text(TIP[r][0 if pt else 1], res.f_ui_sm, w): s = res.f_ui_sm.render(l, True, C_MUTED); surf.blit(s, s.get_rect(midtop=(cx, y))); y += 19
    return y


def _hole():
    s = pygame.Surface((64, 64), pygame.SRCALPHA)
    for yy in range(64):
        for xx in range(64): d = math.hypot(xx - 31.5, yy - 31.5) / 31.5; s.set_at((xx, yy), (4, 4, 8, int(238 * min(1.0, max(0.0, (d - 0.35) / 0.6)) ** 1.1)))
    return s


def draw_dark(surf, R, pos, light, now):
    """Escuridao com um halo de chama em volta do cursor."""
    veil = pygame.Surface(R.size, pygame.SRCALPHA); veil.fill((4, 4, 8, 238))
    if pos and light > 0:
        r = int(100 + 140 * min(1.0, light * 1.6) + 6 * math.sin(now / 90)); h = pygame.transform.smoothscale(cached('hole', _hole), (r * 2, r * 2)); at = (pos[0] - R.x - r, pos[1] - R.y - r)
        veil.fill((0, 0, 0, 0), (*at, r * 2, r * 2)); veil.blit(h, at)
    surf.blit(veil, R.topleft)
    if pos and light > 0: g = cached(('flame', r // 12), lambda: _glow(r // 12 * 12)); surf.blit(g, g.get_rect(center=pos), special_flags=pygame.BLEND_RGB_ADD)


def _glow(r):
    s = pygame.Surface((r * 2, r * 2))
    for i in range(20): k = (i / 20) ** 2; pygame.draw.circle(s, (int(70 * k), int(38 * k), int(12 * k)), (r, r), int(r * (1 - i / 20)))
    return s
