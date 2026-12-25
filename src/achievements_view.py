import pygame
from ui_widgets import C_GOLD, C_TEXT, C_MUTED, wrap_text, draw_panel
from profile_view import CloseSeal
from achievements import CATALOG, load_unlocked

class AchievementsView:
    def __init__(self, res, i18n):
        self.res, self.i18n, self.btn_close = res, i18n, None; self.un, self.un_t = {}, -9999
    def draw(self, surf, mpos):
        if pygame.time.get_ticks() - self.un_t > 1500: self.un, self.un_t = load_unlocked(), pygame.time.get_ticks()
        w, h = surf.get_size(); s = pygame.Surface((w, h), pygame.SRCALPHA); s.fill((10,9,8,232)); surf.blit(s, (0,0))
        mx, my, mw, mh = 70, 56, w - 140, h - 92; draw_panel(surf, (mx,my,mw,mh), (20,18,16,252))
        pygame.draw.rect(surf, C_GOLD, (mx,my,mw,mh), 1, border_radius=10); pt = (self.i18n.lang == 'pt')
        un = self.un; tot = len(CATALOG); cnt = sum(1 for c in CATALOG if c[0] in un)
        tit = f"{'CONQUISTAS & FINAIS' if pt else 'ACHIEVEMENTS & ENDINGS'}  ({cnt}/{tot})"
        surf.blit(self.res.f_title.render(tit, True, C_GOLD), (mx+32, my+18))
        self.btn_close = CloseSeal((mx+mw-56, my+16, 36, 36), self.res.f_sub, (34,26,22), (175,145,95)); self.btn_close.draw(surf, mpos)
        cw, ch, gx, gy = (mw - 96) // 3, 124, 16, 10
        for idx, (cid, is_end, t_pt, t_en, d_pt, d_en, h_pt, h_en) in enumerate(CATALOG):
            col, row = idx % 3, idx // 3; cx, cy = mx + 32 + col * (cw + gx), my + 74 + row * (ch + gy)
            ok = cid in un; r = pygame.Rect(cx, cy, cw, ch); hov = r.collidepoint(mpos)
            draw_panel(surf, r, (32, 27, 20, 245) if ok else (14, 13, 12, 240))
            bcol = C_GOLD if ok else ((95, 82, 62) if hov else (48, 42, 36))
            pygame.draw.rect(surf, bcol, r, 2 if ok else 1, border_radius=8)
            ic_c = (cx + 32, cy + 32)
            pygame.draw.circle(surf, (58, 46, 24) if ok else (24, 22, 20), ic_c, 20)
            pygame.draw.circle(surf, C_GOLD if ok else (62, 56, 48), ic_c, 20, 2 if ok else 1)
            glyph = ('F' if is_end else 'M') if ok else '?'
            gt = self.res.f_sub.render(glyph, True, C_GOLD if ok else (88, 80, 70)); surf.blit(gt, gt.get_rect(center=ic_c))
            tag = ('FINAL' if pt else 'ENDING') if is_end else ('MARCO' if pt else 'MILESTONE')
            surf.blit(self.res.f_ui_sm.render(tag, True, C_GOLD if ok else (125, 114, 100)), (cx + 62, cy + 10))
            title = (t_pt if pt else t_en) if (ok or not is_end) else ('??? (Final Oculto)' if pt else '??? (Hidden Ending)')
            surf.blit(self.res.f_sub.render(title, True, C_GOLD if ok else (132, 122, 110)), (cx + 62, cy + 28))
            desc = (d_pt if pt else d_en) if ok else (h_pt if pt else h_en); yd = cy + 60
            for l in wrap_text(desc, self.res.f_ui_sm, cw - 28)[:2]:
                surf.blit(self.res.f_ui_sm.render(l, True, C_TEXT if ok else (150, 141, 126)), (cx + 14, yd)); yd += 18
            st_t = (f"{'Desbloqueada em' if pt else 'Unlocked'}: {un[cid]}" if ok else ('Bloqueada (Sombra)' if pt else 'Locked (Shadow)'))
            surf.blit(self.res.f_ui_sm.render(st_t, True, (125, 195, 130) if ok else (120, 110, 98)), (cx + 14, cy + ch - 24))