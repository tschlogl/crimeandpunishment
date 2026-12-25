"""Cartela do amanhecer, passagem entre lugares e tela dos tres finais."""
import json, pygame
from game_state import BASE, SCENES, match_asset, loc_label
from manuscript import epilogue_prose
from canon_tracker import canon_report
from psyche import shift
from story import unlock
from ornament import frame
from ui_widgets import C_GOLD, C_TEXT, C_MUTED, C_SUSP, Button, wrap_text, draw_panel

W, H = 1280, 720
EVENTS = json.loads((BASE / 'data' / 'day_events.json').read_text(encoding='utf-8'))
END_ART = {'public_confession': 'earth', 'porfiry_pact': 'pact', 'captured': 'captured'}   # gravuras em assets/images/ui/finais
FADE = (900, 2100, 3300)


def apply_day(state):
    """Aplica o evento do novo dia uma unica vez. Retorna o evento ou None."""
    ev = EVENTS.get(str(state.day))
    if not ev: return None
    k, v = ev['trait']; shift(state, k, v); state.suspicion = min(100, state.suspicion + ev['susp'])
    unlock(state, [ev['loc']]); state.add_log(ev[state.lang][1]); return ev


class StoryView:
    def __init__(self, res, i18n): self.res, self.i18n, self.t0, self.btns, self.end, self.bg = res, i18n, 0, [], None, None

    def open(self, end=None): self.t0 = pygame.time.get_ticks(); self.end, self.bg, self.btns = end, None, []
    def ready(self): return pygame.time.get_ticks() - self.t0 > 700

    def _bg(self, surf, name, dim):
        if self.bg is None: self.bg = pygame.image.load(str(self.res.path(name))).convert(); self.bg = pygame.transform.smoothscale(self.bg, (W + 160, H + 90)); self.bg.fill((dim, dim, int(dim * 1.04)), special_flags=pygame.BLEND_RGB_MULT)
        k = min(1.0, (pygame.time.get_ticks() - self.t0) / 26000.0); surf.blit(self.bg, (-int(150 * k), -int(80 * k)))

    def _center(self, surf, font, txt, y, col, a=255):
        for off, c in ((2, (6, 5, 4)), (0, col)): s = font.render(txt, True, c); s.set_alpha(a); surf.blit(s, s.get_rect(center=(W // 2 + off, y + off)))

    def draw_dawn(self, surf, state, mpos):
        ev = EVENTS[str(state.day)]; pt = state.lang == 'pt'; t = pygame.time.get_ticks() - self.t0; self._bg(surf, 'cenarios/' + match_asset(SCENES, ev['loc'], 'bg_garret.png'), 96); f = lambda a, d=700: int(255 * max(0.0, min(1.0, (t - a) / d)))
        self._center(surf, self.res.f_italic, f"{6 + state.day} de julho de 1866" if pt else f"July {6 + state.day}, 1866", 210, C_MUTED, f(200))
        self._center(surf, self.res.f_big, f"{'DIA' if pt else 'DAY'} {state.day}", 262, C_GOLD, f(400)); w = int(240 * f(700) / 255); pygame.draw.line(surf, C_GOLD, (W // 2 - w, 302), (W // 2 + w, 302), 1)
        self._center(surf, self.res.f_title, ev[state.lang][0], 336, C_TEXT, f(900))
        for i, l in enumerate(wrap_text(ev[state.lang][1], self.res.f_text, 800)): self._center(surf, self.res.f_text, l, 396 + i * 32, C_TEXT, f(1400 + i * 450))
        if t > 2600 and (t // 600) % 2: self._center(surf, self.res.f_ui_sm, self.i18n.t('intro.next'), H - 70, C_MUTED)

    def draw_end(self, surf, state, mpos):
        pt = state.lang == 'pt'; end = self.end or 'captured'; t = pygame.time.get_ticks() - self.t0; self._bg(surf, f'ui/finais/{END_ART[end]}.jpg', 236); v = pygame.Surface((W, H)); v.set_alpha(int(190 * max(0.0, min(1.0, (t - 1800) / 1500)))); surf.blit(v, (0, 0)); t -= 2200; a = lambda s, d=900: int(255 * max(0.0, min(1.0, (t - s) / d)))
        self._center(surf, self.res.f_ui_sm, 'FIM DA JORNADA' if pt else 'JOURNEY COMPLETE', 104, C_MUTED, a(300))
        self._center(surf, self.res.f_big, self.i18n.t({'public_confession': 'end.confession', 'porfiry_pact': 'end.pact'}.get(end, 'end.captured')), 156, C_GOLD if end != 'captured' else C_SUSP, a(600))
        sc, verd, _ = canon_report(state); dom = max(state.traits, key=state.traits.get)
        self._center(surf, self.res.f_italic, f"{self.i18n.t('prof.arch_' + dom)}   {'Fidelidade ao romance' if pt else 'Canon alignment'}: {sc}%", 206, C_GOLD, a(1200))
        for i, l in enumerate(wrap_text(epilogue_prose(end, pt), self.res.f_text, 860)): self._center(surf, self.res.f_text, l, 266 + i * 32, C_TEXT, a(1900 + i * 650))
        rows = [('READ_BOOK', 'LER O CONTO COMPLETO' if pt else 'READ THE COMPLETE TALE', C_GOLD), ('EXPORT_BOOK', 'EXPORTAR LIVRO (HTML)' if pt else 'EXPORT BOOK (HTML)', C_GOLD), ('MENU', self.i18n.t('pause.menu'), C_SUSP)]
        self.btns = [(k, Button((W // 2 - 220, 510 + i * 54, 440, 44), lbl, self.res.f_ui, fg=c, align='center')) for i, (k, lbl, c) in enumerate(rows)] if t > 1200 else []
        for _, b in self.btns: b.draw(surf, mpos)

    def draw_fade(self, surf, g):
        """Escurece, mostra o nome do destino e clareia. Troca o lugar no meio."""
        dt = pygame.time.get_ticks() - g.fade_ts; a, b, c = FADE
        if dt >= a and g.fade_next: g.arrive()
        if dt >= c: g.fade_ts = 0; return
        k = dt / a if dt < a else (1.0 if dt < b else 1 - (dt - b) / (c - b)); s = pygame.Surface((W, H)); s.set_alpha(int(255 * min(1.0, k))); surf.blit(s, (0, 0))
        if g.state and dt >= a: self._center(surf, self.res.f_big, loc_label(g.state.location, g.state.lang == 'pt'), H // 2, C_GOLD, int(255 * k))

    def draw_confirm(self, surf, g, mpos):
        title, text, yes, _ = g.confirm; s = pygame.Surface((W, H), pygame.SRCALPHA); s.fill((8, 7, 6, 205)); surf.blit(s, (0, 0)); lines = wrap_text(text, self.res.f_text, 560); h = 150 + 28 * len(lines); x, y = W // 2 - 320, H // 2 - h // 2
        draw_panel(surf, (x, y, 640, h), (22, 19, 17, 252)); frame(surf, (x, y, 640, h), 38); self._center(surf, self.res.f_title, title, y + 36, C_GOLD)
        for i, l in enumerate(lines): self._center(surf, self.res.f_text, l, y + 78 + i * 28, C_TEXT)
        self.btns = [('YES', Button((x + 28, y + h - 60, 284, 42), yes, self.res.f_ui, fg=C_SUSP, align='center')), ('NO', Button((x + 328, y + h - 60, 284, 42), self.i18n.t('btn.back'), self.res.f_ui, fg=C_TEXT, align='center'))]
        for _, b in self.btns: b.draw(surf, mpos)
