"""O achado na tela: a busca para, a peca cresce em luz e so vai para a mochila ou o diario quando o jogador confirma."""
import math, random, pygame
from ornament import leather, frame, rule, cached
from game_state import ITEMS_IMG, match_asset
from inventory_view import EFF_INFO
from ui_widgets import C_GOLD, C_TEXT, C_MUTED, C_SUSP, C_REDEMP, Button, wrap_text

W, H = 1280, 720
KICK = {'item': ('VOCÊ ENCONTROU', 'YOU FOUND'), 'coin': ('DINHEIRO ESQUECIDO', 'FORGOTTEN MONEY'), 'lore': ('UMA PISTA', 'A TRACE'), 'trap': ('UM DESCUIDO', 'A MISSTEP'), 'ghost': ('NÃO ESTAVA ALI', 'IT WAS NOT THERE')}


def _rays():
    s = pygame.Surface((700, 700), pygame.SRCALPHA)
    for i in range(18):
        a = i * math.pi / 9; w = 0.05 if i % 2 else 0.09; pygame.draw.polygon(s, (255, 214, 130, 60 if i % 2 else 105), [(350, 350), (350 + 345 * math.cos(a - w), 350 + 345 * math.sin(a - w)), (350 + 345 * math.cos(a + w), 350 + 345 * math.sin(a + w))])
    m = pygame.Surface((700, 700), pygame.SRCALPHA); m.fill((255, 255, 255, 0)); g = pygame.Surface((700, 700), pygame.SRCALPHA)
    for r in range(345, 5, -5): k = 1 - r / 350; pygame.draw.circle(m, (255, 255, 255, int(255 * k ** 0.8)), (350, 350), r); pygame.draw.circle(g, (255, 200, 112, int(120 * k ** 2.2)), (350, 350), r)
    s = pygame.transform.gaussian_blur(s, 5); s.blit(m, (0, 0), special_flags=pygame.BLEND_RGBA_MULT); g.blit(s, (0, 0)); return g


