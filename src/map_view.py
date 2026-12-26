import pygame
from game_state import SCENES, CHARS_DIR, match_asset, loc_label, npc_label
from ornament import frame
from travel import loc_xy, travel_cost, path, dashed, duration, ease, carriage, same_house, place_labels, compass, INK
from ui_widgets import C_GOLD, C_TEXT, C_MUTED, Button, wrap_text, draw_panel
from profile_view import CloseSeal
from skills import level
import story

CROP = (450, 464, 1500, 1048)  # regiao do romance na gravura, na mesma proporcao do quadro
TURNS = (('manhã', 'morning'), ('tarde', 'afternoon'), ('entardecer', 'evening'), ('noite', 'night'))
CUR, OPEN, SHUT, GOAL = C_GOLD, (150, 40, 34), (112, 98, 78), (236, 196, 92)


def known_npcs_at(state, lname):
    t = state.turns[state.turn_idx]; met = set(getattr(state, 'met_npcs', [])); rels = getattr(state, 'relations', {})
    out = []
    for n, d in state.chars.items():
        if n == 'Rodion Raskolnikov' or n not in met or n in state.departed_npcs: continue
        if state.day < d.get('min_day', 1) or d.get('schedule', {}).get(t) != lname: continue
        if any(k in n for k in ('Porfiry', 'Svidrigailov')) and rels.get(n, {}).get('fam', 15) < 25 and lname not in state.known_locs: continue
        out.append(n)
    return out

