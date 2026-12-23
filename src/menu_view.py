import math, pygame
from ui_widgets import C_BG, C_GOLD, C_TEXT, C_MUTED, C_SUSP, Button, draw_panel

class MenuView:
    def __init__(self, res, i18n):
        self.res, self.i18n = res, i18n
        self.btn_cont = self.btn_start = self.btn_books = self.btn_opt = self.btn_quit = None
    def draw(self, surf, mpos, can_continue=False):
        w, h = surf.get_size(); bg = self.res.image('cenarios/bg_menu_principal.png', (w, h))
        if bg: surf.blit(bg, (0, 0))
        else: surf.fill(C_BG)
        cw = 460; ch = 516 if can_continue else 456; cx = w - cw - 70; top = (h - ch) // 2; mid = cx + cw // 2
        draw_panel(surf, (cx, top, cw, ch), (15, 13, 11, 232)); pygame.draw.rect(surf, C_GOLD, (cx, top, cw, ch), 1, border_radius=10)
        pulse = int(12 * math.sin(pygame.time.get_ticks() / 900.0))
        r, g, b = C_GOLD
        col_t = (min(255, r + pulse), min(255, g + pulse), b)
        t = self.res.f_title.render(self.i18n.t('menu.title'), True, col_t); surf.blit(t, t.get_rect(center=(mid, top + 58)))
        sub = self.res.f_sub.render(self.i18n.t('menu.subtitle'), True, C_MUTED); surf.blit(sub, sub.get_rect(center=(mid, top + 94)))
        pygame.draw.line(surf, (120, 98, 42), (cx + 60, top + 118), (cx + cw - 60, top + 118), 1)
        bx, bw, bh, yb = cx + 50, cw - 100, 48, top + 140; self.btn_cont = None
        if can_continue:
            self.btn_cont = Button((bx, yb, bw, bh), self.i18n.t('menu.continue'), self.res.f_ui, fg=C_GOLD, align='center')
            self.btn_cont.draw(surf, mpos); yb += 58
        self.btn_start = Button((bx, yb, bw, bh), self.i18n.t('menu.start'), self.res.f_ui, fg=C_TEXT if can_continue else C_GOLD, align='center')
        self.btn_books = Button((bx, yb + 58, bw, bh), self.i18n.t('menu.books'), self.res.f_ui, fg=C_GOLD, align='center')
        self.btn_opt = Button((bx, yb + 116, bw, bh), self.i18n.t('menu.options'), self.res.f_ui, align='center')
        self.btn_quit = Button((bx, yb + 174, bw, bh), self.i18n.t('menu.quit'), self.res.f_ui, fg=C_SUSP, align='center')
        for btn in (self.btn_start, self.btn_books, self.btn_opt, self.btn_quit): btn.draw(surf, mpos)
        ver = self.res.f_ui_sm.render('v0.21 | St. Petersburg, 1866', True, C_MUTED); surf.blit(ver, (w - ver.get_width() - 24, h - 28))
