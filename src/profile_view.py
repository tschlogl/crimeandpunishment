import pygame
from ornament import frame
from old_photo import medallion
from ui_widgets import C_GOLD, C_MUTED, draw_panel
from dossier_rel import draw_relations, draw_places
from dossier_psy import TRAITS, draw_psyche, draw_skills, draw_fate

TABS = (('PSY', 'prof.tab_psy'), ('SKILL', 'prof.tab_skill'), ('FATE', 'prof.tab_fate'), ('REL', 'prof.tab_rel'), ('LOC', 'prof.tab_loc'))

class CloseSeal:
    def __init__(self, rect, font, bg, fg):
        self.rect, self.font, self.bg, self.fg = pygame.Rect(rect), font, bg, fg
    def draw(self, surf, mpos):
        hov = self.rect.collidepoint(mpos); c = self.rect.center; r = self.rect.width // 2
        pygame.draw.circle(surf, self.bg, c, r); pygame.draw.circle(surf, C_GOLD if hov else self.fg, c, r, 2 if hov else 1)
        t = self.font.render('X', True, C_GOLD if hov else self.fg); surf.blit(t, t.get_rect(center=c))
    def clicked(self, ev):
        return ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1 and self.rect.collidepoint(ev.pos)

class TabPill:
    def __init__(self, rect, label, font, active, dot=False):
        self.rect, self.label, self.font, self.active, self.dot = pygame.Rect(rect), label, font, active, dot
    def draw(self, surf, mpos):
        hov = self.rect.collidepoint(mpos); bg = (42, 35, 26) if self.active else ((30, 26, 21) if hov else (22, 20, 17))
        pygame.draw.rect(surf, bg, self.rect, border_radius=6); pygame.draw.rect(surf, C_GOLD if self.active else (82, 68, 44), self.rect, 1, border_radius=6)
        if self.active: pygame.draw.line(surf, C_GOLD, (self.rect.x + 12, self.rect.bottom - 2), (self.rect.right - 12, self.rect.bottom - 2), 2)
        t = self.font.render(self.label, True, C_GOLD if (self.active or hov) else C_MUTED); surf.blit(t, t.get_rect(center=self.rect.center))
        if self.dot: pygame.draw.circle(surf, (206, 62, 48), (self.rect.right - 9, self.rect.y + 9), 5)
    def clicked(self, ev):
        return ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1 and self.rect.collidepoint(ev.pos)

class ProfileView:
    """Dossie: moldura, abas e retrato. O conteudo de cada aba fica em dossier_psy.py e dossier_rel.py."""
    def __init__(self, res, i18n):
        self.res, self.i18n, self.btn_close, self.tab, self.sel_npc, self.sel_loc = res, i18n, None, 'PSY', 0, 0
        self.tabs, self.buys, self.npc_rects, self.loc_rects = [], [], [], []
    def draw(self, surf, state, mpos):
        w, h = surf.get_size(); s = pygame.Surface((w, h), pygame.SRCALPHA); s.fill((10,9,8,225)); surf.blit(s, (0,0))
        mx, my, mw, mh = 60, 72, w - 120, h - 102; bg = self.res.image('ui/bg_dossie.png', (mw, mh)); self.buys = []; self.npc_rects = []; self.loc_rects = []
        if bg: surf.blit(bg, (mx, my))
        else: draw_panel(surf, (mx,my,mw,mh), (20,18,16,252))
        frame(surf, (mx,my,mw,mh)); draw_panel(surf, (mx + 22, my + 14, 370, 42), (16, 14, 12, 215))
        surf.blit(self.res.f_title.render(self.i18n.t('prof.dossier'), True, C_GOLD), (mx+34, my+20))
        self.tabs = [(k, TabPill((mx + 418 + i * 132, my + 18, 124, 36), self.i18n.t(lb), self.res.f_ui_sm, self.tab == k, k == 'SKILL' and state.points > 0)) for i, (k, lb) in enumerate(TABS)]
        self.btn_close = CloseSeal((mx+mw-58, my+18, 36, 36), self.res.f_sub, (34,26,22), (175,145,95)); self.btn_close.draw(surf, mpos)
        for _, b in self.tabs: b.draw(surf, mpos)
        if self.tab == 'REL': draw_relations(self, surf, state, mx, my); return
        if self.tab == 'LOC': draw_places(self, surf, state, mx, my); return
        if self.tab == 'FATE': draw_fate(self, surf, state, mx, my, mpos); return
        emo = max(TRAITS, key=lambda x: state.traits[x[0]])[2]; spr = medallion(self.res, f'personagens/raskolnikov/raskolnikov_sem_chapeu_{emo}.png')
        if spr: surf.blit(spr, spr.get_rect(center=(mx + 370, my + 315)))
        (draw_skills if self.tab == 'SKILL' else draw_psyche)(self, surf, state, mx, my, mpos)
