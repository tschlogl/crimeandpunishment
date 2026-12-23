import math, pygame
from game_state import SCENES, ITEMS_IMG, match_asset
from ui_widgets import C_GOLD, C_TEXT, C_MUTED, Button, wrap_text, draw_panel
from profile_view import CloseSeal

SPOTS = {'AXE_HIDE': (0.76, 0.73), 'newspaper': (0.21, 0.56), 'coin': (0.48, 0.68), 'bottle': (0.31, 0.62), 'letter': (0.26, 0.54), 'rag': (0.82, 0.78), 'Cross': (0.58, 0.48), 'Testament': (0.36, 0.58)}

def spot_pos(key, idx, rect):
    for k, (rx, ry) in SPOTS.items():
        if k in key: return (int(rect.x + rect.w * rx), int(rect.y + rect.h * ry))
    pts = [(0.28, 0.62), (0.65, 0.58), (0.45, 0.74), (0.74, 0.46)]
    rx, ry = pts[idx % len(pts)]
    return (int(rect.x + rect.w * rx), int(rect.y + rect.h * ry))

class SearchView:
    def __init__(self, res, i18n):
        self.res, self.i18n, self.btn_close, self.btn_hint, self.spots, self.hint_until, self.scene_r = res, i18n, None, None, list(), 0, pygame.Rect(0,0,1,1)
    def draw(self, surf, state, mpos):
        w, h = surf.get_size(); s = pygame.Surface((w, h), pygame.SRCALPHA); s.fill((10,9,8,228)); surf.blit(s, (0,0))
        mx, my, mw, mh = 60, 72, w - 120, h - 102; draw_panel(surf, (mx,my,mw,mh), (20,17,15,248))
        pygame.draw.rect(surf, C_GOLD, (mx,my,mw,mh), 1, border_radius=10); pt = (state.lang == 'pt')
        surf.blit(self.res.f_title.render(self.i18n.t('search.title'), True, C_GOLD), (mx+32, my+20))
        self.btn_close = CloseSeal((mx+mw-58, my+18, 36, 36), self.res.f_sub, (34,26,22), (175,145,95)); self.btn_close.draw(surf, mpos)
        self.scene_r = pygame.Rect(mx+32, my+76, 730, mh-108)
        sc_img = self.res.image(f"cenarios/{match_asset(SCENES, state.location, 'bg_garret.png')}", (self.scene_r.w, self.scene_r.h))
        if sc_img: surf.blit(sc_img, self.scene_r.topleft)
        pygame.draw.rect(surf, (115, 94, 52), self.scene_r, 2, border_radius=8)
        entries = [(i['name'], i['name'], i.get('description','')) for i in state.available_items()]
        if 'Garret' in state.location and 'axe' not in ' '.join(state.inventory).lower() and 'axe' not in ' '.join(state.collected_items):
            axe_k = [x for x in state.items if 'axe' in x][0]
            entries.append(('AXE_HIDE', self.i18n.t('modal.search_sofa'), state.items.get(axe_k,dict()).get('description','')))
        self.spots = list(); min_dist = 999
        for idx, (key, lbl, desc) in enumerate(entries):
            px, py = spot_pos(key, idx, self.scene_r); hit = pygame.Rect(px - 28, py - 28, 56, 56)
            self.spots.append((key, lbl, hit)); d = math.hypot(mpos[0] - px, mpos[1] - py); min_dist = min(min_dist, d)
            if pygame.time.get_ticks() < self.hint_until or d < 52:
                pulse = int(6 * math.sin(pygame.time.get_ticks() / 180.0))
                glow = pygame.Surface((64, 64), pygame.SRCALPHA)
                pygame.draw.circle(glow, (235, 195, 95, 95 if d < 52 else 65), (32, 32), 22 + pulse)
                surf.blit(glow, (px - 32, py - 32))
        ix, iw = mx + 784, mw - 816; draw_panel(surf, (ix, my+76, iw, mh-108), (15, 14, 13, 242)); pygame.draw.rect(surf, (82, 68, 44), (ix, my+76, iw, mh-108), 1, border_radius=8)
        surf.blit(self.res.f_sub.render('PISTAS NO AMBIENTE' if pt else 'CLUES IN THE ROOM', True, C_GOLD), (ix + 18, my + 92))
        yk = my + 132; self.btn_hint = None
        if not entries:
            surf.blit(self.res.f_italic.render(self.i18n.t('search.empty'), True, C_MUTED), (ix + 18, yk))
        else:
            for key, lbl, _ in entries:
                clue = ('Algo frio escondido sob o sofa gasto...' if key == 'AXE_HIDE' else f'Procure por: {lbl}') if pt else ('Something cold hidden under the worn sofa...' if key == 'AXE_HIDE' else f'Look around for: {lbl}')
                for l in wrap_text('- ' + clue, self.res.f_italic, iw - 36)[:2]: surf.blit(self.res.f_italic.render(l, True, C_TEXT), (ix + 18, yk)); yk += 24
                yk += 8
            guide = 'Mova a lupa pela cena e clique onde o anel brilhar em dourado.' if pt else 'Move the lens across the scene and click when the ring glows gold.'
            yt = my + mh - 154
            for l in wrap_text(guide, self.res.f_ui_sm, iw - 36)[:3]: surf.blit(self.res.f_ui_sm.render(l, True, C_MUTED), (ix + 18, yt)); yt += 19
            self.btn_hint = Button((ix + 18, my + mh - 88, iw - 36, 40), 'CONCENTRAR OLHAR (DICA)' if pt else 'FOCUS GAZE (HINT)', self.res.f_ui_sm, fg=C_GOLD, align='center')
            self.btn_hint.draw(surf, mpos)
        if self.scene_r.collidepoint(mpos):
            col = C_GOLD if min_dist < 56 else ((215, 145, 70) if min_dist < 130 else (155, 150, 140))
            pygame.draw.circle(surf, col, mpos, 22 if min_dist < 56 else 18, 2)
            pygame.draw.line(surf, col, (mpos[0] + 13, mpos[1] + 13), (mpos[0] + 24, mpos[1] + 24), 3)
