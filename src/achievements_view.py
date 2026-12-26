import pygame
from ornament import frame, cached
from ui_widgets import Button, C_GOLD, C_TEXT, C_MUTED, wrap_text, draw_panel
from profile_view import CloseSeal
from achievements import CATALOG, load_unlocked

ART = {'end_confession': 'siberia', 'end_porfiry': 'pact', 'end_captured': 'captured'}


def second(cid): return cid == 'horse' or cid.startswith('egg_')


class AchievementsView:
    def __init__(self, res, i18n):
        self.res, self.i18n, self.btn_close = res, i18n, None; self.un, self.un_t, self.page, self.tabs = {}, -9999, 0, []
    def handle(self, ev):
        for i, b in enumerate(self.tabs):
            if b.clicked(ev): self.page = i
        if ev.type == pygame.KEYDOWN and ev.key in (pygame.K_LEFT, pygame.K_RIGHT, pygame.K_TAB): self.page = 1 - self.page
    def _medal(self, cid, ok, hov):
        """Medalha de bronze; enquanto a conquista nao vem, so o contorno no escuro."""
        def make():
            m = self.res.image(f'ui/medalhas/{cid}.png', (96, 96), True).copy()
            if not ok: m.fill((62, 60, 64, 255) if hov else (38, 37, 40, 255), special_flags=pygame.BLEND_RGBA_MULT)
            return m
        return cached(('medal', cid, ok, hov and not ok), make)
    def _art(self, cid, size):
        """Gravura do final no fundo do cartao, escura do lado do texto."""
        def make():
            w, h = size; im = self.res.image(f'ui/finais/{ART[cid]}.jpg', (w, w * 9 // 16)); s = pygame.Surface(size, pygame.SRCALPHA); s.blit(im, (0, -(im.get_height() - h) // 2)); s.fill((104, 96, 88, 255), special_flags=pygame.BLEND_RGBA_MULT)
            m = pygame.Surface(size, pygame.SRCALPHA); pygame.draw.rect(m, (255, 255, 255, 255), (0, 0, w, h), border_radius=8); s.blit(m, (0, 0), special_flags=pygame.BLEND_RGBA_MULT); return s
        return cached(('endart', cid, size), make)
    def draw(self, surf, mpos):
        if pygame.time.get_ticks() - self.un_t > 1500: self.un, self.un_t = load_unlocked(), pygame.time.get_ticks()
        w, h = surf.get_size(); s = pygame.Surface((w, h), pygame.SRCALPHA); s.fill((10,9,8,232)); surf.blit(s, (0,0))
        mx, my, mw, mh = 70, 56, w - 140, h - 92; draw_panel(surf, (mx,my,mw,mh), (20,18,16,252))
        frame(surf, (mx,my,mw,mh)); pt = (self.i18n.lang == 'pt')
        un = self.un; tot = len(CATALOG); cnt = sum(1 for c in CATALOG if c[0] in un)
        tit = f"{'CONQUISTAS & FINAIS' if pt else 'ACHIEVEMENTS & ENDINGS'}  ({cnt}/{tot})"
        surf.blit(self.res.f_title.render(tit, True, C_GOLD), (mx+32, my+18))
        self.btn_close = CloseSeal((mx+mw-56, my+16, 36, 36), self.res.f_sub, (34,26,22), (175,145,95)); self.btn_close.draw(surf, mpos)
        cw, ch, gx, gy = (mw - 96) // 3, 124, 16, 10
        self.tabs = [Button((mx + mw - 520 + i * 222, my + 17, 212, 34), l, self.res.f_ui_sm, fg=C_GOLD if i == self.page else C_MUTED, align='center') for i, l in enumerate((('Jornada', 'Encontros') if pt else ('Journey', 'Encounters')))]
        for b in self.tabs: b.draw(surf, mpos)
        for idx, (cid, is_end, t_pt, t_en, d_pt, d_en, h_pt, h_en) in enumerate([c for c in CATALOG if second(c[0]) == bool(self.page)]):
            col, row = idx % 3, idx // 3; cx, cy = mx + 32 + col * (cw + gx), my + 74 + row * (ch + gy)
            ok = cid in un; r = pygame.Rect(cx, cy, cw, ch); tx = cx + 110; hov = r.collidepoint(mpos)
            draw_panel(surf, r, (32, 27, 20, 245) if ok else (14, 13, 12, 240))
            bcol = C_GOLD if ok else ((95, 82, 62) if hov else (48, 42, 36))
            pygame.draw.rect(surf, bcol, r, 2 if ok else 1, border_radius=8)
            if ok and cid in ART: surf.blit(self._art(cid, r.size), r.topleft); pygame.draw.rect(surf, bcol, r, 2, border_radius=8)
            m = self._medal(cid, ok, hov); surf.blit(m, m.get_rect(center=(cx + 56, cy + ch // 2)))
            tag = ('FINAL' if pt else 'ENDING') if is_end else ('ENCONTRO' if pt else 'ENCOUNTER') if self.page else ('MARCO' if pt else 'MILESTONE')
            surf.blit(self.res.f_ui_sm.render(tag, True, C_GOLD if ok else (125, 114, 100)), (tx, cy + 8))
            title = (t_pt if pt else t_en) if (ok or not is_end and not self.page) else '???' if self.page else ('??? (Final Oculto)' if pt else '??? (Hidden Ending)')
            surf.blit(self.res.f_sub.render(title, True, C_GOLD if ok else (132, 122, 110)), (tx, cy + 25))
            desc = (d_pt if pt else d_en) if ok else (h_pt if pt else h_en); yd = cy + 50
            for l in wrap_text(desc, self.res.f_ui_sm, r.right - tx - 12)[:3]:
                surf.blit(self.res.f_ui_sm.render(l, True, C_TEXT if ok else (150, 141, 126)), (tx, yd)); yd += 17
            st_t = (f"{'Desbloqueada em' if pt else 'Unlocked'}: {un[cid]}" if ok else ('Bloqueada (Sombra)' if pt else 'Locked (Shadow)'))
            surf.blit(self.res.f_ui_sm.render(st_t, True, (125, 195, 130) if ok else (120, 110, 98)), (tx, cy + ch - 21))