def draw_avatar_badge(surf, res, npc, cx, cy, r=12):
    folder = match_asset(CHARS_DIR, npc, 'razumikhin')
    spr = res.image(f'personagens/{folder}/{folder}_neutro.png', (r*2+4, r*2+4), True) or res.image(f'personagens/{folder}/{folder}_corpo.png', (r*2+4, r*2+4), True)
    pygame.draw.circle(surf, (24, 20, 15), (cx, cy), r + 2); pygame.draw.circle(surf, C_GOLD, (cx, cy), r + 2, 1)
    if spr:
        av = pygame.Surface((r*2, r*2), pygame.SRCALPHA); pygame.draw.circle(av, (255,255,255,255), (r, r), r)
        sub = pygame.Surface((r*2, r*2), pygame.SRCALPHA); sub.blit(spr, (sub.get_width()//2 - spr.get_width()//2, -2))
        av.blit(sub, (0, 0), special_flags=pygame.BLEND_RGBA_MIN); surf.blit(av, (cx - r, cy - r))

class MapView:
    def __init__(self, res, i18n):
        self.res, self.i18n, self.btn_close, self.btn_go, self.pins, self.sel_loc, self.sel_cost = res, i18n, None, None, list(), None, 0; self.map_img = self.trip = None
    def depart(self, src): a, b = loc_xy(src), loc_xy(self.sel_loc); self.trip = (pygame.time.get_ticks(), duration(a, b))
    def arrived(self):
        if not self.trip or pygame.time.get_ticks() - self.trip[0] < self.trip[1]: return False
        self.trip = None; return True
    def plate(self, size):
        """Recorte do mapa na mesma proporcao do quadro, sem esticar a gravura."""
        if self.map_img is None: sheet = pygame.image.load(str(self.res.path('cenarios/mapa_sao_petersburgo.png'))).convert(); self.map_img = pygame.transform.smoothscale(sheet.subsurface(CROP), size); self.rose = compass(sheet, 116)
        return self.map_img
    def draw(self, surf, state, mpos):
        w, h = surf.get_size(); s = pygame.Surface((w, h), pygame.SRCALPHA); s.fill((10,9,8,228)); surf.blit(s, (0,0)); now = pygame.time.get_ticks()
        mx, my, mw, mh = 60, 72, w - 120, h - 102; draw_panel(surf, (mx,my,mw,mh), (22,19,16,252))
        frame(surf, (mx,my,mw,mh)); pt = (state.lang == 'pt')
        surf.blit(self.res.f_title.render(self.i18n.t('map.title'), True, C_GOLD), (mx+32, my+20))
        self.btn_close = CloseSeal((mx+mw-58, my+18, 36, 36), self.res.f_sub, (34,26,22), (175,145,95)); self.btn_close.draw(surf, mpos)
        R = pygame.Rect(mx+32, my+76, 730, mh-108); surf.blit(self.plate(R.size), R.topleft); pygame.draw.rect(surf, (135, 110, 58), R, 2, border_radius=8)
        beat = story.current(state); goals = [l for l, _ in story.places(state, beat)] if beat else []; extra = [l for l in state.locs if any(story.matches(b['loc'], l) for b in story.sides(state))]; exits = state.locs[state.location].get('exits', {})
        if self.sel_loc not in state.locs: self.sel_loc = next((l for l in goals if l != state.location), state.location)
        at = lambda l: (R.x + loc_xy(l)[0], R.y + loc_xy(l)[1]); can = story.reachable(state, self.sel_loc); go = self.sel_loc != state.location and can
        if go:
            pts = path(at(state.location), at(self.sel_loc)); dashed(surf, pts, (246, 232, 200), 5); dashed(surf, pts, INK, 3)
        self.pins = []; labels = []; blocked = [pygame.Rect(R.right - 132, R.bottom - 132, 132, 132)]
        for l in state.locs:
            p = at(l); r = pygame.Rect(p[0] - 11, p[1] - 11, 22, 22); hov = r.collidepoint(mpos); cur, ok, sel = l == state.location, story.reachable(state, l), l == self.sel_loc
            seen = ok or l in state.known_locs
            if l in extra: pygame.draw.circle(surf, (206, 190, 156), p, 15, 2)
            self._pin(surf, p, CUR if cur else OPEN if ok else SHUT, 11 if hov or sel else 9, ok, l in goals and not cur, now); blocked.append(r.inflate(2, 2))
            for i, n in enumerate(known_npcs_at(state, l)[:2]): c = (p[0] + 23 + i * 24, p[1] - 14) if 'Garret' not in l else (p[0] - 23 - i * 24, p[1] - 12); draw_avatar_badge(surf, self.res, n, *c, 11); blocked.append(pygame.Rect(c[0] - 13, c[1] - 13, 26, 26))
            if ok or hov or sel: labels.append((l, p, loc_label(l, pt) if seen else self.i18n.t('map.unknown'), CUR if cur else C_TEXT if ok else C_MUTED, hov or sel))
            self.pins.append((l, r))
        labels.sort(key=lambda x: not x[4]); f = self.res.f_ui_sm; put = place_labels([(l, p, f.size(t)[0] + 12, f.get_height() + 2) for l, p, t, _, _ in labels], blocked, R.inflate(-8, -8))
        for l, p, txt, col, top in labels:
            q = put[l]; bg = pygame.Surface(q.size, pygame.SRCALPHA); bg.fill((20, 15, 11, 236 if top else 190)); surf.blit(bg, q); surf.blit(f.render(txt, True, col), (q.x + 6, q.y + 1))
        surf.blit(self.rose, (R.right - 126, R.bottom - 126))
        if self.trip and go and not same_house(state.location, self.sel_loc):
            k = ease(min(1.0, (now - self.trip[0]) / self.trip[1])); x, y = pts[int(k * (len(pts) - 1))]; carriage(surf, x, y, at(self.sel_loc)[0] < at(state.location)[0], now)
        self._side(surf, state, mpos, pygame.Rect(mx + 784, my + 76, mw - 816, mh - 108), pt, exits, go, can, goals)

    def _pin(self, surf, p, col, r, ok, goal, now):
        """Alfinete de lacre: aberto em vermelho, atual em dourado, fechado em cinza; o destino do dia pulsa."""
        if goal: k = (now % 1400) / 1400; pygame.draw.circle(surf, GOAL, p, int(r + 4 + 12 * k), max(1, int(4 * (1 - k))))
        pygame.draw.circle(surf, (28, 18, 12), (p[0] + 1, p[1] + 2), r + 1); pygame.draw.circle(surf, col, p, r); pygame.draw.circle(surf, tuple(min(255, c + 50) for c in col), p, r, 1)
        pygame.draw.circle(surf, tuple(int(c * 0.7) for c in col), p, r - 4, 1)
        if ok: pygame.draw.circle(surf, tuple(min(255, c + 90) for c in col), (p[0] - r // 3, p[1] - r // 3), 2)

    def _side(self, surf, state, mpos, q, pt, exits, go, can, goals):
        f = self.res; draw_panel(surf, q, (15, 14, 13, 242)); pygame.draw.rect(surf, (82, 68, 44), q, 1, border_radius=8); sel = self.sel_loc; seen = can or sel in state.known_locs
        img = f.image(f"cenarios/{match_asset(SCENES, sel, 'bg_garret.png')}", (q.w - 28, 170)) if seen else None
        if img: surf.blit(img, (q.x + 14, q.y + 12)); pygame.draw.rect(surf, (105, 86, 48), (q.x + 14, q.y + 12, q.w - 28, 170), 1)
        surf.blit(f.f_title.render(loc_label(sel, pt) if seen else self.i18n.t('map.unknown'), True, C_GOLD), (q.x + 16, q.y + 186)); y = q.y + 224; here = known_npcs_at(state, sel)
        xs = [b[state.lang][0] for b in story.sides(state) if story.matches(b['loc'], sel)]
        if xs: surf.blit(f.f_ui_sm.render(('Paralela: ' if pt else 'Side: ') + xs[0], True, (206, 190, 156)), (q.x + 16, y)); y += 24
        if sel in goals: surf.blit(f.f_ui_sm.render(self.i18n.t('map.goal'), True, GOAL), (q.x + 16, y)); y += 24
        for l in wrap_text(story.place_text(state, sel, 'map') if seen else '', f.f_italic, q.w - 32)[:6 if here else 8]: surf.blit(f.f_italic.render(l, True, C_TEXT), (q.x + 16, y)); y += 22
        if here: surf.blit(f.f_ui_sm.render('Presentes agora:' if pt else 'Present now:', True, C_GOLD), (q.x + 16, y + 4)); y += 26
        for n in here[:2]: draw_avatar_badge(surf, f, n, q.x + 28, y + 11, 11); surf.blit(f.f_sub.render(npc_label(n, pt), True, C_TEXT), (q.x + 46, y + 2)); y += 26
        self.btn_go = None; self.sel_cost = c = travel_cost(state.location, sel, exits, level(state, 'Streetwise'))
        if go:
            late = state.turn_idx + c > 3; i = 0 if pt else 1; per = f"{c} {('períodos' if c > 1 else 'período') if pt else ('periods' if c > 1 else 'period')}"
            txt = self.i18n.t('map.same') if not c else (f'{per}. Você chega só amanhã.' if pt else f'{per}. You arrive tomorrow.') if late else f"{per}. {'Chegada' if pt else 'Arrival'}: {TURNS[state.turn_idx + c][i]}."
            surf.blit(f.f_ui_sm.render(txt, True, (224, 140, 110) if late else C_MUTED), (q.x + 16, q.bottom - 82))
            self.btn_go = Button((q.x + 16, q.bottom - 56, q.w - 32, 42), self.i18n.t('map.travel'), f.f_ui_sm, fg=C_GOLD, align='center')
            if not self.trip: self.btn_go.draw(surf, mpos)
        else: surf.blit(f.f_ui_sm.render(self.i18n.t('map.here' if sel == state.location else 'map.closed'), True, C_MUTED), (q.x + 16, q.bottom - 44))
