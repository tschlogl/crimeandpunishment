import math, pygame
from ui_widgets import C_GOLD, C_MUTED, wrap_text, draw_panel
from dossier_rel import INK, INK_RED, draw_relations, draw_places
from canon_tracker import canon_report

SPECS = [('pride',(175,38,38),'raiva'),('rationalism',(28,84,152),'neutro'),('empathy',(28,122,64),'aliviado'),('guilt',(115,46,148),'triste'),('paranoia',(170,92,20),'desconfiado')]
GUIDE_PT = [('pride','Orgulho: fala hostil ou desafiadora. Acima de 85%, impede a confissão.'),('rationalism','Racionalismo: fala lógica ou filosófica. Usa Academia.'),('empathy','Empatia: fala solidária. Usa Persuasão e cria vínculo.'),('guilt','Culpa: fala de remorso. Usa Observação e abre a confissão.'),('paranoia','Paranoia: fala defensiva. Usa Ruas; falhar aumenta a suspeita.')]
GUIDE_EN = [('pride','Pride: hostile or defiant lines. Above 85% it blocks confession.'),('rationalism','Rationalism: logical lines. Uses Academia.'),('empathy','Empathy: caring lines. Uses Persuasion and builds bonds.'),('guilt','Guilt: remorseful lines. Uses Observation, opens confession.'),('paranoia','Paranoia: guarded lines. Uses Streetwise; failing raises suspicion.')]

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
    def __init__(self, rect, label, font, active):
        self.rect, self.label, self.font, self.active = pygame.Rect(rect), label, font, active
    def draw(self, surf, mpos):
        hov = self.rect.collidepoint(mpos); bg = (42, 35, 26) if self.active else ((30, 26, 21) if hov else (22, 20, 17))
        pygame.draw.rect(surf, bg, self.rect, border_radius=6); pygame.draw.rect(surf, C_GOLD if self.active else (82, 68, 44), self.rect, 1, border_radius=6)
        if self.active: pygame.draw.line(surf, C_GOLD, (self.rect.x + 12, self.rect.bottom - 2), (self.rect.right - 12, self.rect.bottom - 2), 2)
        t = self.font.render(self.label, True, C_GOLD if (self.active or hov) else C_MUTED); surf.blit(t, t.get_rect(center=self.rect.center))
    def clicked(self, ev):
        return ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1 and self.rect.collidepoint(ev.pos)

