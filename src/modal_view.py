import pygame
from ornament import frame
from ui_widgets import C_GOLD, C_SUSP, C_TEXT, Button, draw_panel
class ModalView:
    def __init__(self, res, i18n):
        self.res, self.i18n, self.buttons, self.btn_back = res, i18n, list(), None
    def draw(self, surf, title, opts, mpos, show_back=True, empty='', width=640):
        w, h = surf.get_size(); s = pygame.Surface((w, h), pygame.SRCALPHA); s.fill((10,9,8,215)); surf.blit(s, (0,0))
        mw, mh = width, min(620, (150 if show_back else 90) + len(opts)*52); mx, my = (w-mw)//2, (h-mh)//2
        draw_panel(surf, (mx,my,mw,mh), (22,19,17,252)); frame(surf, (mx,my,mw,mh))
        t = self.res.f_title.render(title, True, C_GOLD); surf.blit(t, t.get_rect(midtop=(w//2, my+18)) if width < 640 else (mx+28, my+20)); self.buttons = list(); yb = my + 70
        if not opts and empty: surf.blit(self.res.f_italic.render(empty, True, C_TEXT), (mx+28, my+56))
        for k, lbl, fg in opts:
            b = Button((mx+28, yb, mw-56, 42), lbl, self.res.f_sub, fg=fg, align='center' if width < 640 else 'left'); b.draw(surf, mpos); self.buttons.append((k, b)); yb += 50
        self.btn_back = Button((mx+28, my+mh-54, mw-56, 38), self.i18n.t('btn.back'), self.res.f_ui, fg=C_SUSP, align='center') if show_back else None
        if self.btn_back: self.btn_back.draw(surf, mpos)
