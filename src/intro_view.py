import pygame
from ui_widgets import C_GOLD, C_TEXT, C_MUTED, wrap_text
class IntroView:
    def __init__(self, res, i18n):
        self.res, self.i18n, self.step, self.chars, self.tick = res, i18n, 1, 0, 0
    def start(self):
        self.step, self.chars, self.tick, self.char_tick = 1, 0, 0, 0
    def draw(self, surf):
        w, h = surf.get_size(); surf.fill((12, 10, 10))
        txt = self.i18n.t(f'intro.p{self.step}')
        now = pygame.time.get_ticks()
        if self.chars < len(txt) and now - self.char_tick >= 45:
            self.char_tick = now; self.chars += 1
            if pygame.time.get_ticks() - self.tick > 95: self.tick = pygame.time.get_ticks(); self.res.play_sfx('sfx_pena')
        lines = wrap_text(txt[:self.chars], self.res.f_title, 820)
        y = h // 2 - (len(lines) * 22)
        for l in lines:
            s = self.res.f_title.render(l, True, C_GOLD if self.step == 4 else C_TEXT)
            surf.blit(s, s.get_rect(center=(w // 2, y))); y += 44
        hint = self.res.f_ui_sm.render(self.i18n.t('intro.next'), True, C_MUTED)
        surf.blit(hint, hint.get_rect(center=(w // 2, h - 60)))
    def click(self):
        txt = self.i18n.t(f'intro.p{self.step}')
        if self.chars < len(txt): self.chars = len(txt); return False
        if self.step < 4:
            self.step += 1; self.chars = 0; self.char_tick = 0
            if self.step == 4: self.res.play_sfx('sfx_porta')
            return False
        return True
