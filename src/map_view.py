import math, pygame
from game_state import SCENES, CHARS_DIR, match_asset, loc_label, npc_label
from ornament import frame
from ui_widgets import C_GOLD, C_TEXT, C_MUTED, Button, wrap_text, draw_panel
from profile_view import CloseSeal

# posicao dentro do quadro do mapa (730x510), sobre ruas e canais da gravura
COORDS = {'Stairwell':(250,306),'Garret':(224,262),'Courtyard':(334,316),'Haymarket':(388,258),'Tavern':(440,322),'Bridge':(291,186),'Apartment Building':(170,366),'Pawnbroker':(100,334),'Sonya':(104,196),'Katerina':(152,150),'Porfiry':(566,150),'Police Station':(484,196),'Pulcheria':(560,284),'Lodging':(78,274)}
CROP = (450, 464, 1500, 1048)

def loc_xy(name):
    for k, xy in COORDS.items():
        if k in name: return xy
    return (388, 258)

def travel_cost(src, dst, exits):
    if src == dst: return 0
    if dst in exits: return 0
    x1, y1 = loc_xy(src); x2, y2 = loc_xy(dst)
    return 1 if math.hypot(x2 - x1, y2 - y1) < 260 else 2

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
        self.res, self.i18n, self.btn_close, self.btn_go, self.pins, self.sel_loc, self.sel_cost = res, i18n, None, None, list(), None, 0; self.pinned = self.map_img = None
    def plate(self, size):
        """Recorte do mapa na mesma proporcao do quadro, sem esticar a gravura."""
        if self.map_img is None: self.map_img = pygame.transform.smoothscale(pygame.image.load(str(self.res.path('cenarios/mapa_sao_petersburgo.png'))).convert().subsurface(CROP), size)
        return self.map_img
    def draw(self, surf, state, mpos):
        w, h = surf.get_size(); s = pygame.Surface((w, h), pygame.SRCALPHA); s.fill((10,9,8,228)); surf.blit(s, (0,0))
        mx, my, mw, mh = 60, 72, w - 120, h - 102; draw_panel(surf, (mx,my,mw,mh), (22,19,16,252))
        frame(surf, (mx,my,mw,mh)); pt = (state.lang == 'pt')
        surf.blit(self.res.f_title.render(self.i18n.t('map.title'), True, C_GOLD), (mx+32, my+20))
        self.btn_close = CloseSeal((mx+mw-58, my+18, 36, 36), self.res.f_sub, (34,26,22), (175,145,95)); self.btn_close.draw(surf, mpos)
        map_r = pygame.Rect(mx+32, my+76, 730, mh-108); bg = self.plate(map_r.size); mx0, my0 = map_r.topleft
        if bg: surf.blit(bg, map_r.topleft)
        else: pygame.draw.rect(surf, (214, 198, 166), map_r, border_radius=8)
        pygame.draw.rect(surf, (135, 110, 58), map_r, 2, border_radius=8)
        exits = state.locs[state.location].get('exits', dict()); known = getattr(state, 'known_locs', {state.location}) | set(exits.keys())
        if self.sel_loc not in state.locs: self.sel_loc = next(iter(exits), state.location)
        cx, cy = loc_xy(state.location); cx += mx0; cy += my0
        for dest in exits:
            dx, dy = loc_xy(dest); pygame.draw.line(surf, (148, 36, 30), (cx, cy), (mx0+dx, my0+dy), 2)
        if self.sel_loc != state.location and self.sel_loc not in exits and self.sel_loc in known:
            dx, dy = loc_xy(self.sel_loc); pygame.draw.line(surf, (195, 145, 52), (cx, cy), (mx0+dx, my0+dy), 3)
        self.pins = list()
        for lname in state.locs:
            px, py = loc_xy(lname); px += mx0; py += my0; is_cur = (lname == state.location); is_ex = (lname in exits); is_kn = (lname in known)
            r = pygame.Rect(px - 13, py - 13, 26, 26); hov = r.collidepoint(mpos)
            col = C_GOLD if is_cur else ((185, 48, 42) if is_ex else ((68, 132, 92) if is_kn else (82, 74, 64)))
            rad = 11 if (hov or lname == self.sel_loc) else 8
            pygame.draw.circle(surf, (20, 16, 12), (px, py), rad + 2); pygame.draw.circle(surf, col, (px, py), rad)
            npcs_pin = known_npcs_at(state, lname)
            for idx_n, npc_n in enumerate(npcs_pin[:2]): draw_avatar_badge(surf, self.res, npc_n, px + 14 + idx_n * 22, py - 12, 11)
            if is_cur or is_ex or is_kn or hov or lname == self.sel_loc:
                lbl = loc_label(lname, pt) if is_kn else '?'
                ts = self.res.f_ui_sm.render(lbl, True, C_GOLD if is_cur else C_TEXT)
                bg_l = pygame.Surface((ts.get_width()+10, ts.get_height()+4), pygame.SRCALPHA); bg_l.fill((16,13,10,215))
                ly_t = (py - 28) if 'Garret' in lname else (py + 12); surf.blit(bg_l, (px - ts.get_width()//2 - 5, ly_t)); surf.blit(ts, (px - ts.get_width()//2, ly_t + 2))
            if is_kn: self.pins.append((lname, r))
        ix, iw = mx + 784, mw - 816; draw_panel(surf, (ix, my+76, iw, mh-108), (15, 14, 13, 242)); pygame.draw.rect(surf, (82, 68, 44), (ix, my+76, iw, mh-108), 1, border_radius=8)
        sc_img = self.res.image(f"cenarios/{match_asset(SCENES, self.sel_loc, 'bg_garret.png')}", (iw - 28, 160))
        if sc_img: surf.blit(sc_img, (ix + 14, my + 88))
        surf.blit(self.res.f_title.render(loc_label(self.sel_loc, pt), True, C_GOLD), (ix + 16, my + 258))
        yt = my + 292
        for l in wrap_text(state.locs[self.sel_loc].get('description', ''), self.res.f_italic, iw - 32)[:9 if not known_npcs_at(state, self.sel_loc) else 7]:
            surf.blit(self.res.f_italic.render(l, True, C_TEXT), (ix + 16, yt)); yt += 22
        here_npcs = known_npcs_at(state, self.sel_loc)
        if here_npcs:
            yt += 6; surf.blit(self.res.f_ui_sm.render('Presentes neste turno:' if pt else 'Present this turn:', True, C_GOLD), (ix + 16, yt)); yt += 22
            for npc_h in here_npcs[:2]:
                draw_avatar_badge(surf, self.res, npc_h, ix + 28, yt + 11, 11)
                surf.blit(self.res.f_sub.render(npc_label(npc_h, pt), True, C_TEXT), (ix + 46, yt + 2)); yt += 26
        self.btn_go = None; self.sel_cost = travel_cost(state.location, self.sel_loc, exits)
        if self.sel_loc != state.location and self.sel_loc in known:
            if self.sel_cost and state.turn_idx + self.sel_cost > 3:
                surf.blit(self.res.f_ui_sm.render('Você chegará só no dia seguinte.' if pt else 'You will only arrive the next day.', True, (224, 140, 110)), (ix + 16, my + mh - 112))
            c_txt = (f" (+{self.sel_cost} {'Período' if pt else 'Period'}{'s' if self.sel_cost>1 else ''})" if self.sel_cost > 0 else (" (Curto)" if pt else " (Nearby)"))
            self.btn_go = Button((ix + 16, my + mh - 88, iw - 32, 42), self.i18n.t('map.travel') + c_txt, self.res.f_ui_sm, fg=C_GOLD, align='center')
            self.btn_go.draw(surf, mpos)
        else:
            st = self.i18n.t('map.here') if self.sel_loc == state.location else self.i18n.t('map.no_route')
            surf.blit(self.res.f_sub.render(st, True, C_MUTED), (ix + 16, my + mh - 76))