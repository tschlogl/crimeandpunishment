"""Janela de busca: a pintura do lugar, a lupa, o andamento da regra local e o achado por cima."""
import math, pygame
from game_state import SCENES, match_asset
from scene_fx import load_place
from ui_widgets import C_GOLD, C_TEXT, C_MUTED, C_SUSP, wrap_text, draw_panel
from ornament import frame, rule
from profile_view import CloseSeal
from inventory_view import item_label
from search_clues import get_scene_clues, total_clues_count, item_spot, scene_key
from search_hud import draw_rule, draw_dark, HOW

DUST = {'pt': ('Apenas poeira antiga e sombras.', 'Nada. Só o próprio pulso.', 'Uma teia vazia.', 'Madeira gasta, mais nada.'), 'en': ('Only old dust and shadows.', 'Nothing. Only your own pulse.', 'An empty cobweb.', 'Worn wood, nothing else.')}
GHOST = {'pt': ('Uma mancha fresca', 'Os dedos saem vermelhos. Você esfrega a mão na manga, olha de novo, e não há mancha alguma.'), 'en': ('A fresh stain', 'Your fingers come away red. You rub them on your sleeve, look again, and there is no stain at all.')}


class SearchView:
    def __init__(self, res, i18n):
        self.res, self.i18n, self.btn_close, self.spots, self.scene_r, self.big = res, i18n, None, [], pygame.Rect(92, 148, 730, 510), None
        self.run = self.card = self.hold = self.say = self.pending = None; self.puffs, self.last, self.scrape, self.step, self.seen = [], 0, 0, 0, False

    def _entries(self, state, pt):
        done = set(state.searched_clues)
        def spot(n, i): x, y, h_pt, h_en = item_spot(state.location, n, i); return [x, y], (h_pt if pt else h_en)
        out = [('ITEM', i['name'], item_label(i['name'], pt), *spot(i['name'], n)) for n, i in enumerate(state.available_items())]
        if scene_key(state.location) == 'Garret' and 'axe' not in ' '.join(state.inventory).lower() and 'axe' not in ' '.join(state.collected_items): out.append(('AXE_HIDE', 'AXE_HIDE', 'Algo pesado' if pt else 'Something heavy', *spot('AXE_HIDE', 0)))
        for c in get_scene_clues(state.location):
            if c['id'] not in done: out.append((c['kind'], c['id'], c['pt' if pt else 'en'], c['pos'], (c['d_pt' if pt else 'd_en'], c['stat'], c['val'])))
        return out

    def _layout(self, state, pt):
        R = self.scene_r; self.spots = [(k, key, lbl, pygame.Rect(int(R.x + R.w * p[0]) - 34, int(R.y + R.h * p[1]) - 34, 68, 68), ex) for k, key, lbl, p, ex in self._entries(state, pt)]
        self.real, self.seen = len(self.spots), True
        if not hasattr(self.run, 'ghost'): self.run.ghost = state.dread >= 60 and bool(self.spots)
        if self.run.ghost:
            """A mente febril acrescenta um brilho que nao existe, longe dos verdadeiros."""
            cand = [(R.x + R.w * a, R.y + R.h * b) for a in (0.2, 0.5, 0.8) for b in (0.3, 0.6)]; p = max(cand, key=lambda c: min(math.hypot(c[0] - s[3].centerx, c[1] - s[3].centery) for s in self.spots) if self.spots else 0)
            nm, tx = GHOST['pt' if pt else 'en']; self.spots.append(('ghost', 'ghost', nm, pygame.Rect(int(p[0]) - 34, int(p[1]) - 34, 68, 68), (tx, '', 0)))

    def heat(self, pos):
        """0 frio, 1 em cima de algo: a lupa esquenta perto do que procura."""
        return max((max(0.0, 1 - math.hypot(pos[0] - s[3].centerx, pos[1] - s[3].centery) / 190.0) for s in self.spots), default=0.0)

    def _big(self, state, z=1.8):
        f = match_asset(SCENES, state.location, 'bg_garret.png')
        t = state.turns[state.turn_idx]
        if not self.big or self.big[0] != (f, t): im = load_place(self.res, f, t)[0]; self.big = ((f, t), pygame.transform.smoothscale(im, (int(self.scene_r.w * z), int(self.scene_r.h * z))), pygame.transform.smoothscale(im, self.scene_r.size))
        return self.big[1]

    def crop(self, state, pos, r=74):
        b = self._big(state); x, y = int((pos[0] - self.scene_r.x) * 1.8), int((pos[1] - self.scene_r.y) * 1.8); return b.subsurface(pygame.Rect(x - r, y - r, 2 * r, 2 * r).clamp(b.get_rect()).clip(b.get_rect())).copy()

    def draw(self, surf, state, mpos):
        w, h = surf.get_size(); pt = state.lang == 'pt'; now = pygame.time.get_ticks(); s = pygame.Surface((w, h), pygame.SRCALPHA); s.fill((10, 9, 8, 228)); surf.blit(s, (0, 0)); mx, my, mw, mh = 60, 72, w - 120, h - 102
        draw_panel(surf, (mx, my, mw, mh), (24, 19, 16, 250)); frame(surf, (mx, my, mw, mh)); surf.blit(self.res.f_title.render(self.i18n.t('search.title'), True, C_GOLD), (mx + 44, my + 18)); R = self.scene_r; self._layout(state, pt)
        self.btn_close = CloseSeal((mx + mw - 66, my + 20, 36, 36), self.res.f_sub, (34, 26, 22), (175, 145, 95)); self.btn_close.draw(surf, mpos)
        self._big(state); img = self.big[2]; surf.set_clip(R); surf.blit(img, R.topleft); dark = self.run.rule == 'dark'; inside = R.collidepoint(mpos) and not self.card
        if dark: draw_dark(surf, R, mpos if inside else None, self.run.light(), now)
        self.puffs = [p for p in self.puffs if now - p[1] < 900]
        for (px, py), t0 in self.puffs:
            k = (now - t0) / 900.0
            for i in range(9): a = i * 0.7 + 0.3; d = 10 + 44 * k * (0.6 + 0.4 * math.sin(i * 2.1)); c = int(150 * (1 - k)); pygame.draw.circle(surf, (c + 40, c + 30, c + 16), (int(px + d * math.cos(a)), int(py + d * math.sin(a) - 16 * k)), max(1, int(5 * (1 - k))))
        surf.set_clip(None); frame(surf, R.inflate(10, 10), 34); self._side(surf, state, pt, mx + 790, my + 76, mw - 822, mh - 108, now)
        if inside: self._lens(surf, state, mpos, now, 1.0 if not dark else 0.35 + 0.65 * min(1.0, self.run.light() * 3))
        if self.card: self.card.draw(surf, mpos)

    def _side(self, surf, state, pt, x, y, w, h, now):
        draw_panel(surf, (x, y, w, h), (16, 13, 12, 236)); f = self.res; yy = y + 14
        s = f.f_sub.render(HOW[self.run.rule][0 if pt else 1], True, C_GOLD); surf.blit(s, s.get_rect(midtop=(x + w // 2, yy))); yy += 30; rule(surf, x + w // 2, yy, w - 70); yy += 10
        for l in wrap_text(self.run.p['pt' if pt else 'en'], f.f_italic, w - 40): surf.blit(f.f_italic.render(l, True, C_TEXT), (x + 20, yy)); yy += 23
        yy = draw_rule(surf, f, self.run, x + 20, yy + 10, w - 40, pt, now); yy += 8
        if self.real:
            sp = self.spots[0]; d = ('esquerda' if pt else 'left') if sp[3].centerx < self.scene_r.centerx else ('direita' if pt else 'right'); wh = f'{sp[2].lower()}, {sp[4]}' if sp[0] in ('ITEM', 'AXE_HIDE') else sp[2].lower()
            for l in wrap_text(f'Intuição: algo à {d} ({wh}).' if pt else f'Intuition: something to the {d} ({wh}).', f.f_ui_sm, w - 40)[:4]: surf.blit(f.f_ui_sm.render(l, True, (222, 202, 152)), (x + 20, yy)); yy += 20
        else:
            for l in wrap_text(self.i18n.t('search.empty'), f.f_ui_sm, w - 40): surf.blit(f.f_ui_sm.render(l, True, C_MUTED), (x + 20, yy)); yy += 20
        if self.say and now - self.say[1] < 2600: surf.blit(f.f_italic.render(DUST['pt' if pt else 'en'][self.say[0]], True, C_SUSP), (x + 20, yy + 6))
        yy = y + h - 74; rule(surf, x + w // 2, yy, w - 70); a = f"Vestígios aqui: {self.real}" if pt else f"Traces here: {self.real}"; b = f"Coleção: {len(state.searched_clues)}/{total_clues_count()}" if pt else f"Collection: {len(state.searched_clues)}/{total_clues_count()}"
        surf.blit(f.f_ui.render(a, True, C_GOLD if self.real else C_MUTED), (x + 20, yy + 12)); surf.blit(f.f_ui_sm.render(b, True, (145, 210, 155)), (x + 20, yy + 38))

    def _lens(self, surf, state, mpos, now, lit, r=62, z=1.8):
        """Lupa de verdade: amplia a pintura; o aro esquenta perto de um achado e fecha um anel enquanto voce vasculha."""
        ht = self.heat(mpos); sh = 2 if self.hold else 0; mp = (mpos[0] + int(sh * math.sin(now / 21)), mpos[1] + int(sh * math.cos(now / 17))); cx, cy = int((mp[0] - self.scene_r.x) * z), int((mp[1] - self.scene_r.y) * z)
        g = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA); g.blit(self._big(state), (0, 0), (cx - r, cy - r, r * 2, r * 2)); m = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA); l = int(255 * lit); pygame.draw.circle(m, (l, l, l, 255), (r, r), r); g.blit(m, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
        pygame.draw.line(surf, (58, 40, 24), (mp[0] + 44, mp[1] + 44), (mp[0] + 84, mp[1] + 84), 11); surf.blit(g, (mp[0] - r, mp[1] - r)); p = ht * (0.75 + 0.25 * math.sin(now / 140)); col = tuple(int(a + (b - a) * p) for a, b in zip((150, 118, 66), (255, 214, 120)))
        pygame.draw.circle(surf, (60, 46, 26), mp, r + 3, 5); pygame.draw.circle(surf, col, mp, r + 1, 2 + int(2 * p))
        if self.hold: k = min(1.0, (now - self.hold[1]) / self.run.p['hold']); pygame.draw.arc(surf, (255, 232, 170), (mp[0] - r - 11, mp[1] - r - 11, 2 * r + 22, 2 * r + 22), math.pi / 2 - 2 * math.pi * k, math.pi / 2, 5)
