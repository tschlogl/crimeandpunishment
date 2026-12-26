import pygame
from ui_widgets import C_GOLD, C_TEXT, C_MUTED, C_SUSP, Button, wrap_text

class IntroView:
    def __init__(self, res, i18n):
        self.res, self.i18n, self.step, self.chars, self.tick, self.char_tick = res, i18n, 1, 0, 0, 0
        self.btn_open = self.btn_lock = None
    def start(self):
        self.step, self.chars, self.tick, self.char_tick = 1, 0, 0, 0
        self.btn_open = self.btn_lock = None
    def draw(self, surf, mpos=(0, 0)):
        w, h = surf.get_size(); surf.fill((12, 10, 10))
        txt = self.i18n.t(f'intro.p{self.step}'); now = pygame.time.get_ticks()
        if self.chars < len(txt) and now - self.char_tick >= 42:
            self.char_tick = now; self.chars += 1
            self.res.type_key()
            if self.chars == len(txt): self.res.play_sfx('sfx_campainha', 0.6)
        lines = wrap_text(txt[:self.chars], self.res.f_title, 820)
        y = (h // 2 - 90) if self.step == 4 else (h // 2 - len(lines) * 22)
        for l in lines:
            s = self.res.f_title.render(l, True, C_GOLD if self.step == 4 else C_TEXT)
            surf.blit(s, s.get_rect(center=(w // 2, y))); y += 44
        self.btn_open = self.btn_lock = None
        if self.step == 4 and self.chars >= len(txt):
            pt = (self.i18n.lang == 'pt')
            lbl1 = '1. Destrancar a porta para Razumíkhin' if pt else '1. Unlatch the door for Razumikhin'
            lbl2 = '2. Permanecer em silêncio e manter a porta trancada' if pt else '2. Remain silent and keep the door locked'
            self.btn_open = Button((w // 2 - 310, y + 26, 620, 46), lbl1, self.res.f_ui, fg=C_GOLD, align='center')
            self.btn_lock = Button((w // 2 - 310, y + 84, 620, 46), lbl2, self.res.f_ui, fg=C_SUSP, align='center')
            self.btn_open.draw(surf, mpos); self.btn_lock.draw(surf, mpos)
        else:
            hint = self.res.f_ui_sm.render(self.i18n.t('intro.next'), True, C_MUTED)
            surf.blit(hint, hint.get_rect(center=(w // 2, h - 60)))
    def click(self, ev):
        txt = self.i18n.t(f'intro.p{self.step}')
        if self.chars < len(txt): self.chars = len(txt); return None
        if self.step < 4:
            self.step += 1; self.chars = 0; self.char_tick = 0
            if self.step == 4: self.res.play_sfx('sfx_batida')
            return None
        if self.btn_open and self.btn_open.clicked(ev): self.res.play_sfx('sfx_porta_abre'); return 'OPEN'
        if self.btn_lock and self.btn_lock.clicked(ev): return 'LOCK'
        return None
