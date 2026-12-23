import math, pygame
from game_state import SCENES, match_asset
from ui_widgets import C_GOLD, C_TEXT, C_MUTED, Button, wrap_text, draw_panel
from profile_view import CloseSeal

COORDS = {'Garret':(135,125),'Stairwell':(255,245),'Courtyard':(365,335),'Haymarket':(510,360),'Tavern':(430,455),'Bridge':(595,255),'Apartment Building':(385,175),'Pawnbroker':(305,110),'Sonya':(675,395),'Katerina':(730,470),'Police Station':(640,160),'Porfiry':(740,120),'Pulcheria':(535,490),'Lodging':(745,295)}

def loc_xy(name):
    for k, xy in COORDS.items():
        if k in name: return xy
    return (480, 310)

def travel_cost(src, dst, exits):
    if src == dst: return 0
    if dst in exits: return 0
    x1, y1 = loc_xy(src); x2, y2 = loc_xy(dst)
    return 1 if math.hypot(x2 - x1, y2 - y1) < 330 else 2

class MapView:
    def __init__(self, res, i18n):
        self.res, self.i18n, self.btn_close, self.btn_go, self.pins, self.sel_loc, self.sel_cost = res, i18n, None, None, list(), None, 0
    def draw(self, surf, state, mpos):
        w, h = surf.get_size(); s = pygame.Surface((w, h), pygame.SRCALPHA); s.fill((10,9,8,228)); surf.blit(s, (0,0))
        mx, my, mw, mh = 60, 72, w - 120, h - 102; draw_panel(surf, (mx,my,mw,mh), (22,19,16,252))
        pygame.draw.rect(surf, C_GOLD, (mx,my,mw,mh), 1, border_radius=10); pt = (state.lang == 'pt')
        surf.blit(self.res.f_title.render(self.i18n.t('map.title'), True, C_GOLD), (mx+32, my+20))
        self.btn_close = CloseSeal((mx+mw-58, my+18, 36, 36), self.res.f_sub, (34,26,22), (175,145,95)); self.btn_close.draw(surf, mpos)
        map_r = pygame.Rect(mx+32, my+76, 730, mh-108); bg = self.res.image('cenarios/mapa_sao_petersburgo.png', (map_r.w, map_r.h))
        if bg: surf.blit(bg, map_r.topleft)
        else: pygame.draw.rect(surf, (214, 198, 166), map_r, border_radius=8)
        pygame.draw.rect(surf, (135, 110, 58), map_r, 2, border_radius=8)
        exits = state.locs[state.location].get('exits', dict()); known = getattr(state, 'known_locs', {state.location}) | set(exits.keys())
        if self.sel_loc not in state.locs: self.sel_loc = next(iter(exits), state.location)
        cx, cy = loc_xy(state.location); cx += mx; cy += my
        for dest in exits:
            dx, dy = loc_xy(dest); pygame.draw.line(surf, (148, 36, 30), (cx, cy), (mx+dx, my+dy), 2)
        if self.sel_loc != state.location and self.sel_loc not in exits and self.sel_loc in known:
            dx, dy = loc_xy(self.sel_loc); pygame.draw.line(surf, (195, 145, 52), (cx, cy), (mx+dx, my+dy), 3)
        self.pins = list()
        for lname in state.locs:
            px, py = loc_xy(lname); px += mx; py += my; is_cur = (lname == state.location); is_ex = (lname in exits); is_kn = (lname in known)
            r = pygame.Rect(px - 13, py - 13, 26, 26); hov = r.collidepoint(mpos)
            if hov and is_kn: self.sel_loc = lname
            col = C_GOLD if is_cur else ((185, 48, 42) if is_ex else ((68, 132, 92) if is_kn else (82, 74, 64)))
            rad = 11 if (hov or lname == self.sel_loc) else 8
            pygame.draw.circle(surf, (20, 16, 12), (px, py), rad + 2); pygame.draw.circle(surf, col, (px, py), rad)
            if is_cur or is_ex or is_kn or hov or lname == self.sel_loc:
                lbl = lname.split('(')[0].strip() if is_kn else '?'
                ts = self.res.f_ui_sm.render(lbl, True, C_GOLD if is_cur else C_TEXT)
                bg_l = pygame.Surface((ts.get_width()+10, ts.get_height()+4), pygame.SRCALPHA); bg_l.fill((16,13,10,215))
                surf.blit(bg_l, (px - ts.get_width()//2 - 5, py + 12)); surf.blit(ts, (px - ts.get_width()//2, py + 14))
            if is_kn: self.pins.append((lname, r))
        ix, iw = mx + 784, mw - 816; draw_panel(surf, (ix, my+76, iw, mh-108), (15, 14, 13, 242)); pygame.draw.rect(surf, (82, 68, 44), (ix, my+76, iw, mh-108), 1, border_radius=8)
        sc_img = self.res.image(f"cenarios/{match_asset(SCENES, self.sel_loc, 'bg_garret.png')}", (iw - 28, 175))
        if sc_img: surf.blit(sc_img, (ix + 14, my + 90))
        surf.blit(self.res.f_title.render(self.sel_loc.split('(')[0].strip(), True, C_GOLD), (ix + 16, my + 278))
        yt = my + 314
        for l in wrap_text(state.locs[self.sel_loc].get('description', ''), self.res.f_italic, iw - 32)[:5]:
            surf.blit(self.res.f_italic.render(l, True, C_TEXT), (ix + 16, yt)); yt += 24
        self.btn_go = None; self.sel_cost = travel_cost(state.location, self.sel_loc, exits)
        if self.sel_loc != state.location and self.sel_loc in known:
            c_txt = (f" (+{self.sel_cost} {'Período' if pt else 'Period'}{'s' if self.sel_cost>1 else ''})" if self.sel_cost > 0 else (" (Curto)" if pt else " (Nearby)"))
            self.btn_go = Button((ix + 16, my + mh - 88, iw - 32, 42), self.i18n.t('map.travel') + c_txt, self.res.f_ui_sm, fg=C_GOLD, align='center')
            self.btn_go.draw(surf, mpos)
        else:
            st = self.i18n.t('map.here') if self.sel_loc == state.location else self.i18n.t('map.no_route')
            surf.blit(self.res.f_sub.render(st, True, C_MUTED), (ix + 16, my + mh - 76))
