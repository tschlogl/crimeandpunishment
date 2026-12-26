"""Tela das cenas do livro: fundo, retratos de quem fala, texto escrito a maquina, escolhas e minigames."""
import math, pygame
import book
from mind import DATA
from mind_games import GAMES
from scene_games import MORE
from scene_stage import Stage, W, H, BAR
from ornament import rule
from search_rules import fx_text
from ui_widgets import C_GOLD, C_TEXT, C_MUTED, Button, wrap_text

ALL = {**GAMES, **MORE}
GO = (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE, pygame.K_ESCAPE)


class SceneView(Stage):
    def __init__(self, res, i18n): self.res, self.i18n, self.sc, self.fn, self.btns, self.faces, self.bgs, self.easy, self.game = res, i18n, None, None, [], {}, {}, False, None

    def open(self, state, sc, fn):
        self.sc, self.fn, self.q, self.cur, self.fx, self.cast = sc, fn, list(sc['steps']), None, {}, {'eu': None, 'npc': None}
        self.btns, self.held, self.game, self.voiced = [], False, None, 0; self.last = pygame.time.get_ticks(); self._go('TITLE'); self.res.play_sfx('sfx_pagina', 0.8)

    def L(self, v): return v[0 if self.i18n.lang == 'pt' else 1]
    def _go(self, st): self.stage, self.shown, self.t0 = st, 0.0, pygame.time.get_ticks()

    def _speak(self, g, st):
        """Voz gravada da fala, em ingles. Fala nova corta a anterior; sem arquivo ou com a opcao desligada, fica so o texto."""
        self.res.audio.hush(120); self.voiced = self.res.audio.say('voz/' + book.voice_id(st['who'], st['tx'][1]), g.cfg.sfx_vol) if g.cfg.voices else 0

    def next(self, g):
        while self.q:
            st = self.q.pop(0)
            if not book.ok(g.state, st['if']): continue
            self.cur = st
            if st['t'] == 'line':
                self.fx = book.apply(g, st['fx'])
                if st['who']: self.cast['eu' if st['who'] == 'eu' else 'npc'] = (st['who'], st['face'])
                self._go('LINE'); self._speak(g, st)
            elif st['t'] == 'choice':
                self.opts = [o for o in st['opts'] if book.ok(g.state, o['if'])]; self._go('CHOICE')
            else: self._go('RULES')
            return
        self.res.audio.hush(300); fn, self.fn = self.fn, None; g.mode = 'EXP'; fn()

    def pick(self, g, o):
        st = self.cur; self.res.play_sfx('sfx_pagina', 0.7); fx = book.apply(g, [t for t in o['fx'] if t != 'out']); rep = [dict(r) for r in o['reply']]
        if st['loop'] and not o['out']: self.q.insert(0, dict(st, opts=[x for x in st['opts'] if x is not o]))
        self.q[:0] = rep; self.next(g); self.fx = {**fx, **self.fx} if rep else fx

    def begin(self): self.game = ALL[self.cur['g']](self.res); self.game.cue = self.L((('Segure', 'Solte'), ('Hold', 'Let go'))); self.game.lang = 0 if self.i18n.lang == 'pt' else 1; self.game.easy = self.easy; self.game.setup(); self._go('GAME')
    def resolve(self, won): st = self.cur; self.q[:0] = [dict(x) for x in st['win' if won else 'lose']]; self.game = None

    def advance(self, g):
        if pygame.time.get_ticks() - self.t0 < 200: return
        if self.stage == 'TITLE': self.next(g)
        elif self.stage == 'RULES': self.begin()
        elif self.stage == 'LINE':
            if self.shown < len(self.L(self.cur['tx'])): self.shown = 9999
            else: self.next(g)

    def handle(self, g, ev):
        click = ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1; key = ev.type == pygame.KEYDOWN
        if click or (key and ev.key == pygame.K_SPACE): self.held = True
        elif ev.type == pygame.MOUSEBUTTONUP or (ev.type == pygame.KEYUP and ev.key == pygame.K_SPACE): self.held = False
        if self.stage == 'GAME':
            if click: self.game.click(ev.pos)
        elif self.stage == 'CHOICE':
            i = next((i for i, b in enumerate(self.btns) if b.clicked(ev)), ev.key - pygame.K_1 if key and pygame.K_1 <= ev.key <= pygame.K_9 else None)
            if i is not None and self.btns and i < len(self.opts): self.pick(g, self.opts[i])
        elif self.stage == 'RULES' and self.btns and (self.btns[0].clicked(ev) or key and ev.key == pygame.K_n):
            self.resolve(True); self.q[0] = dict(self.q[0], fx=[t for t in self.q[0]['fx'] if t[0] in '#']) if self.q else None; self.next(g)
        elif click or (key and ev.key in GO): self.advance(g)

    def tick(self, g, mpos):
        now = pygame.time.get_ticks(); dt = min(50, now - self.last); self.last = now; self.easy = g.cfg.easy_games
        if self.stage == 'LINE':
            old = self.shown; self.shown += dt / max(1, g.cfg.char_delay()) if g.cfg.char_delay() else 9999
            if old < len(self.L(self.cur['tx'])) and g.cfg.char_delay(): self.res.type_key(0.12 if self.voiced else 0.5)
        elif self.stage == 'GAME':
            self.game.tick(dt, mpos, self.held)
            if self.game.done: won = self.game.won; self.last_offer = int(getattr(self.game, 'offer', 0)); self.res.play_sfx('sfx_campainha' if won else 'sfx_batida', 0.6); self.resolve(won); self.next(g)

    def draw(self, surf, state, mpos):
        now = pygame.time.get_ticks(); R = self.res; t = (now - self.t0) / 1000.0; pt = self.i18n.lang == 'pt'; self._back(surf, now); self.btns = []; f = lambda s, d=0.7: int(255 * max(0.0, min(1.0, (t - s) / d)))
        if self.stage in ('LINE', 'CHOICE'):
            who = self.cur.get('who', '')
            for side, x in (('eu', 270), ('npc', 1010)):
                c = self.cast[side]
                if not c: continue
                im = self.portrait(c[0], c[1], c[0] != who and self.stage == 'LINE' and bool(who))
                if im: b = pygame.transform.scale(im, (im.get_width(), int(im.get_height() * (1 + 0.005 * math.sin(now / 420 + x))))); surf.blit(b, b.get_rect(midbottom=(x, 520)))
        for y in (0, H - BAR): pygame.draw.rect(surf, (0, 0, 0), (0, y, W, BAR))
        if self.stage == 'TITLE':
            v = pygame.Surface((W, H)); v.set_alpha(120); surf.blit(v, (0, 0)); self._line(surf, R.f_italic, self.L(self.sc['when']), 286, C_MUTED, f(0.1)); self._line(surf, R.f_big, self.L(self.sc['title']), 338, C_GOLD, f(0.4)); rule(surf, W // 2, 384, 300) if t > 0.8 else None
        elif self.stage == 'LINE':
            who = self.cur['who']; full = wrap_text(self.L(self.cur['tx']), R.f_read, 940); h = max(178, 74 + len(full) * 26 + (26 if self.fx else 0)); top = H - BAR - h; g = pygame.Surface((W, h + 40), pygame.SRCALPHA)
            for i in range(h + 40): pygame.draw.line(g, (8, 6, 6, min(236, i * 6)), (0, i), (W, i))
            surf.blit(g, (0, top - 40)); y = top + 8; left = int(self.shown); x = 170
            if who: n = R.f_title.render(self.L(book.WHO[who]), True, C_GOLD); surf.blit(n, (x, y - 8)); y += 32
            else: y += 12
            for l in full: s = (R.f_read if who else R.f_read_i).render(l[:max(0, left)], True, C_TEXT); surf.blit(s, (x, y)); left -= len(l) + 1; y += 26
            if self.fx and left > 0: surf.blit(R.f_ui_sm.render(fx_text(self.fx, pt), True, C_GOLD), (x, y + 4))
        elif self.stage == 'RULES':
            d = DATA['games'][self.cur['g']]; self._line(surf, R.f_title, self.L(d['name']), 290, C_GOLD)
            for i, l in enumerate(wrap_text(self.L(d['how']), R.f_text, 720)): self._line(surf, R.f_text, l, 340 + i * 30, C_TEXT)
            b = Button((W // 2 - 150, 500, 300, 40), 'Pular o minigame [N]' if pt else 'Skip the minigame [N]', R.f_ui_sm, fg=C_MUTED, align='center'); b.draw(surf, mpos); self.btns = [b]
        elif self.stage == 'GAME':
            surf.set_clip((0, BAR, W, H - 2 * BAR)); self.game.draw(surf, now); surf.set_clip(None); self._line(surf, R.f_sub, self.L(DATA['games'][self.cur['g']]['how']), 612, C_MUTED); self._line(surf, R.f_ui, f'{max(0, self.game.secs - self.game.t):.0f}', 72, C_GOLD)
        else:
            n = len(self.opts); y0 = H - BAR - 18 - n * 48; v = pygame.Surface((W, n * 48 + 60), pygame.SRCALPHA)
            for i in range(v.get_height()): pygame.draw.line(v, (8, 6, 6, min(228, i * 5)), (0, i), (W, i))
            surf.blit(v, (0, y0 - 42))
            for i, o in enumerate(self.opts): b = Button((W // 2 - 400, y0 + i * 48, 800, 42), f"{i + 1}. {self.L(o['tx'])}", R.f_ui, fg=C_TEXT, align='center'); b.draw(surf, mpos); self.btns.append(b)
        done = self.stage != 'LINE' or self.shown >= len(self.L(self.cur['tx']))
        if self.stage in ('TITLE', 'LINE', 'RULES') and done and (now // 600) % 2 and t > 0.6: self._line(surf, R.f_ui_sm, self.i18n.t('intro.next'), H - 24, C_MUTED)
