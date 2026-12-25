import pygame
from game_state import SCENES, match_asset
from ui_widgets import C_GOLD, C_TEXT, C_MUTED, wrap_text, draw_panel
from profile_view import CloseSeal
from inventory_view import item_label
from search_clues import get_scene_clues, total_clues_count, item_spot

class SearchView:
    def __init__(self, res, i18n):
        self.res, self.i18n, self.btn_close, self.spots, self.scene_r = res, i18n, None, list(), pygame.Rect(0,0,1,1); self.open_ts, self.last_loc, self.ping, self.big = 0, "", None, None
    def bonus_left(self): return max(0.0, 15.0 - (pygame.time.get_ticks() - self.open_ts) / 1000.0)
    def draw(self, surf, state, mpos):
        if state.location != self.last_loc or not self.open_ts: self.last_loc, self.open_ts = state.location, pygame.time.get_ticks()
        w, h = surf.get_size(); s = pygame.Surface((w, h), pygame.SRCALPHA); s.fill((10,9,8,228)); surf.blit(s, (0,0))
        mx, my, mw, mh = 60, 72, w - 120, h - 102; draw_panel(surf, (mx,my,mw,mh), (20,17,15,248))
        pygame.draw.rect(surf, C_GOLD, (mx,my,mw,mh), 1, border_radius=10); pt = (state.lang == 'pt')
        surf.blit(self.res.f_title.render(self.i18n.t('search.title'), True, C_GOLD), (mx+32, my+20))
        self.btn_close = CloseSeal((mx+mw-58, my+18, 36, 36), self.res.f_sub, (34,26,22), (175,145,95)); self.btn_close.draw(surf, mpos)
        self.scene_r = pygame.Rect(mx+32, my+76, 730, mh-108)
        sc_img = self.res.image(f"cenarios/{match_asset(SCENES, state.location, 'bg_garret.png')}", (self.scene_r.w, self.scene_r.h))
        if sc_img: surf.blit(sc_img, self.scene_r.topleft)
        pygame.draw.rect(surf, (115, 94, 52), self.scene_r, 2, border_radius=8)
        done = set(getattr(state, 'searched_clues', list()))
        def spot(n, i): x, y, h_pt, h_en = item_spot(state.location, n, i); return [x, y], (h_pt if pt else h_en)
        entries = [('ITEM', i['name'], item_label(i['name'], pt), *spot(i['name'], n)) for n, i in enumerate(state.available_items())]
        if 'Garret' in state.location and 'axe' not in ' '.join(state.inventory).lower() and 'axe' not in ' '.join(state.collected_items):
            entries.append(('AXE_HIDE', 'AXE_HIDE', 'Algo pesado' if pt else 'Something heavy', *spot('AXE_HIDE', 0)))
        all_clues = get_scene_clues(state.location)
        for c in all_clues:
            if c['id'] not in done: entries.append((c['kind'], c['id'], c['pt' if pt else 'en'], c['pos'], (c['d_pt' if pt else 'd_en'], c['stat'], c['val'])))
        self.spots = list()
        for idx, (kind, key, lbl, rel, extra) in enumerate(entries):
            px, py = int(self.scene_r.x + self.scene_r.w * rel[0]), int(self.scene_r.y + self.scene_r.h * rel[1])
            self.spots.append((kind, key, lbl, pygame.Rect(px - 34, py - 34, 68, 68), extra))
        ix, iw = mx + 784, mw - 816; draw_panel(surf, (ix, my+76, iw, mh-108), (15, 14, 13, 242)); pygame.draw.rect(surf, (82, 68, 44), (ix, my+76, iw, mh-108), 1, border_radius=8)
        surf.blit(self.res.f_sub.render('INVESTIGAÇÃO OCULTA' if pt else 'BLIND INVESTIGATION', True, C_GOLD), (ix + 18, my + 92))
        prog = f"Coleção: {len(done)}/{total_clues_count()}" if pt else f"Collection: {len(done)}/{total_clues_count()}"; surf.blit(self.res.f_ui_sm.render(prog, True, (145,210,155)), (ix+18, my+122))
        rem_txt = (f"Vestígios ocultos aqui: {len(entries)}" if pt else f"Hidden traces here: {len(entries)}") if entries else self.i18n.t('search.empty')
        surf.blit(self.res.f_ui_sm.render(rem_txt, True, C_GOLD if entries else C_MUTED), (ix + 18, my + 146))
        inst = 'Dica: observe pontos suspeitos. Achar antes de 15s dá +1 R e -2% Paranoia!' if pt else 'Tip: inspect suspicious spots. Finding within 15s grants +1 R & -2% Paranoia!'
        bl = self.bonus_left(); yk = my + 170
        if entries and bl > 0:
            bt = f"Bônus Rapidez: {bl:.1f}s (+1 R)" if pt else f"Speed Bonus: {bl:.1f}s (+1 R)"
            surf.blit(self.res.f_ui_sm.render(bt, True, (245, 205, 105)), (ix + 18, yk)); yk += 22
        if self.spots:
            f = self.spots[0]; sd = ("esquerda" if self.spots[0][3].x < self.scene_r.centerx else "direita") if pt else ("left" if self.spots[0][3].x < self.scene_r.centerx else "right")
            where = f'{f[2].lower()}, {f[4]}' if f[0] in ('ITEM', 'AXE_HIDE') else f[2].lower()
            ht = f"Intuição: algo à {sd} ({where})." if pt else f"Intuition: something to the {sd} ({where})."
            for l in wrap_text(ht, self.res.f_ui_sm, iw - 36)[:3]: surf.blit(self.res.f_ui_sm.render(l, True, (215, 195, 145)), (ix + 18, yk)); yk += 20
        yk += 4
        for l in wrap_text(inst, self.res.f_italic, iw - 36)[:4]: surf.blit(self.res.f_italic.render(l, True, C_TEXT), (ix + 18, yk)); yk += 22
        found_lbls = [c['pt' if pt else 'en'] for c in all_clues if c['id'] in done]
        if found_lbls:
            yk += 12; surf.blit(self.res.f_ui_sm.render('JÁ EXAMINADO AQUI:' if pt else 'EXAMINED HERE:', True, C_GOLD), (ix + 18, yk)); yk += 22
            for fl in found_lbls[:5]:
                for l in wrap_text('- ' + fl, self.res.f_ui_sm, iw - 36)[:2]: surf.blit(self.res.f_ui_sm.render(l, True, (130, 200, 140)), (ix + 18, yk)); yk += 20
        if self.scene_r.collidepoint(mpos):
            self._lens(surf, state, mpos)
        if self.ping and pygame.time.get_ticks() - self.ping[1] < 450:
            k = (pygame.time.get_ticks() - self.ping[1]) / 450.0; pygame.draw.circle(surf, (225, 200, 140), self.ping[0], int(12 + 46 * k), max(1, int(4 * (1 - k))))
    def _lens(self, surf, state, mpos, r=62, z=1.8):
        """Lupa de verdade: amplia o trecho da pintura sob o cursor."""
        f = match_asset(SCENES, state.location, 'bg_garret.png'); sw, sh = int(self.scene_r.w * z), int(self.scene_r.h * z)
        if not self.big or self.big[0] != f: self.big = (f, pygame.transform.smoothscale(pygame.image.load(str(self.res.path('cenarios/' + f))).convert(), (sw, sh)))
        cx, cy = int((mpos[0] - self.scene_r.x) * z), int((mpos[1] - self.scene_r.y) * z); g = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
        g.blit(self.big[1], (0, 0), (cx - r, cy - r, r * 2, r * 2)); m = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA); pygame.draw.circle(m, (255, 255, 255, 255), (r, r), r); g.blit(m, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
        pygame.draw.line(surf, (58, 40, 24), (mpos[0] + 44, mpos[1] + 44), (mpos[0] + 84, mpos[1] + 84), 11); surf.blit(g, (mpos[0] - r, mpos[1] - r))
        pygame.draw.circle(surf, (60, 46, 26), mpos, r + 3, 5); pygame.draw.circle(surf, (205, 172, 100), mpos, r + 1, 2)