import pygame
from game_state import SCENES, match_asset
from ui_widgets import C_GOLD, C_TEXT, C_MUTED, wrap_text, draw_panel
from profile_view import CloseSeal
from inventory_view import item_label
from search_clues import get_scene_clues, total_clues_count

SPOTS = {'AXE_HIDE': (0.76, 0.73), 'newspaper': (0.21, 0.56), 'coin': (0.48, 0.68), 'bottle': (0.31, 0.62), 'letter': (0.26, 0.54), 'rag': (0.82, 0.78), 'Cross': (0.58, 0.48), 'Testament': (0.36, 0.58)}

def spot_pos(key, idx, rect, rel=None):
    if rel: return (int(rect.x + rect.w * rel[0]), int(rect.y + rect.h * rel[1]))
    for k, (rx, ry) in SPOTS.items():
        if k in key: return (int(rect.x + rect.w * rx), int(rect.y + rect.h * ry))
    pts = [(0.28, 0.62), (0.65, 0.58), (0.45, 0.74), (0.74, 0.46)]
    rx, ry = pts[idx % len(pts)]
    return (int(rect.x + rect.w * rx), int(rect.y + rect.h * ry))

class SearchView:
    def __init__(self, res, i18n):
        self.res, self.i18n, self.btn_close, self.spots, self.scene_r = res, i18n, None, list(), pygame.Rect(0,0,1,1); self.open_ts, self.last_loc = 0, ""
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
        entries = [('ITEM', i['name'], item_label(i['name'], pt), None, '') for i in state.available_items()]
        if 'Garret' in state.location and 'axe' not in ' '.join(state.inventory).lower() and 'axe' not in ' '.join(state.collected_items):
            entries.append(('AXE_HIDE', 'AXE_HIDE', 'Machado sob o sofa' if pt else 'Axe under sofa', None, ''))
        all_clues = get_scene_clues(state.location)
        for cid, kind, rel, t_pt, t_en, d_pt, d_en, stat, val in all_clues:
            if cid not in done: entries.append((kind, cid, t_pt if pt else t_en, rel, (d_pt if pt else d_en, stat, val)))
        self.spots = list()
        for idx, (kind, key, lbl, rel, extra) in enumerate(entries):
            px, py = spot_pos(key, idx, self.scene_r, rel)
            self.spots.append((kind, key, lbl, pygame.Rect(px - 28, py - 28, 56, 56), extra))
        ix, iw = mx + 784, mw - 816; draw_panel(surf, (ix, my+76, iw, mh-108), (15, 14, 13, 242)); pygame.draw.rect(surf, (82, 68, 44), (ix, my+76, iw, mh-108), 1, border_radius=8)
        surf.blit(self.res.f_sub.render('INVESTIGACAO OCULTA' if pt else 'BLIND INVESTIGATION', True, C_GOLD), (ix + 18, my + 92))
        prog = f"Colecao: {len(done)}/{total_clues_count()}" if pt else f"Collection: {len(done)}/{total_clues_count()}"; surf.blit(self.res.f_ui_sm.render(prog, True, (145,210,155)), (ix+18, my+122))
        rem_txt = (f"Vestigios ocultos aqui: {len(entries)}" if pt else f"Hidden traces here: {len(entries)}") if entries else self.i18n.t('search.empty')
        surf.blit(self.res.f_ui_sm.render(rem_txt, True, C_GOLD if entries else C_MUTED), (ix + 18, my + 146))
        inst = 'Dica: observe pontos suspeitos. Achar antes de 15s da +1 R e -2% Paranoia!' if pt else 'Tip: inspect suspicious spots. Finding within 15s grants +1 R & -2% Paranoia!'
        bl = self.bonus_left(); yk = my + 170
        if entries and bl > 0:
            bt = f"Bonus Rapidez: {bl:.1f}s (+1 R)" if pt else f"Speed Bonus: {bl:.1f}s (+1 R)"
            surf.blit(self.res.f_ui_sm.render(bt, True, (245, 205, 105)), (ix + 18, yk)); yk += 22
        if self.spots:
            sd = ("esquerda" if self.spots[0][3].x < self.scene_r.centerx else "direita") if pt else ("left" if self.spots[0][3].x < self.scene_r.centerx else "right")
            ht = f"Intuicao: vestigio a {sd} ({self.spots[0][2].lower()})." if pt else f"Intuition: trace to the {sd} ({self.spots[0][2].lower()})."
            for l in wrap_text(ht, self.res.f_ui_sm, iw - 36)[:2]: surf.blit(self.res.f_ui_sm.render(l, True, (215, 195, 145)), (ix + 18, yk)); yk += 20
        yk += 4
        for l in wrap_text(inst, self.res.f_italic, iw - 36)[:4]: surf.blit(self.res.f_italic.render(l, True, C_TEXT), (ix + 18, yk)); yk += 22
        found_lbls = [t_pt if pt else t_en for cid, _, _, t_pt, t_en, _, _, _, _ in all_clues if cid in done]
        if found_lbls:
            yk += 12; surf.blit(self.res.f_ui_sm.render('JA EXAMINADO AQUI:' if pt else 'EXAMINED HERE:', True, C_GOLD), (ix + 18, yk)); yk += 22
            for fl in found_lbls[:5]:
                for l in wrap_text('v ' + fl, self.res.f_ui_sm, iw - 36)[:2]: surf.blit(self.res.f_ui_sm.render(l, True, (130, 200, 140)), (ix + 18, yk)); yk += 20
        if self.scene_r.collidepoint(mpos):
            pygame.draw.circle(surf, (195, 175, 130), mpos, 20, 2)
            pygame.draw.line(surf, (195, 175, 130), (mpos[0] + 14, mpos[1] + 14), (mpos[0] + 25, mpos[1] + 25), 3)