class FindCard:
    """find: dict(kind, key, name, text, img, fx_lines [(texto, cor)], btn, origin)."""
    def __init__(self, res, find, pt):
        self.res, self.f, self.pt, self.t0, self.closing, self.btn = res, find, pt, pygame.time.get_ticks(), 0, None; rnd = random.Random(find['key'])
        self.motes = [(rnd.uniform(0, 6.28), rnd.uniform(40, 210), rnd.uniform(0.4, 1.5), rnd.uniform(0, 6)) for _ in range(26)]
        self.img = self._picture()

    def _picture(self):
        if self.f.get('img'): return self.res.image(f"itens/{self.f['img']}", (230, 230), True)
        if self.f.get('crop'):
            """Pista de cenario: o trecho da propria pintura, num medalhao."""
            m = pygame.Surface((440, 440), pygame.SRCALPHA); pygame.draw.circle(m, (255, 255, 255, 255), (220, 220), 214); s = pygame.transform.smoothscale(self.f['crop'], (440, 440)).convert_alpha(); s.blit(m, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
            for r, w, c in ((214, 12, (58, 42, 24)), (216, 5, (196, 160, 88)), (204, 2, (232, 204, 138))): pygame.draw.circle(s, c, (220, 220), r, w)
            return pygame.transform.smoothscale(s, (220, 220))
        return None

    def ready(self): return pygame.time.get_ticks() - self.t0 > 650
    def confirm(self):
        if self.ready() and not self.closing: self.closing = pygame.time.get_ticks(); return True
        return False
    def done(self): return self.closing and pygame.time.get_ticks() - self.closing > 520

    def draw(self, surf, mpos):
        now = pygame.time.get_ticks(); t = (now - self.t0) / 1000.0; k = min(1.0, t / 0.55); ease = 1 - (1 - k) ** 3; back = ease + 0.18 * math.sin(k * math.pi); ghost = self.f['kind'] == 'ghost'
        c = (now - self.closing) / 520.0 if self.closing else 0.0; veil = pygame.Surface((W, H)); veil.fill((22, 4, 5) if ghost else (7, 5, 4)); veil.set_alpha(int(196 * ease * (1 - c))); surf.blit(veil, (0, 0))
        cx, cy = W // 2, 218; ox, oy = self.f['origin']; px, py = ox + (cx - ox) * ease, oy + (cy - oy) * ease
        if not ghost:
            rays = pygame.transform.rotozoom(cached('rays', _rays), t * 9 % 360, 0.82 * max(0.05, ease)); rays.set_alpha(int(255 * ease * (1 - c))); surf.blit(rays, rays.get_rect(center=(px, py)))
        for a, r, sp, ph in self.motes:
            rr = r * ease; x, y = px + rr * math.cos(a + t * 0.25 * sp), py + rr * 0.8 * math.sin(a + t * 0.25 * sp) - t * 5 * sp; b = 0.5 + 0.5 * math.sin(t * 3 * sp + ph)
            if c == 0: pygame.draw.circle(surf, (int(120 + 130 * b), int(70 + 60 * b) if ghost else int(100 + 110 * b), int(60 + 50 * b)), (int(x), int(y)), 2 if b > 0.6 else 1)
        if self.img:
            z = max(0.05, back) * (1 - 0.86 * c); tx, ty = (992, 28) if self.f['kind'] in ('item', 'coin') else (1213, 28); e2 = c * c * (3 - 2 * c); im = pygame.transform.rotozoom(self.img, 2.5 * math.sin(t * 1.3) + 40 * c, z)
            if ghost and t > 1.2: im.set_alpha(max(0, int(255 * (1 - (t - 1.2) / 1.6))))
            surf.blit(im, im.get_rect(center=(px + (tx - px) * e2, py + (ty - py) * e2 + 4 * math.sin(t * 2))))
        if c: return
        self._text(surf, mpos, ease, t, ghost)

    def _text(self, surf, mpos, ease, t, ghost):
        pt = self.pt; f = self.f; lines = wrap_text(f['text'], self.res.f_text, 560)[:6]; fx = f['fx_lines']; h = 138 + 26 * len(lines) + 24 * len(fx); w = 660; x, y = (W - w) // 2, 340 + int(40 * (1 - ease))
        box = pygame.Surface((w, h), pygame.SRCALPHA); box.blit(leather(w, h, (30, 22, 17, 250)), (0, 0)); frame(box, (0, 0, w, h), 40); s = self.res.f_ui.render(KICK[f['kind']][0 if pt else 1], True, C_SUSP if f['kind'] in ('trap', 'ghost') else C_MUTED); box.blit(s, s.get_rect(center=(w // 2, 28)))
        s = self.res.f_title.render(f['name'], True, C_GOLD); box.blit(s, s.get_rect(center=(w // 2, 58))); rule(box, w // 2, 84, 260); yy = 96
        for l in lines: s = self.res.f_text.render(l, True, C_TEXT); box.blit(s, s.get_rect(midtop=(w // 2, yy))); yy += 26
        yy += 6
        for i, (txt, col) in enumerate(fx):
            a = max(0.0, min(1.0, (t - 0.7 - 0.25 * i) / 0.3)); s = self.res.f_sub.render(txt, True, col); s.set_alpha(int(255 * a)); box.blit(s, s.get_rect(midtop=(w // 2, yy))); yy += 24
        box.set_alpha(int(255 * ease)); surf.blit(box, (x, y)); self.btn = None
        if self.ready(): self.btn = Button((W // 2 - 170, y + h + 12, 340, 44), f['btn'], self.res.f_ui, fg=C_GOLD, align='center'); self.btn.draw(surf, mpos)


def item_find(state, key, name, pt, fx_lines, origin):
    eff = state.items.get(key, {}).get('use_effect_player', ''); info = EFF_INFO.get(eff); fx = list(fx_lines)
    if info: fx.append((info[0 if pt else 1], info[2]))
    return {'kind': 'item', 'key': key, 'name': name, 'text': state.items.get(key, {}).get('description', ''), 'img': match_asset(ITEMS_IMG, key, 'item_coin.png'), 'fx_lines': fx,
            'btn': 'GUARDAR NA MOCHILA  [Enter]' if pt else 'PUT IN THE SATCHEL  [Enter]', 'origin': origin}


def clue_find(kind, key, name, text, crop, fx_lines, origin, pt):
    lbl = {'coin': ('GUARDAR OS RUBLOS', 'KEEP THE RUBLES'), 'ghost': ('LIMPAR AS MÃOS', 'WIPE YOUR HANDS')}.get(kind, ('ANOTAR NO DIÁRIO', 'NOTE IT IN THE JOURNAL'))[0 if pt else 1]
    return {'kind': kind, 'key': key, 'name': name, 'text': text, 'img': 'item_coin.png' if kind == 'coin' else 'item_rag.png' if kind == 'ghost' else None, 'crop': crop, 'fx_lines': fx_lines, 'btn': f'{lbl}  [Enter]', 'origin': origin}


GOOD, BAD = C_REDEMP, C_SUSP
