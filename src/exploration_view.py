import math, pygame
from game_state import SCENES, match_asset, loc_label
from ui_widgets import C_BG, C_GOLD, C_TEXT, C_SUSP, C_REDEMP, Button, wrap_text, draw_panel, draw_hud_icon

W, H = 1280, 720
ATM = {'Morning':('sun',(240,200,90),'08:30','MANHA','MORNING','+27°C'),'Afternoon':('sun',(245,165,65),'14:15','TARDE','AFTERNOON','+32°C'),'Evening':('rain',(145,185,225),'19:40','ENTARDECER','EVENING','+24°C'),'Night':('moon',(180,195,230),'23:50','NOITE','NIGHT','+19°C')}

class ExplorationView:
    def __init__(self, res, i18n):
        self.res, self.i18n, self.txt, self.chars, self.last_tick, self.char_tick, self.buttons = res, i18n, '', 0, 0, 0, list()
        self.btn_inv = self.btn_prof = self.btn_jrn = self.btn_map = None
    def set_text(self, txt, reset=True):
        self.txt = txt
        if reset: self.chars = 0; self.char_tick = 0
    def draw_bg_hud(self, surf, state, mpos):
        bg = self.res.image(f"cenarios/{match_asset(SCENES, state.location, 'bg_garret.png')}", (W + 16, H + 10))
        if bg: ox = int(6 * math.sin(pygame.time.get_ticks() / 3200.0)); surf.blit(bg, (-8 + ox, -5))
        else: surf.fill(C_BG)
        draw_panel(surf, (0, 0, W, 60), (14, 12, 11, 238)); pygame.draw.line(surf, (125, 102, 44), (0, 60), (W, 60), 1)
        t = state.turns[state.turn_idx]; ico, icol, hr, pt_t, en_t, tmp = ATM.get(t, ('sun',C_GOLD,'08:30','MANHA','MORNING','+28°C'))
        draw_hud_icon(surf, ico, 20, 21, icol); pt = (state.lang == 'pt')
        surf.blit(self.res.f_ui_sm.render(f"{'Dia' if pt else 'Day'} {state.day}/7 - {hr}", True, C_TEXT), (36, 11))
        surf.blit(self.res.f_ui_sm.render(f'{pt_t if pt else en_t} | {tmp}', True, icol), (36, 33))
        pygame.draw.line(surf, (60, 52, 42), (222, 12), (222, 48), 1); surf.blit(self.res.f_text.render(loc_label(state.location, pt), True, C_GOLD), (232, 18))
        for lbl, val, col, bx, ik in [(self.i18n.t('hud.suspicion'), state.suspicion, C_SUSP, 466, 'eye'), (self.i18n.t('hud.redemption'), state.redemption, C_REDEMP, 608, 'cross')]:
            draw_hud_icon(surf, ik, bx + 8, 18, col); surf.blit(self.res.f_ui_sm.render(f'{lbl}: {val}%', True, col), (bx + 22, 11))
            pygame.draw.rect(surf, (40, 36, 32), (bx, 35, 128, 8), border_radius=4); pygame.draw.rect(surf, col, (bx, 35, int(128 * val / 100), 8), border_radius=4)
        rb_r = pygame.Rect(748, 12, 78, 36); draw_panel(surf, rb_r, (28, 23, 16, 240)); pygame.draw.rect(surf, C_GOLD, rb_r, 1, border_radius=6)
        cn = self.res.image('itens/item_coin.png', (22, 22), True)
        if cn: surf.blit(cn, (rb_r.x + 6, rb_r.y + 7))
        surf.blit(self.res.f_ui.render(f"{getattr(state, 'rubles', 15)} R", True, C_GOLD), (rb_r.x + 31, rb_r.y + 8))
        self.btn_map = Button((834, 12, 96, 36), ('MAPA [M]' if pt else 'MAP [M]'), self.res.f_ui_sm, fg=C_GOLD, align='center')
        self.btn_inv = Button((936, 12, 112, 36), f"{self.i18n.t('hud.inv')} [I]", self.res.f_ui_sm, fg=C_GOLD, align='center')
        self.btn_prof = Button((1054, 12, 102, 36), f"{self.i18n.t('hud.profile')} [P]", self.res.f_ui_sm, fg=C_GOLD, align='center')
        self.btn_jrn = Button((1162, 12, 102, 36), f"{self.i18n.t('hud.journal')} [J]", self.res.f_ui_sm, fg=C_GOLD, align='center')
        for b in (self.btn_map, self.btn_inv, self.btn_prof, self.btn_jrn): b.draw(surf, mpos)
    def draw_panel(self, surf, state, mpos):
        now = pygame.time.get_ticks()
        if self.chars < len(self.txt) and now - self.char_tick >= getattr(state, 'char_delay', 38):
            self.char_tick = now; self.chars += 1
            if now - self.last_tick > 95: self.last_tick = now; self.res.play_sfx('sfx_pena')
        lines = wrap_text(self.txt[:self.chars], self.res.f_text, W - 104)[:5]; bh = 52 + len(lines) * 25; by = H - bh - 76
        grad = pygame.Surface((W, bh + 92), pygame.SRCALPHA)
        for i in range(bh + 92): pygame.draw.line(grad, (12, 10, 9, min(238, int(242 * (i / max(1, bh + 92)) ** 0.65))), (0, i), (W, i))
        surf.blit(grad, (0, by - 16)); surf.blit(self.res.f_title.render(loc_label(state.location, state.lang == 'pt'), True, C_GOLD), (44, by)); y = by + 36
        for l in lines: surf.blit(self.res.f_text.render(l, True, (10, 8, 7)), (46, y + 2)); surf.blit(self.res.f_text.render(l, True, C_TEXT), (44, y)); y += 25
        npcs = state.npcs_here(); items = state.available_items()
        ic = len(items) + (1 if 'Garret' in state.location and 'axe' not in ' '.join(state.inventory).lower() and 'axe' not in ' '.join(state.collected_items) else 0)
        t_act = ('SLEEP', self.i18n.t('exp.sleep'), 0) if state.turn_idx == 3 else ('WAIT', self.i18n.t('exp.wait'), 0)
        acts = [('TALK', self.i18n.t('exp.talk'), len(npcs)), ('ITEMS', self.i18n.t('exp.search'), ic), t_act]
        self.buttons = list(); bw = (W - 112) // 3
        for idx, (act, lbl, cnt) in enumerate(acts):
            b = Button((44 + idx * (bw + 12), H - 62, bw, 46), (f'{lbl} ({cnt})' if cnt > 0 else lbl), self.res.f_ui, align='center')
            b.draw(surf, mpos); self.buttons.append((act, b))