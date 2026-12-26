"""Leitura dos jornais e da revista: papel envelhecido, titulos de epoca e as folhas guardadas ao lado."""
import random, pygame
import book, hub
from save_system import save_game
from search_rules import fx_text
from ornament import frame
from ui_widgets import C_GOLD, C_TEXT, C_MUTED, C_SUSP, Button, wrap_text, draw_panel

W, H = 1280, 720
INK, FADED = (40, 30, 24), (104, 84, 62)


class PressView:
    def __init__(self, res, i18n): self.res, self.i18n, self.sel, self.back, self.tabs, self.btn, self.scroll, self.bg, self.fx, self.tall = res, i18n, None, 'EXP', [], None, 0, None, {}, 0

    def open(self, s, pid=None, back='INV'): self.sel, self.back, self.scroll, self.fx = pid or (s.papers[-1] if s.papers else None), back, 0, {}

    def paper(self, w, h):
        if self.bg is None:
            self.bg = pygame.Surface((w, h)); self.bg.fill((212, 196, 160)); r = random.Random(4)
            for _ in range(2600): x, y = r.randint(0, w), r.randint(0, h); c = r.randint(-9, 7); pygame.draw.circle(self.bg, (206 + c, 189 + c, 152 + c), (x, y), r.randint(1, 5))
            for i in range(46): k = 46 - i; pygame.draw.rect(self.bg, (212 - k, 196 - k, 160 - int(k * 1.2)), (i, i, w - 2 * i, h - 2 * i), 1)
        return self.bg

    def draw(self, surf, s, mpos):
        v = pygame.Surface((W, H), pygame.SRCALPHA); v.fill((10, 9, 8, 228)); surf.blit(v, (0, 0)); pt = s.lang == 'pt'; i = 0 if pt else 1; R = self.res
        draw_panel(surf, (40, 40, 1200, 640), (22, 19, 16, 252)); frame(surf, (40, 40, 1200, 640)); surf.blit(R.f_title.render('LEITURAS' if pt else 'READING', True, C_GOLD), (76, 62)); self.tabs = []
        for k, p in enumerate([p for p in hub.PRESS if p['id'] in s.papers][-9:]):
            lbl = p['title'][i] if 'day' not in p else (f"Jornal, {6 + p['day']} de julho" if pt else f"Gazette, July {6 + p['day']}"); b = Button((72, 116 + k * 50, 250, 42), lbl.title() if 'day' not in p else lbl, R.f_ui_sm, fg=C_GOLD if p['id'] == self.sel else C_TEXT if p['id'] in s.papers_read else (236, 206, 130), align='center'); b.draw(surf, mpos); self.tabs.append((p['id'], b))
        self.btn = Button((72, 614, 250, 42), self.i18n.t('btn.back'), R.f_ui, fg=C_SUSP, align='center'); self.btn.draw(surf, mpos); q = pygame.Rect(350, 64, 862, 592); surf.blit(self.paper(q.w, q.h), q); p = next((p for p in hub.PRESS if p['id'] == self.sel), None)
        if not p:
            for j, l in enumerate(wrap_text('Você ainda não guardou nenhum jornal. Há um jornaleiro na praça Sennáia e outro na taberna.' if pt else 'You have not kept any newspapers yet. There is a newsboy in the Haymarket and another at the tavern.', R.f_text, 600)): t = R.f_text.render(l, True, FADED); surf.blit(t, t.get_rect(center=(q.centerx, 320 + j * 30)))
            return
        if p['id'] not in s.papers_read: s.papers_read.append(p['id']); self.fx = book.apply(type('G', (), {'state': s, 'res': R})(), p['fx']); save_game(s)
        t = R.f_big.render(p['title'][i], True, INK); surf.blit(t, t.get_rect(center=(q.centerx, q.y + 38))); d = R.f_press.render(p['date'][i], True, FADED); surf.blit(d, d.get_rect(center=(q.centerx, q.y + 72)))
        for y in (q.y + 86, q.y + 89): pygame.draw.line(surf, INK, (q.x + 34, y), (q.right - 34, y), 1)
        body = pygame.Rect(q.x + 38, q.y + 100, q.w - 76, q.h - 134); surf.set_clip(body); y = body.y - self.scroll
        for a in [a for a in p['arts'] if book.ok(s, a.get('if', ''))]:
            for l in wrap_text(a['h'][i], R.f_head, body.w): t = R.f_head.render(l, True, INK); surf.blit(t, t.get_rect(midtop=(body.centerx, y))); y += 30
            for l in wrap_text(a['b'][i], R.f_sub, body.w): surf.blit(R.f_sub.render(l, True, INK), (body.x, y)); y += 23
            pygame.draw.line(surf, FADED, (body.centerx - 60, y + 9), (body.centerx + 60, y + 9), 1); y += 20
        surf.set_clip(None); self.tall = max(0, y + self.scroll - body.bottom)
        if self.fx: t = R.f_ui_sm.render(fx_text(self.fx, pt), True, (120, 40, 30)); surf.blit(t, (q.x + 40, q.bottom - 28))
        if self.tall: t = R.f_ui_sm.render('Role para ler mais' if pt else 'Scroll to read more', True, FADED); surf.blit(t, (q.right - 40 - t.get_width(), q.bottom - 28))

    def handle(self, g, ev):
        if ev.type == pygame.MOUSEWHEEL: self.scroll = max(0, min(self.tall, self.scroll - ev.y * 40))
        elif ev.type == pygame.KEYDOWN and ev.key in (pygame.K_DOWN, pygame.K_UP): self.scroll = max(0, min(self.tall, self.scroll + (40 if ev.key == pygame.K_DOWN else -40)))
        if self.btn and self.btn.clicked(ev) or ev.type == pygame.KEYDOWN and ev.key == pygame.K_ESCAPE: g.mode = self.back; return
        for k, b in self.tabs:
            if b.clicked(ev): self.open(g.state, k, self.back); g.res.play_sfx('sfx_pagina')
