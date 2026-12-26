"""Noites sozinho e ataques de panico: texto, prova, resultado e escolha. Conteudo em data/nights.json e data/mind.json."""
import math, pygame
from game_state import SCENES
from book import award
from mind import DATA, LABEL, settle
from skills import gain
from mind_games import GAMES
from ornament import rule
from portrait_fx import feather
from search_rules import fx_text
from ui_widgets import C_GOLD, C_TEXT, C_MUTED, C_SUSP, C_REDEMP, Button, wrap_text

W, H = 1280, 720
GO = (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE, pygame.K_ESCAPE)


class NightView:
    def __init__(self, res, i18n): self.res, self.i18n, self.n, self.fn, self.btns, self.bg, self.faces = res, i18n, None, None, [], None, {}

    def open(self, night, fn, prefix=None):
        """fn roda quando a cena termina (amanhecer, ou voltar a exploracao)."""
        self.n, self.fn, self.stage, self.i, self.game, self.choice, self.bg, self.held, self.btns = night, fn, 'TITLE', 0, None, None, None, False, []
        self.pre = [prefix] if prefix else []; self.t0 = self.last = pygame.time.get_ticks(); self.shown = 0.0; self.beat = 0; self.res.play_sfx('sfx_madeira', 0.9)

    def L(self, v): return v[0 if self.i18n.lang == 'pt' else 1]
    def _go(self, stage): self.stage, self.i, self.shown, self.t0 = stage, 0, 0.0, pygame.time.get_ticks()

    def face(self):
        """Rosto de Raskolnikov: o medo da noite, o alivio ou a queda depois da prova, e o cansaco no fim."""
        if self.stage == 'BEATS': return self.n.get('face') or self.n['emo'] if self.i or self.n['emo'] == 'panico' else 'exausto'
        if self.stage == 'RESULT' and not self.game.won: return {'medo': 'panico', 'paranoia': 'panico'}.get(self.n['emo'], 'choro')
        if self.stage == 'AFTER': return 'exausto' if self.game.won else 'choro'
        return self.n['emo'] if self.stage == 'CHOICE' else 'exausto'

    def portrait(self, face):
        k = (face, self.n['emo'])
        if k not in self.faces:
            img = self.res.image(f'personagens/raskolnikov/raskolnikov_sem_chapeu_{face}.png', (430, 520), True); im = feather(img.copy()) if img else None
            if im: im.fill((*self.n['skin'], 255), special_flags=pygame.BLEND_RGBA_MULT)
            self.faces[k] = im
        return self.faces[k]

    def texts(self):
        if self.stage == 'BEATS': return [self.L(t) for t in self.pre + self.n['beats']]
        if self.stage == 'RESULT': return [self.L(self.n['win' if self.game.won else 'lose'])]
        if self.stage == 'AFTER': return [self.L(self.choice['text'])]
        return ['']

    def advance(self, g):
        """Clique ou Enter: completa a linha, passa a proxima, ou muda de fase."""
        now = pygame.time.get_ticks()
        if now - self.t0 < 250: return
        if self.stage == 'TITLE': self._go('BEATS'); return
        if self.stage == 'RULES': self.game = GAMES[self.n['game']](self.res); self.game.cue = self.L((('Segure', 'Solte'), ('Hold', 'Let go'))); self.game.easy = g.cfg.easy_games; self._go('GAME'); return
        if self.stage not in ('BEATS', 'RESULT', 'AFTER'): return
        tx = self.texts()
        if self.shown < len(tx[self.i]): self.shown = 9999; return
        if self.i < len(tx) - 1: self.i += 1; self.shown = 0.0; self.t0 = now; return
        if self.stage == 'AFTER': fn, self.fn = self.fn, None; g.mode = 'EXP'; fn(); return
        self._go('RULES' if self.stage == 'BEATS' else 'CHOICE')

    def handle(self, g, ev):
        click = ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1; key = ev.type == pygame.KEYDOWN
        if click or (key and ev.key == pygame.K_SPACE): self.held = True
        elif ev.type == pygame.MOUSEBUTTONUP or (ev.type == pygame.KEYUP and ev.key == pygame.K_SPACE): self.held = False
        if self.stage == 'GAME': return
        if self.stage == 'CHOICE':
            i = next((i for i, b in enumerate(self.btns) if b.clicked(ev)), ev.key - pygame.K_1 if key and pygame.K_1 <= ev.key < pygame.K_1 + len(self.btns) else None)
            if i is not None and self.btns: self.choice = self.n['choices'][i]; self.fx = settle(g.state, self.n, self.game.won, self.choice); self.res.play_sfx('sfx_pagina'); gain(g, 'night'); award(g, self.n['ach']) if self.n.get('ach') else None; self._go('AFTER')
        elif click or (key and ev.key in GO): self.advance(g)

    def tick(self, mpos):
        now = pygame.time.get_ticks(); dt = min(50, now - self.last); self.last = now; self.shown += dt / 26.0
        if self.stage == 'GAME':
            self.game.tick(dt, mpos, self.held)
            if self.game.done: self.res.play_sfx('sfx_expira' if self.game.won else 'sfx_grito', 0.8); self._go('RESULT')
        gap = {'panico': 560, 'medo': 900, 'paranoia': 800, 'vertigem': 1050}[self.n['emo']]
        if now // gap != self.beat and self.stage != 'AFTER': self.beat = now // gap; self.res.play_sfx('sfx_coracao', 0.55 if self.stage == 'GAME' else 0.35)

    def _back(self, surf, now, soft):
        if self.bg is None: b = pygame.image.load(str(self.res.path('cenarios/' + SCENES[self.n['bg']]))).convert(); self.bg = pygame.transform.smoothscale(b, (W + 120, H + 68)); self.bg.fill(self.n['tint'], special_flags=pygame.BLEND_RGB_MULT)
        a = 0.35 if soft else 1.0; k = {'vertigem': 26, 'panico': 9, 'medo': 5, 'paranoia': 7}[self.n['emo']] * a; t = now / 1000.0; x, y = -60 + k * math.sin(t * 0.9), -34 + k * 0.6 * math.cos(t * 0.7); surf.blit(self.bg, (x, y)); self.bg.set_alpha(96); surf.blit(self.bg, (x + k * 1.6 * math.sin(t * 1.3), y + k * math.cos(t * 1.1))); self.bg.set_alpha(None)
        if self.stage == 'GAME': v = pygame.Surface((W, H)); v.set_alpha(150); surf.blit(v, (0, 0))

    def _line(self, surf, font, txt, y, col, a=255):
        for o, c in ((2, (4, 3, 3)), (0, col)): s = font.render(txt, True, c); s.set_alpha(a); surf.blit(s, s.get_rect(center=(W // 2 + o, y + o)))

    def draw(self, surf, state, mpos, fx, soft=False):
        now = pygame.time.get_ticks(); n = self.n; R = self.res; self._back(surf, now, soft); t = (now - self.t0) / 1000.0; self.btns = []; pt = self.i18n.lang == 'pt'; f = lambda s, d=0.8: int(255 * max(0.0, min(1.0, (t - s) / d)))
        if self.stage not in ('TITLE', 'GAME', 'RULES'):
            img = self.portrait(self.face())
            if img: im = pygame.transform.scale(img, (img.get_width(), int(img.get_height() * (1 + 0.006 * math.sin(now / 330))))); surf.blit(im, im.get_rect(midbottom=(W // 2 + int(2 * math.sin(now / 47)) * (n['emo'] == 'panico'), 520)))
        fx.night(surf, n['emo'], now, 1.0 if self.stage == 'GAME' else 0.6, soft)
        bar = 64; pygame.draw.rect(surf, (0, 0, 0), (0, 0, W, bar)); pygame.draw.rect(surf, (0, 0, 0), (0, H - bar, W, bar)); lab = LABEL[n['emo']]
        if self.stage == 'TITLE': self._line(surf, R.f_italic, self.L(n['when']), 286, C_MUTED, f(0.2)); self._line(surf, R.f_big, self.L(n['title']), 338, lab[2], f(0.6)); rule(surf, W // 2, 384, 300) if t > 1 else None
        elif self.stage in ('BEATS', 'RESULT', 'AFTER'):
            txt = self.texts()[self.i]; full = wrap_text(txt, R.f_text, 860); left = int(self.shown); g = pygame.Surface((W, 220), pygame.SRCALPHA)
            for i in range(220): pygame.draw.line(g, (4, 3, 4, min(230, i * 3)), (0, i), (W, i))
            surf.blit(g, (0, H - bar - 220)); y = 498
            for l in full: self._line(surf, R.f_text, l[:max(0, left)], y, C_TEXT); left -= len(l) + 1; y += 30
            if self.stage == 'AFTER' and left > 0:
                for d in self.fx: self._line(surf, R.f_sub, fx_text(d, pt), y + 4, C_GOLD); y += 24
        elif self.stage == 'RULES':
            self._line(surf, R.f_title, self.L(DATA['games'][n['game']]['name']), 300, lab[2])
            for i, l in enumerate(wrap_text(self.L(DATA['games'][n['game']]['how']), R.f_text, 720)): self._line(surf, R.f_text, l, 350 + i * 30, C_TEXT)
        elif self.stage == 'GAME': surf.set_clip((0, bar, W, H - 2 * bar)); self.game.draw(surf, now); surf.set_clip(None); self._line(surf, R.f_sub, self.L(DATA['games'][n['game']]['how']), 596, C_MUTED); self._line(surf, R.f_ui, f'{max(0, self.game.secs - self.game.t):.0f}', 84, C_GOLD)
        elif self.stage == 'CHOICE':
            for i, c in enumerate(n['choices']): b = Button((W // 2 - 330, 500 + i * 50, 660, 42), f"{i + 1}. {self.L(c['label'])}", R.f_ui, fg=C_TEXT, align='center'); b.draw(surf, mpos); self.btns.append(b)
        if self.stage in ('TITLE', 'BEATS', 'RESULT', 'AFTER', 'RULES') and (now // 600) % 2 and t > 0.8: self._line(surf, R.f_ui_sm, self.i18n.t('intro.next'), H - 32, C_MUTED)
