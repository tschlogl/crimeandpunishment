import json, pygame
from game_state import BASE, GameState, npc_label
from rpg_checks import check_chance, tone_label, TONE_MAP
from portrait_fx import PortraitFX
from psyche import pick_lines
from hud_fx import thread
from ui_widgets import C_GOLD, C_TEXT, C_MUTED, C_SUSP, Button, wrap_text, art_icon

W, H = 1280, 720
FAMILY = {'pride': (195, 125, 235), 'rationalism': (115, 180, 235), 'empathy': (105, 215, 145), 'guilt': (150, 165, 235), 'paranoia': (235, 165, 75)}
EMO_COL = {'raiva': (235, 90, 90), 'preocupado': (235, 175, 85), 'desconfiado': (235, 130, 80), 'triste': (120, 165, 225), 'aliviado': (105, 215, 145)}


def tone_col(tone): return (235, 90, 90) if tone in ('HOSTILE', 'ACCUSATORY') else FAMILY[TONE_MAP.get(tone, ('rationalism',))[0]]


def draw_pill(surf, font, text, x, y, col):
    ts = font.render(text, True, col); pw, ph = ts.get_width() + 18, ts.get_height() + 6
    bg = pygame.Surface((pw, ph), pygame.SRCALPHA); pygame.draw.rect(bg, (col[0]//6, col[1]//6, col[2]//6, 210), (0, 0, pw, ph), border_radius=ph//2)
    pygame.draw.rect(bg, (*col, 190), (0, 0, pw, ph), 1, border_radius=ph//2); surf.blit(bg, (x, y)); surf.blit(ts, (x + 9, y + 3)); return pw


class DialogueView:
    def __init__(self, res, i18n):
        self.res, self.i18n, self.npc, self.emotion, self.history = res, i18n, None, 'neutro', []
        self.input_txt = ''; self.waiting = self.ended = False; self.scroll = 0; self.turns_used, self.max_turns = 0, 4
        self.prompt_btns = []; self.btn_send = None; self.fx = PortraitFX(res); self.check = None; self.shown = 0.0; self.tick = self.blip = 0; self.delay = 24
        self.prompts = json.loads((BASE / 'data' / 'dialogue_prompts.json').read_text(encoding='utf-8'))
        self.beats = json.loads((BASE / 'data' / 'dialogue_beats.json').read_text(encoding='utf-8'))
        self.top_grad, self.grad = pygame.Surface((W, 215), pygame.SRCALPHA), pygame.Surface((W, 330), pygame.SRCALPHA)
        for y in range(215): pygame.draw.line(self.top_grad, (10, 9, 8, int(238 * (1.0 - y / 215.0) ** 1.1)), (0, y), (W, y))
        for y in range(330): pygame.draw.line(self.grad, (10, 9, 8, int(248 * (y / 330.0) ** 0.8)), (0, y), (W, y))

    def start(self, npc, greeting, used=0, seed=0, extra=False):
        self.npc, self.emotion, self.history, self.input_txt = npc, 'neutro', [{'role': 'assistant', 'content': greeting}], ''
        self.waiting = self.ended = False; self.scroll = 0; self.turns_used, self.max_turns = used, max(5 if extra else 4, used + 1); self.seed = seed; self.check = None; self.used_opts = set(); self.speak(); self.fx.reset(npc, 'neutro')

    def speak(self): self.shown, self.tick = 0.0, pygame.time.get_ticks()
    def receive(self, txt, emo, eff): self.history.append({'role': 'assistant', 'content': txt}); self.emotion = emo; self.fx.set_emotion(emo); self.waiting = False; self.scroll = 0; self.speak()
    def show_check(self, ok, pct): self.check = (ok, pct, pygame.time.get_ticks()); self.res.play_sfx('sfx_item' if ok else 'sfx_porta', 0.5)
    def talking(self): return not self.waiting and self.history[-1]['role'] == 'assistant' and self.shown < len(self.history[-1]['content'])
    def finish_line(self): self.shown = float(len(self.history[-1]['content']))

    def get_opts(self, state):
        """Quatro falas: as do interlocutor mais as da voz que domina a mente. Quanto mais forte o traco, mais linhas ele ocupa."""
        lang, day = self.i18n.lang, state.day; npc = self.npc or ''
        v = next((v for k, v in self.prompts.items() if k in npc), self.prompts['default']); pre = 'early_' if 'Sonya' in npc and day <= 2 else ''
        opening = list(zip(v[pre + lang], v[pre + 'tones'])); pool = [(o[lang], o['tone']) for k, b in self.beats.items() if k in npc for o in b['opts']]; r = (day - 1) % max(1, len(pool)); rot = pool[r:] + pool[:r]
        return pick_lines(state, opening + rot if self.turns_used == 0 else rot + opening, self.used_opts, lang, self.seed + self.turns_used)

    def _text(self, surf, font, s, x, y, col): surf.blit(font.render(s, True, (8, 7, 6)), (x + 1, y + 1)); surf.blit(font.render(s, True, col), (x, y))

    def _advance(self):
        now = pygame.time.get_ticks()
        if self.talking():
            if self.delay <= 0: self.finish_line()
            else: self.shown += (now - self.tick) / self.delay
            self.res.type_key(0.7)
        self.tick = now

    def draw(self, surf, mpos, state, light=(255, 255, 255), specials=()):
        self._advance(); pt = self.i18n.lang == 'pt'; now = pygame.time.get_ticks()
        self.fx.draw(surf, 960, H, light, self.talking(), self.waiting)
        surf.blit(self.top_grad, (0, 60)); surf.blit(self.grad, (0, H - 330)); tx, ty, tw = 60, 74, 1160
        ns = self.res.f_title.render(npc_label(self.npc, self.i18n.lang == 'pt'), True, C_GOLD); surf.blit(ns, (tx, ty))
        pw = draw_pill(surf, self.res.f_ui_sm, self.i18n.t(f'emo.{self.emotion}'), tx + 16 + ns.get_width(), ty + 5, EMO_COL.get(self.emotion, (218, 190, 115)))
        rel = state.relations.get(self.npc, {'fam': 15}); bx = tx + 44 + ns.get_width() + pw; art_icon(surf, self.res, 'vinculo', bx, ty + 17, 32); thread(surf, bx + 24, ty + 13, 110, rel['fam']); surf.blit(self.res.f_ui_sm.render(f"{'Vínculo' if pt else 'Bond'} {rel['fam']}%", True, (226, 170, 150)), (bx + 146, ty + 6))
        tl = self.res.f_ui_sm.render(f"{'Rodada' if pt else 'Beat'} {self.turns_used}/{self.max_turns}", True, C_MUTED); surf.blit(tl, (tx + tw - tl.get_width(), ty + 8))
        lines = []
        for i, msg in enumerate(self.history):
            me = msg['role'] == 'user'; txt = ('Raskólnikov: ' if pt else 'Raskolnikov: ') + msg['content'] if me else msg['content']
            left = int(self.shown) if i == len(self.history) - 1 and not me else 10 ** 6
            for l in wrap_text(txt, self.res.f_text, tw): lines.append((l[:max(0, left)], C_GOLD if me else C_TEXT)); left -= len(l) + 1
        if self.waiting: lines.append((('...' if (now // 350) % 3 == 2 else '.' * (1 + (now // 350) % 3)), C_MUTED))
        while lines and not lines[-1][0]: lines.pop()
        msc = max(0, len(lines) - 4); self.scroll = max(0, min(self.scroll, msc)); yf = ty + 38
        for l, col in lines[max(0, len(lines) - 4 - self.scroll):len(lines) - self.scroll]: self._text(surf, self.res.f_text, l, tx, yf, col); yf += 26
        self._draw_check(surf, now, pt); self.prompt_btns = []
        if self.ended and not self.waiting:
            if not self.talking(): self._row(surf, mpos, 1, H - 112, f"{self.npc} {'se retira. (Continuar)' if pt else 'takes leave. (Continue)'}", 'NPC_LEFT', 'EXIT', C_GOLD)
            self.btn_send = None; return
        if not self.waiting and not self.talking():
            rows = [(t, t, tn, tone_col(tn) if vo else C_GOLD) for t, tn, vo in (self.get_opts(state) if getattr(self, 'show_hints', True) else [])]
            rows += [(lbl, act, 'SPECIAL', (240, 214, 170)) for act, lbl in specials] + [('Encerrar conversa' if pt else 'End conversation', 'EXIT_CHAT', 'EXIT', C_SUSP)]; yo = H - (66 if getattr(self, 'own_words', True) else 26) - 31 * len(rows)
            for i, (lbl, act, tn, col) in enumerate(rows): self._row(surf, mpos, i + 1, yo, lbl, act, tn, col, state); yo += 31
        self.btn_send = None
        if getattr(self, 'own_words', True): self._input(surf, mpos, pt, now)

    def _row(self, surf, mpos, n, y, lbl, act, tone, col, state=None):
        r = pygame.Rect(60, y, 780, 29); hov = r.collidepoint(mpos); x = 60 + (8 if hov else 0); s = f'{n}. {lbl}'; pt = self.i18n.lang == 'pt'
        if hov: pygame.draw.line(surf, col, (54, y + 5), (54, y + 24), 2)
        self._text(surf, self.res.f_sub, s, x, y + 3, tuple(min(255, c + 34) for c in col) if hov else col); self.prompt_btns.append((act, tone, r))
        if tone in ('EXIT', 'SPECIAL') or not getattr(self, 'show_tags', True): return
        k, v = GameState.tone_info(None, tone); tag = f'{tone_label(tone, pt)}  {check_chance(state, self.npc, tone)}%'
        if hov: tag += f"  (+{v}% {self.i18n.t('prof.' + k).split('&')[0].strip().title()})"
        draw_pill(surf, self.res.f_ui_sm, tag, x + self.res.f_sub.size(s)[0] + 12, y + 2, tone_col(tone))

    def _draw_check(self, surf, now, pt):
        if not self.check or now - self.check[2] > 2400: return
        ok, pct, t0 = self.check; k = (now - t0) / 2400.0; roll = k < 0.22; col = C_GOLD if roll else ((120, 215, 145) if ok else (235, 105, 95))
        word = f'{(now * 7) % 100:02d}' if roll else (('CONVINCENTE' if ok else 'SOOU FALSO') if pt else ('CONVINCING' if ok else 'RANG FALSE'))
        s = self.res.f_title.render(f'{word}   {pct}%', True, col); a = int(255 * min(1, (1 - k) * 3)); box = pygame.Surface((s.get_width() + 48, 48), pygame.SRCALPHA)
        pygame.draw.rect(box, (14, 12, 10, 225), box.get_rect(), border_radius=8); pygame.draw.rect(box, col, box.get_rect(), 1, border_radius=8); box.blit(s, (24, 6)); box.set_alpha(a); surf.blit(box, (60, 330 - int(14 * k)))

    def _input(self, surf, mpos, pt, now):
        ix, iy, iw, ih = 60, H - 52, 1028, 36; pygame.draw.rect(surf, (18, 16, 14), (ix, iy, iw, ih), border_radius=8); pygame.draw.rect(surf, C_MUTED if self.waiting else C_GOLD, (ix, iy, iw, ih), 1, border_radius=8)
        read = getattr(self, 'read', None); lbl, room = '', iw - 28
        if read and now - read[1] < 9000: lbl = ('LIDO COMO: ' if pt else 'READ AS: ') + tone_label(read[0], pt)
        if lbl: pw = self.res.f_ui_sm.size(lbl)[0] + 18; draw_pill(surf, self.res.f_ui_sm, lbl, ix + iw - pw - 8, iy + 6, C_GOLD); room -= pw + 12
        cur = '|' if not self.waiting and (now // 500) % 2 == 0 else ''; txt = self.input_txt + cur if self.input_txt else (self.i18n.t('chat.thinking') if self.waiting else cur + ' ' + self.i18n.t('chat.placeholder'))
        while self.res.f_sub.size(txt)[0] > room: txt = txt[1:]
        surf.blit(self.res.f_sub.render(txt, True, C_TEXT if self.input_txt else C_MUTED), (ix + 14, iy + 7))
        self.btn_send = Button((ix + iw + 12, iy, 120, ih), self.i18n.t('btn.send'), self.res.f_ui, fg=C_MUTED if self.waiting else C_GOLD, align='center'); self.btn_send.draw(surf, mpos)
