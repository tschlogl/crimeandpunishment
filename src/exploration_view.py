import pygame
from game_state import loc_label
from scene_fx import SceneFX
from hud_fx import HudFX
from search_clues import scene_key
from mind import feeling, LABEL
from ornament import plate, rule, BRASS, BRASS_LO
from ui_widgets import C_GOLD, C_MUTED, C_TEXT, C_SUSP, C_REDEMP, Button, wrap_text, draw_panel, draw_hud_icon

W, H = 1280, 720
ATM = {'Morning':('sun',(240,200,90),'08:30','MANHÃ','MORNING','+27°C'),'Afternoon':('sun',(245,165,65),'14:15','TARDE','AFTERNOON','+32°C'),'Evening':('rain',(145,185,225),'19:40','ENTARDECER','EVENING','+24°C'),'Night':('moon',(180,195,230),'23:50','NOITE','NIGHT','+19°C')}

def now_ms(): return pygame.time.get_ticks()

class ExplorationView:
    def __init__(self, res, i18n):
        self.res, self.i18n, self.txt, self.chars, self.last_tick, self.char_tick, self.buttons = res, i18n, '', 0, 0, 0, list(); self.thought, self.th = '', []
        self.btn_inv = self.btn_prof = self.btn_jrn = self.btn_map = None; self.page, self.pages = 0, 1; self.scene, self.hud = SceneFX(res), HudFX()
    def set_text(self, txt, reset=True, thought=''):
        self.txt, self.thought = txt, thought
        if reset: self.chars = self.char_tick = self.page = 0
    def paged(self):
        """Descricao do lugar e, em italico, o pensamento que se intromete."""
        self.th = wrap_text(self.thought, self.res.f_italic, W - 104) if self.thought else []; ls = wrap_text(self.txt, self.res.f_text, W - 104) + self.th; pg = [ls[i:i + 5] for i in range(0, len(ls), 5)] or [['']]
        self.pages = len(pg); self.page = min(self.page, self.pages - 1); return pg[self.page]
    def click_text(self):
        total = sum(len(l) for l in self.paged())
        if self.chars < total: self.chars = total
        elif self.page < self.pages - 1: self.page += 1; self.chars = 0
    def draw_bg_hud(self, surf, state, mpos, veil=None):
        self.scene.draw(surf, state, mpos)
        if veil: veil()
        self.hud.track(state, {'suspicion': (566, C_SUSP), 'redemption': (708, C_REDEMP), 'rubles': (780, C_GOLD)})
        draw_panel(surf, (0, 0, W, 60), (14, 12, 11, 238)); [pygame.draw.line(surf, c, (0, y), (W, y), 1) for y, c in ((57, BRASS_LO), (59, BRASS), (60, (10, 7, 5)))]
        t = state.turns[state.turn_idx]; ico, icol, hr, pt_t, en_t, tmp = ATM.get(t, ('sun',C_GOLD,'08:30','MANHÃ','MORNING','+28°C'))
        draw_hud_icon(surf, ico, 20, 21, icol); pt = (state.lang == 'pt')
        surf.blit(self.res.f_ui_sm.render(f"{'Dia' if pt else 'Day'} {state.day}/7 - {hr}", True, C_TEXT), (36, 11))
        surf.blit(self.res.f_ui_sm.render(f'{pt_t if pt else en_t} | {tmp}', True, icol), (36, 33))
        pygame.draw.line(surf, (60, 52, 42), (222, 12), (222, 48), 1); surf.blit(self.res.f_text.render(loc_label(state.location, pt), True, C_GOLD), (234, 5)); mood = LABEL[feeling(state)]; beat = 3 + (now_ms() // (300 if state.dread >= 78 else 700)) % 2 * (state.dread >= 35)
        pygame.draw.circle(surf, mood[2], (240, 43), beat); surf.blit(self.res.f_ui_sm.render(mood[0 if pt else 1], True, mood[2]), (251, 32))
        for key, lbl, val, col, bx, ik in [('suspicion', self.i18n.t('hud.suspicion'), state.suspicion, C_SUSP, 466, 'eye'), ('redemption', self.i18n.t('hud.redemption'), state.redemption, C_REDEMP, 608, 'cross')]:
            draw_hud_icon(surf, ik, bx + 8, 18, col); surf.blit(self.res.f_ui_sm.render(f'{lbl.title()}: {val}%', True, col), (bx + 22, 11))
            self.hud.bar(surf, key, bx, 35, 128, col, val)
        rb_r = pygame.Rect(748, 12, 78, 36); plate(surf, rb_r)
        cn = self.res.image('itens/item_coin.png', (22, 22), True)
        if cn: surf.blit(cn, (rb_r.x + 6, rb_r.y + 7))
        surf.blit(self.res.f_ui.render(f"{getattr(state, 'rubles', 15)} R", True, C_GOLD), (rb_r.x + 32, rb_r.y + 4))
        self.btn_map = Button((834, 12, 96, 36), ('MAPA [M]' if pt else 'MAP [M]'), self.res.f_ui_sm, fg=C_GOLD, align='center')
        self.btn_inv = Button((936, 12, 112, 36), f"{self.i18n.t('hud.inv')} [I]", self.res.f_ui_sm, fg=C_GOLD, align='center')
        self.btn_prof = Button((1054, 12, 102, 36), f"{self.i18n.t('hud.profile')} [P]", self.res.f_ui_sm, fg=C_GOLD, align='center')
        self.btn_jrn = Button((1162, 12, 102, 36), f"{self.i18n.t('hud.journal')} [J]", self.res.f_ui_sm, fg=C_GOLD, align='center')
        for b in (self.btn_map, self.btn_inv, self.btn_prof, self.btn_jrn): b.draw(surf, mpos)
        self.hud.draw_floats(surf, self.res.f_text)
    def draw_panel(self, surf, state, mpos):
        now = pygame.time.get_ticks(); full = self.paged(); total = sum(len(l) for l in full); delay = getattr(state, 'char_delay', 24)
        if self.chars < total and now - self.char_tick >= delay:
            self.chars += max(1, (now - self.char_tick) // max(1, delay)) if self.char_tick and delay else (total if not delay else 1); self.char_tick = now
            if now - self.last_tick > 95: self.last_tick = now; self.res.play_sfx('sfx_pena')
        lines, left = [], self.chars
        for l in full: lines.append(l[:max(0, left)]); left -= len(l)
        bh = 52 + len(lines) * 25; by = H - bh - 76
        grad = pygame.Surface((W, bh + 92), pygame.SRCALPHA)
        for i in range(bh + 92): pygame.draw.line(grad, (12, 10, 9, min(238, int(242 * (i / max(1, bh + 92)) ** 0.65))), (0, i), (W, i))
        surf.blit(grad, (0, by - 16)); ts = self.res.f_title.render(loc_label(state.location, state.lang == 'pt'), True, C_GOLD); surf.blit(ts, (44, by)); rule(surf, 44 + ts.get_width() + 150, by + 21, 230); y = by + 36
        for l, whole in zip(lines, full):
            th = whole in self.th; f = self.res.f_italic if th else self.res.f_text; surf.blit(f.render(l, True, (10, 8, 7)), (46, y + 2)); surf.blit(f.render(l, True, LABEL[feeling(state)][2] if th else C_TEXT), (44, y)); y += 25
        if self.page < self.pages - 1 and self.chars >= total and (now // 500) % 2: pygame.draw.polygon(surf, C_GOLD, [(W - 62, y - 14), (W - 46, y - 14), (W - 54, y - 5)])
        npcs = state.npcs_here(); items = state.available_items()
        ic = len(items) + (1 if scene_key(state.location) == 'Garret' and 'axe' not in ' '.join(state.inventory).lower() and 'axe' not in ' '.join(state.collected_items) else 0)
        t_act = ('SLEEP', self.i18n.t('exp.sleep'), 0) if state.turn_idx == 3 else ('WAIT', self.i18n.t('exp.wait'), 0)
        acts = [('TALK', self.i18n.t('exp.talk'), len(npcs)), ('ITEMS', self.i18n.t('exp.search'), ic), t_act]
        if state.can_confess() and any(k in state.location for k in ('Haymarket', 'Police Station')): acts.append(('CONFESS', self.i18n.t('exp.confess'), 0))
        self.buttons = list(); n = len(acts); bw = (W - 88 - 12 * (n - 1)) // n
        for idx, (act, lbl, cnt) in enumerate(acts):
            b = Button((44 + idx * (bw + 12), H - 62, bw, 46), (f'{lbl} ({cnt})' if cnt > 0 else lbl), self.res.f_ui, fg=C_SUSP if act == 'CONFESS' else (C_TEXT if act != 'TALK' or cnt else C_MUTED), align='center')
            b.draw(surf, mpos); self.buttons.append((act, b))