class ProfileView:
    def __init__(self, res, i18n):
        self.res, self.i18n, self.btn_close, self.tab, self.sel_npc, self.sel_loc = res, i18n, None, 'PSY', 0, 0
        self.btn_tab_psy = self.btn_tab_rel = self.btn_tab_loc = None; self.npc_rects = []; self.loc_rects = []
    def draw(self, surf, state, mpos):
        w, h = surf.get_size(); s = pygame.Surface((w, h), pygame.SRCALPHA); s.fill((10,9,8,225)); surf.blit(s, (0,0))
        mx, my, mw, mh = 60, 72, w - 120, h - 102; bg = self.res.image('ui/bg_dossie.png', (mw, mh))
        if bg: surf.blit(bg, (mx, my)); pygame.draw.rect(surf, C_GOLD, (mx, my, mw, mh), 1, border_radius=10)
        else: draw_panel(surf, (mx,my,mw,mh), (20,18,16,252)); pygame.draw.rect(surf, C_GOLD, (mx,my,mw,mh), 1, border_radius=10)
        draw_panel(surf, (mx + 22, my + 14, 370, 42), (16, 14, 12, 215))
        surf.blit(self.res.f_title.render(self.i18n.t('prof.dossier'), True, C_GOLD), (mx+34, my+20))
        self.btn_tab_psy = TabPill((mx + mw - 565, my + 18, 155, 36), self.i18n.t('prof.tab_psy'), self.res.f_ui_sm, self.tab == 'PSY')
        self.btn_tab_rel = TabPill((mx + mw - 402, my + 18, 165, 36), self.i18n.t('prof.tab_rel'), self.res.f_ui_sm, self.tab == 'REL')
        self.btn_tab_loc = TabPill((mx + mw - 229, my + 18, 155, 36), self.i18n.t('prof.tab_loc'), self.res.f_ui_sm, self.tab == 'LOC')
        self.btn_close = CloseSeal((mx+mw-58, my+18, 36, 36), self.res.f_sub, (34,26,22), (175,145,95))
        for b in (self.btn_tab_psy, self.btn_tab_rel, self.btn_tab_loc, self.btn_close): b.draw(surf, mpos)
        if self.tab == 'REL': draw_relations(self, surf, state, mx, my); return
        if self.tab == 'LOC': draw_places(self, surf, state, mx, my); return
        pt = (state.lang == 'pt'); traits = dict({'pride':40,'rationalism':50,'empathy':20,'guilt':30,'paranoia':35}, **getattr(state, 'traits', {}))
        dom = max([k for k, _, _ in SPECS], key=lambda k: traits.get(k, 0)); emo = [e for k, _, e in SPECS if k == dom][0]
        spr = self.res.image(f'personagens/raskolnikov/raskolnikov_sem_chapeu_{emo}.png', (175, 232), True)
        if spr: surf.blit(spr, spr.get_rect(center=(mx + 345, my + 275)))
        draw_panel(surf, (mx + 185, my + 422, 320, 134), (18, 15, 12, 232)); pygame.draw.rect(surf, (92, 76, 44), (mx + 185, my + 422, 320, 134), 1, border_radius=6)
        ar = self.res.f_italic.render(self.i18n.t(f'prof.arch_{dom}'), True, C_GOLD); surf.blit(ar, ar.get_rect(center=(mx + 345, my + 440)))
        sk = getattr(state, 'chars', {}).get('Rodion Raskolnikov', {}).get('skills', {})
        sk_s = f"Acad {sk.get('Academia',1)} | Pers {sk.get('Persuasion',1)} | Obs {sk.get('Observation',1)} | {'Ruas' if pt else 'Street'} {sk.get('Streetwise',1)}"
        c_sc, c_vd, _ = canon_report(state); ok_c = state.can_confess() if hasattr(state, 'can_confess') else False
        st_c = ('Confissão: PRONTA' if ok_c else 'Confissão: dia 3+, redenção 75%, culpa 80%') if pt else ('Confession: READY' if ok_c else 'Confession: day 3+, redemption 75%, guilt 80%')
        for idx_s, (tx_s, cl_s) in enumerate([(f"{'Perícias (+8%/nv)' if pt else 'Skills (+8%/lv)'}: {sk_s}", (225,215,195)), (f"{'Cânone' if pt else 'Canon'}: {c_sc}% ({c_vd})", C_GOLD), (st_c, (110,205,135) if ok_c else (215,120,110))]):
            surf.blit(self.res.f_ui_sm.render(tx_s, True, cl_s), (mx + 196, my + 462 + idx_s * 28))
        cx, cy, rad = mx + 762, my + 214, 62; angs = [-math.pi/2 + i * 2 * math.pi / 5 for i in range(5)]
        for pct in (0.33, 0.66, 1.0):
            r = rad * pct; pygame.draw.polygon(surf, (150, 132, 106), [(cx+r*math.cos(a), cy+r*math.sin(a)) for a in angs], 1)
        for a in angs: pygame.draw.line(surf, (150, 132, 106), (cx, cy), (cx+rad*math.cos(a), cy+rad*math.sin(a)), 1)
        pts = [(cx + rad * max(12, traits.get(k,0))/100.0 * math.cos(angs[i]), cy + rad * max(12, traits.get(k,0))/100.0 * math.sin(angs[i])) for i, (k, _, _) in enumerate(SPECS)]
        poly = pygame.Surface((w, h), pygame.SRCALPHA)
        for i in range(5): col = SPECS[i][1]; pygame.draw.polygon(poly, (col[0], col[1], col[2], 82), [(cx, cy), pts[i], pts[(i+1)%5]])
        surf.blit(poly, (0,0)); pygame.draw.polygon(surf, INK_RED, pts, 2); hov_k = None
        for i, (k, col, _) in enumerate(SPECS):
            px, py = int(pts[i][0]), int(pts[i][1]); ca, sa = math.cos(angs[i]), math.sin(angs[i])
            short_lbl = self.i18n.t(f'prof.{k}').split('&')[0].strip()
            lb = self.res.f_ui_sm.render(f'{short_lbl} {traits.get(k,0)}%', True, tuple(int(c * 0.7) for c in col))
            lx = cx + (rad + 10) * ca - (lb.get_width()//2 if abs(ca)<0.2 else (lb.get_width() if ca<0 else 0))
            ly = cy + (rad + 10) * sa - (18 if sa < -0.5 else (2 if sa > 0.5 else 8))
            hit = pygame.Rect(lx - 4, ly - 3, lb.get_width() + 8, lb.get_height() + 6)
            if hit.collidepoint(mpos) or math.hypot(mpos[0] - px, mpos[1] - py) < 14: hov_k = k; pygame.draw.rect(surf, col, hit, 1, border_radius=4)
            pygame.draw.circle(surf, col, (px, py), 6 if hov_k==k else 4); surf.blit(lb, (lx, ly))
        yt = my + 326; c_map = dict((k, col) for k, col, _ in SPECS)
        for gk, gtxt in (GUIDE_PT if pt else GUIDE_EN):
            for l in wrap_text(gtxt, self.res.f_ui_sm, 318)[:2]:
                surf.blit(self.res.f_ui_sm.render(l, True, tuple(int(c * 0.62) for c in c_map[gk]) if hov_k in (None, gk) else (130,118,102)), (mx + 616, yt)); yt += 21
            yt += 4