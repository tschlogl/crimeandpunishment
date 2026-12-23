import math, pygame
from game_state import SCENES, match_asset
from ui_widgets import C_BG, C_GOLD, C_TEXT, C_MUTED, C_SUSP, C_REDEMP, Button, wrap_text, draw_panel, draw_hud_icon
W, H = 1280, 720
ATM = {'Morning':('sun',(240,200,90),'08:30','MANHA','MORNING','+27°C'),'Afternoon':('sun',(245,165,65),'14:15','TARDE','AFTERNOON','+32°C'),'Evening':('rain',(145,185,225),'19:40','ENTARDECER','EVENING','+24°C'),'Night':('moon',(180,195,230),'23:50','NOITE','NIGHT','+19°C')}
class ExplorationView:
    def __init__(self, res, i18n):
        self.res, self.i18n, self.txt, self.chars, self.last_tick, self.char_tick, self.buttons = res, i18n, '', 0, 0, 0, list()
        self.btn_inv = self.btn_lang = self.btn_prof = self.btn_jrn = None
    def set_text(self, txt, reset=True):
        self.txt = txt
        if reset: self.chars = 0; self.char_tick = 0
    def draw_bg_hud(self, surf, state, mpos):
        bg_name = match_asset(SCENES, state.location, 'bg_garret.png')
        bg = self.res.image(f'cenarios/{bg_name}', (W+16, H+10))
        if bg: ox = int(6 * math.sin(pygame.time.get_ticks() / 3200.0)); surf.blit(bg, (-8 + ox, -5))
        else: surf.fill(C_BG)
        draw_panel(surf, (0, 0, W, 60), (14, 12, 11, 238)); pygame.draw.line(surf, (125, 102, 44), (0, 60), (W, 60), 1)
        t = state.turns[state.turn_idx]; ico, icol, hr, pt_t, en_t, tmp = ATM.get(t, ('sun',C_GOLD,'08:30','MANHA','MORNING','+28°C'))
        draw_hud_icon(surf, ico, 22, 21, icol); pt = (state.lang == 'pt')
        dt_lbl = f"Dia {state.day}/7 - {hr}" if pt else f"Day {state.day}/7 - {hr}"
        surf.blit(self.res.f_ui_sm.render(dt_lbl, True, C_TEXT), (38, 11))
        surf.blit(self.res.f_ui_sm.render(f'{pt_t if pt else en_t} | {tmp}', True, icol), (38, 33))
        pygame.draw.line(surf, (60, 52, 42), (242, 12), (242, 48), 1); surf.blit(self.res.f_title.render(state.location, True, C_GOLD), (256, 15))
        for lbl, val, col, bx, ik in [(self.i18n.t('hud.suspicion'), state.suspicion, C_SUSP, 535, 'eye'), (self.i18n.t('hud.redemption'), state.redemption, C_REDEMP, 695, 'cross')]:
            draw_hud_icon(surf, ik, bx + 8, 18, col); surf.blit(self.res.f_ui_sm.render(f'{lbl}: {val}%', True, col), (bx + 22, 11))
            pygame.draw.rect(surf, (40, 36, 32), (bx, 35, 142, 8), border_radius=4); pygame.draw.rect(surf, col, (bx, 35, int(142 * val / 100), 8), border_radius=4)
        lang_lbl = 'ENGLISH' if state.lang == 'en' else 'PORTUGUÊS'
        self.btn_inv = Button((852, 12, 98, 36), self.i18n.t('hud.inv'), self.res.f_ui_sm, fg=C_GOLD, align='center')
        self.btn_prof = Button((956, 12, 96, 36), self.i18n.t('hud.profile'), self.res.f_ui_sm, fg=C_GOLD, align='center')
        self.btn_jrn = Button((1058, 12, 96, 36), self.i18n.t('hud.journal'), self.res.f_ui_sm, fg=C_GOLD, align='center')
        self.btn_lang = Button((1160, 12, 104, 36), lang_lbl, self.res.f_ui_sm, fg=C_TEXT, align='center')
        for b in (self.btn_inv, self.btn_prof, self.btn_jrn, self.btn_lang): b.draw(surf, mpos)
    def draw_panel(self, surf, state, mpos):
        now = pygame.time.get_ticks()
        if self.chars < len(self.txt) and now - self.char_tick >= getattr(state, 'char_delay', 38):
            self.char_tick = now; self.chars += 1
            if now - self.last_tick > 95: self.last_tick = now; self.res.play_sfx('sfx_pena')
        px, py, pw, ph = 20, 76, 620, 624; draw_panel(surf, (px, py, pw, ph), (18, 16, 14, 226))
        pygame.draw.rect(surf, (95, 78, 38), (px, py, pw, ph), 1, border_radius=8)
        surf.blit(self.res.f_title.render(state.location, True, C_GOLD), (px+28, py+20))
        pygame.draw.line(surf, (70, 58, 32), (px+28, py+54), (px+pw-28, py+54), 1)
        yt = py + 68
        for line in wrap_text(self.txt[:self.chars], self.res.f_text, pw-56)[:12]:
            surf.blit(self.res.f_text.render(line, True, C_TEXT), (px+28, yt)); yt += 25
        npcs = state.npcs_here(); items = state.available_items()
        ic = len(items) + (1 if 'Garret' in state.location and 'axe' not in ' '.join(state.inventory).lower() and 'axe' not in ' '.join(state.collected_items) else 0)
        t_act = ('SLEEP', self.i18n.t('exp.sleep'), 0) if state.turn_idx == 3 else ('WAIT', self.i18n.t('exp.wait'), 0)
        acts = [('TALK', self.i18n.t('exp.talk'), len(npcs)), ('ITEMS', self.i18n.t('exp.search'), ic), ('MOVE', self.i18n.t('exp.map'), 0), t_act]
        self.buttons = list(); yb = py + ph - 216
        for act, lbl, cnt in acts:
            b = Button((px+28, yb, pw-56, 42), lbl, self.res.f_ui); b.draw(surf, mpos)
            if cnt > 0:
                bg_r = pygame.Rect(px + pw - 68, yb + 9, 28, 24); pygame.draw.rect(surf, (44, 36, 24), bg_r, border_radius=12); pygame.draw.rect(surf, C_GOLD, bg_r, 1, border_radius=12)
                ct = self.res.f_ui_sm.render(str(cnt), True, C_GOLD); surf.blit(ct, ct.get_rect(center=bg_r.center))
            self.buttons.append((act, b)); yb += 48
