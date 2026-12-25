import pygame
from ui_widgets import C_GOLD, Button, wrap_text, draw_panel
from profile_view import CloseSeal
from manuscript import list_books

INK, INK_RED, PAGE = (38, 26, 18), (138, 34, 30), (232, 220, 194)

class BooksView:
    def __init__(self, res, i18n):
        self.res, self.i18n, self.books, self.sel_idx, self.scroll = res, i18n, [], 0, 0
        self.btn_close = self.btn_export = None; self.item_rects = []
    def open(self, extra_book=None):
        self.books = list_books()
        if extra_book and not any(b.get('id') == extra_book.get('id') for b in self.books): self.books.insert(0, extra_book)
        self.sel_idx, self.scroll = 0, 0
    def draw(self, surf, mpos):
        w, h = surf.get_size(); s = pygame.Surface((w, h), pygame.SRCALPHA); s.fill((10,9,8,232)); surf.blit(s, (0,0))
        bx, by, bw, bh = 74, 68, w - 148, h - 100; bg = self.res.image('ui/bg_livro_aberto.png', (bw, bh))
        if bg: surf.blit(bg, (bx, by)); pygame.draw.rect(surf, C_GOLD, (bx, by, bw, bh), 1, border_radius=12)
        else: draw_panel(surf, (bx, by, bw, bh), (48, 28, 20, 255)); pygame.draw.rect(surf, PAGE, (bx+18, by+16, bw-36, bh-32), border_radius=8)
        lx, rx, pw_pg, py, ph = (bx + 242, bx + 592, 272, by + 90, bh - 150) if bg else (bx + 46, bx + bw // 2 + 28, (bw - 36) // 2 - 58, by + 34, bh - 64)
        pt = (self.i18n.lang == 'pt')
        surf.blit(self.res.f_title.render('CONTOS' if pt else 'TALES', True, INK), (lx, py))
        surf.blit(self.res.f_italic.render('Jornadas de Raskólnikov' if pt else 'Raskolnikov Journeys', True, INK_RED), (lx, py + 34))
        self.btn_export = Button((rx, py - 4, 152, 32), 'EXPORTAR HTML' if pt else 'EXPORT HTML', self.res.f_ui_sm, fg=C_GOLD, align='center')
        self.btn_close = CloseSeal((bx + bw - 54, by + 16, 36, 36), self.res.f_sub, INK_RED, (242, 226, 198))
        self.btn_export.draw(surf, mpos); self.btn_close.draw(surf, mpos)
        self.item_rects = []; yk = py + 72
        if not self.books:
            for i, l in enumerate(wrap_text('Nenhum conto registrado ainda. Conclua uma jornada!' if pt else 'No recorded tales yet. Complete a journey!', self.res.f_italic, pw_pg)):
                surf.blit(self.res.f_italic.render(l, True, INK), (lx, yk + i * 26))
            return
        for idx, bk in enumerate(self.books[:5]):
            r = pygame.Rect(lx, yk, pw_pg, 66); sel = (idx == self.sel_idx)
            s_card = pygame.Surface((r.w, r.h), pygame.SRCALPHA); s_card.fill((175, 148, 108, 125 if sel else 55)); surf.blit(s_card, r.topleft)
            pygame.draw.rect(surf, INK_RED if sel else (155, 134, 102), r, 2 if sel else 1, border_radius=6)
            surf.blit(self.res.f_sub.render(f"#{len(self.books)-idx} - {bk.get('ending_title','')}", True, INK_RED if sel else INK), (r.x + 10, r.y + 8))
            surf.blit(self.res.f_italic.render(f"{bk.get('date','')[:5]} | {self.i18n.t('prof.arch_'+bk.get('archetype','rationalism'))}", True, (75, 58, 42)), (r.x + 10, r.y + 36))
            self.item_rects.append((idx, r)); yk += 74
        cur = self.books[min(self.sel_idx, len(self.books)-1)]; lines = []
        for p in cur.get('paras', []):
            k, tx = p['kind'], p['txt']
            if k in ('ch', 'epi', 'nar'):
                for l in wrap_text(tx, self.res.f_italic, pw_pg): lines.append((k == 'ch', l))
                if k != 'ch': lines.append((False, ''))
            else:
                for i_l, l in enumerate(wrap_text(f"{p.get('who','')}: - {tx}", self.res.f_italic, pw_pg)): lines.append((i_l == 0, l))
                lines.append((False, ''))
        max_sc = max(0, len(lines) - 13); self.scroll = max(0, min(self.scroll, max_sc)); yf = py + 42
        for is_hdr, l in lines[self.scroll : self.scroll + 13]:
            if l: surf.blit(self.res.f_italic.render(l, True, INK_RED if is_hdr else INK), (rx, yf))
            yf += 27
        pg = self.res.f_italic.render(f'{self.scroll // 13 + 1}/{max(1, (len(lines) + 12) // 13)}', True, (115, 92, 68))
        surf.blit(pg, (rx + pw_pg - pg.get_width(), py + ph - 12))
