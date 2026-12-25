"""Passagens narradas entre os dias: a paisagem corre em camadas enquanto o narrador conta o que o jogador nao viu (data/journeys.json)."""
import json, pygame
from game_state import BASE
from journey_land import Land, W, TOP, BOT
from ui_widgets import C_TEXT, C_MUTED, wrap_text

DATA = json.loads((BASE / 'data' / 'journeys.json').read_text(encoding='utf-8'))
NEXT = (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE)
IN, OUT, GAP = 1100, 700, 900


class JourneyView:
    def __init__(self, res, i18n): self.res, self.i18n, self.key, self.fn, self.land = res, i18n, None, None, None

    def play(self, g, key, fn):
        """Mostra a passagem e chama fn no fim (ou logo que o jogador pular)."""
        self.key, self.fn, self.voice = key, fn, g.cfg.narrator; d = DATA[key]; self.land = Land(self.res, d['kind'], d['sky'], d['weather'], list(DATA).index(key))
        self.lines, self.i, self.t0, self.closing = d['lines'], -1, pygame.time.get_ticks(), 0; self.vol = g.cfg.sfx_vol; g.mode = 'DAWN'

    def on(self): return self.fn is not None

    def _say(self, i):
        self.i, self.tl = i, pygame.time.get_ticks(); self.dur = 1500 + 62 * len(self.lines[i][self.i18n.lang])
        n = self.res.audio.say(f'{self.key}_{i}', self.vol) if self.voice else 0
        if n: self.dur = n + GAP

    def _next(self):
        if self.i + 1 < len(self.lines): self._say(self.i + 1)
        elif not self.closing: self.closing = pygame.time.get_ticks(); self.res.audio.hush(500)

    def stop(self): fn, self.fn, self.land = self.fn, None, None; self.res.audio.hush(300); fn()

    def handle(self, g, ev):
        if ev.type == pygame.KEYDOWN and ev.key == pygame.K_ESCAPE: self.stop()
        elif (ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1 or ev.type == pygame.KEYDOWN and ev.key in NEXT) and pygame.time.get_ticks() - self.t0 > 500: self._next()

    def draw(self, surf):
        now = pygame.time.get_ticks()
        if self.closing and now - self.closing >= OUT: self.stop(); return
        if self.i < 0 and now - self.t0 > IN: self._say(0)
        elif self.i >= 0 and not self.closing and now - self.tl > self.dur: self._next()
        surf.fill((0, 0, 0)); self.land.draw(surf, (now - self.t0) / 1000.0)
        if self.i >= 0:
            ls = wrap_text(self.lines[self.i][self.i18n.lang], self.res.f_text, 1010); a = int(255 * min(1.0, (now - self.tl) / 450)); y = (BOT + 720) // 2 - len(ls) * 15 - 6
            for k, l in enumerate(ls): s = self.res.f_text.render(l, True, C_TEXT); s.set_alpha(a); surf.blit(s, s.get_rect(midtop=(W // 2, y + k * 30)))
        s = self.res.f_ui_sm.render(self.i18n.t('jrn.skip'), True, C_MUTED); surf.blit(s, (W - s.get_width() - 24, (TOP - s.get_height()) // 2))
        k = 1 - (now - self.t0) / IN if now - self.t0 < IN else (now - self.closing) / OUT if self.closing else 0
        if k > 0: v = pygame.Surface((W, 720)); v.set_alpha(int(255 * min(1.0, k))); surf.blit(v, (0, 0))
