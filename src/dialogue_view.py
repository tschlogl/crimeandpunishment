import json, sys, pygame
from pathlib import Path
from game_state import CHARS_DIR, match_asset
from ui_widgets import C_GOLD, C_TEXT, C_MUTED, C_SUSP, Button, wrap_text
BASE = Path(sys._MEIPASS) if getattr(sys, 'frozen', False) else Path(__file__).resolve().parent.parent
W, H = 1280, 720
PILL_COLS = {'HOSTILE':(235,90,90),'ANGRY':(235,90,90),'IRRITADO':(235,90,90),'ACCUSATORY':(235,95,95),'PARANOID':(235,165,75),'ANXIOUS':(235,165,75),'WORRIED':(235,175,85),'PREOCUPADO':(235,175,85),'SUSPICIOUS':(235,130,80),'DESCONFIADO':(235,130,80),'DEFIANT':(195,125,235),'FATALISTIC':(180,120,220),'EMPATHIC':(105,215,145),'PLEADING':(115,210,160),'CONCERNED':(115,205,165),'RATIONAL':(115,180,235),'PHILOSOPHICAL':(135,185,240),'POLITE':(125,195,220),'SAD':(120,165,225),'TRISTE':(120,165,225)}
def draw_pill(surf, font, text, x, y, col):
    ts = font.render(text, True, col); pw, ph = ts.get_width() + 18, ts.get_height() + 6
    bg = pygame.Surface((pw, ph), pygame.SRCALPHA); pygame.draw.rect(bg, (col[0]//6, col[1]//6, col[2]//6, 210), (0,0,pw,ph), border_radius=ph//2)
    pygame.draw.rect(bg, (*col, 190), (0,0,pw,ph), 1, border_radius=ph//2); surf.blit(bg, (x, y)); surf.blit(ts, (x + 9, y + 3))
class DialogueView:
    def __init__(self, res, i18n):
        self.res, self.i18n, self.npc, self.emotion, self.history = res, i18n, None, 'neutro', []
        self.last_line = self.input_txt = ''; self.waiting = False; self.enter_ts = self.scroll = 0; self.prompt_btns = []
        self.btn_send = None
        self.prompts = json.loads((BASE / 'data' / 'dialogue_prompts.json').read_text(encoding='utf-8'))
        self.top_grad = pygame.Surface((W, 215), pygame.SRCALPHA)
        for y in range(215): pygame.draw.line(self.top_grad, (10, 9, 8, int(238 * (1.0 - y / 215.0)**1.3)), (0, y), (W, y))
        self.grad = pygame.Surface((W, 275), pygame.SRCALPHA)
        for y in range(275): pygame.draw.line(self.grad, (10, 9, 8, int(248 * (y / 275.0)**1.05)), (0, y), (W, y))
    def start(self, npc, greeting):
        self.npc, self.emotion, self.history, self.last_line, self.input_txt, self.waiting, self.enter_ts, self.scroll = npc, 'neutro', [{'role':'assistant','content':greeting}], greeting, '', False, pygame.time.get_ticks(), 0
    def get_opts(self):
        for k, v in self.prompts.items():
            if k in (self.npc or ''): return v.get(self.i18n.lang, []), v.get('tones', [])
        d = self.prompts.get('default', {}); return d.get(self.i18n.lang, []), d.get('tones', [])
    def draw(self, surf, mpos):
        folder = match_asset(CHARS_DIR, self.npc or '', 'razumikhin'); spr = None
        for sfx in [self.emotion, 'neutro', 'preocupado', 'corpo']:
            spr = self.res.image(f'personagens/{folder}/{folder}_{sfx}.png', (490, 560), True)
            if spr: break
        if spr:
            t = min(1.0, (pygame.time.get_ticks() - self.enter_ts) / 400.0); ease = 1.0 - (1.0 - t) ** 3
            surf.blit(spr, spr.get_rect(midbottom=(W//2, H + 12 + int(42*(1-ease)))))
        surf.blit(self.top_grad, (0, 60))
        tx, ty, tw = 80, 74, 1120
        ns = self.res.f_title.render(self.npc or '', True, C_GOLD); surf.blit(ns, (tx, ty))
        emo_lbl = self.i18n.t(f'emo.{self.emotion}') if f'emo.{self.emotion}' in self.i18n.strings else self.emotion.upper()
        draw_pill(surf, self.res.f_ui_sm, emo_lbl, tx + 16 + ns.get_width(), ty + 5, PILL_COLS.get(emo_lbl, (218, 190, 115)))
        all_lines = []
        for msg in self.history:
            who = 'Raskolnikov: ' if msg['role']=='user' else ''
            col = C_GOLD if msg['role']=='user' else C_TEXT
            for l in wrap_text(who + msg['content'], self.res.f_text, tw): all_lines.append((l, col))
        if self.waiting:
            dots = '.' * (1 + (pygame.time.get_ticks() // 350) % 3)
            wait_msg = f'{self.npc} is thinking{dots}' if self.i18n.lang == 'en' else f'{self.npc} está pensando{dots}'
            all_lines.append((wait_msg, C_MUTED))
        max_sc = max(0, len(all_lines) - 3); self.scroll = max(0, min(self.scroll, max_sc))
        vis = all_lines[max(0, len(all_lines)-3-self.scroll) : len(all_lines)-self.scroll]; yf = ty + 38
        for l, col in vis:
            shd = self.res.f_text.render(l, True, (8, 7, 6)); surf.blit(shd, (tx + 1, yf + 1))
            surf.blit(self.res.f_text.render(l, True, col), (tx, yf)); yf += 26
        if max_sc > 0: sh = self.res.f_ui_sm.render(f'Wheel ({self.scroll}/{max_sc})', True, C_MUTED); surf.blit(sh, (tx+tw-sh.get_width(), ty+6))
        surf.blit(self.grad, (0, H - 275)); self.prompt_btns = []
        hints_on = (not self.waiting and getattr(self, 'show_hints', True)); tags_on = getattr(self, 'show_tags', True)
        cx, cw = 80, 1120
        if hints_on:
            opts, tones = self.get_opts(); yo = H - 196
            for i, txt in enumerate(opts[:3]):
                r = pygame.Rect(cx, yo, cw, 28); hov = r.collidepoint(mpos); ox = cx + (8 if hov else 0)
                s_opt = self.res.f_sub.render(f'{i+1}. {txt}', True, (255,235,175) if hov else C_GOLD)
                surf.blit(s_opt, (ox, yo + 3)); tn = tones[i] if i < len(tones) else 'NEUTRAL'
                if tags_on: draw_pill(surf, self.res.f_ui_sm, tn, ox + s_opt.get_width() + 12, yo + 1, PILL_COLS.get(tn, C_GOLD))
                self.prompt_btns.append((txt, tn, r)); yo += 31
            end_lbl = 'End conversation' if self.i18n.lang == 'en' else 'Encerrar conversa'
            r4 = pygame.Rect(cx, yo, cw, 28); hov4 = r4.collidepoint(mpos); ox4 = cx + (8 if hov4 else 0)
            surf.blit(self.res.f_sub.render(f'4. {end_lbl}', True, (245,145,135) if hov4 else C_SUSP), (ox4, yo + 3))
            self.prompt_btns.append(('EXIT_CHAT', 'EXIT', r4))
        ix, iy, iw, ih = cx, H - 52, cw - 120, 36; pygame.draw.rect(surf, (18,16,14,235), (ix,iy,iw,ih), border_radius=8)
        pygame.draw.rect(surf, C_GOLD if not self.waiting else C_MUTED, (ix,iy,iw,ih), 1, border_radius=8)
        cur = '|' if (not self.waiting and (pygame.time.get_ticks()//500)%2==0) else ''
        txt = (self.input_txt + cur) if self.input_txt else (cur + ' ' + self.i18n.t('chat.placeholder') if not self.waiting else self.i18n.t('chat.thinking'))
        surf.blit(self.res.f_sub.render(txt[-95:], True, C_TEXT if self.input_txt else C_MUTED), (ix+14, iy+7))
        self.btn_send = Button((ix+iw+12, iy, 108, ih), self.i18n.t('btn.send'), self.res.f_ui, fg=C_GOLD, align='center'); self.btn_send.draw(surf, mpos)
