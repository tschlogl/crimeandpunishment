import json, sys, pygame
from pathlib import Path
from game_state import CHARS_DIR, match_asset, GameState
from rpg_checks import check_chance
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
        self.res, self.i18n, self.npc, self.emotion, self.history = res, i18n, None, 'neutro', list()
        self.last_line = self.input_txt = ''; self.waiting = self.ended = False; self.enter_ts = self.scroll = 0
        self.turns_used, self.max_turns = 0, 4; self.dyn_opts, self.dyn_tones = list(), list(); self.prompt_btns = list(); self.btn_send = None
        self.prompts = json.loads((BASE / 'data' / 'dialogue_prompts.json').read_text(encoding='utf-8'))
        self.top_grad = pygame.Surface((W, 215), pygame.SRCALPHA)
        for y in range(215): pygame.draw.line(self.top_grad, (10, 9, 8, int(238 * (1.0 - y / 215.0)**1.3)), (0, y), (W, y))
        self.grad = pygame.Surface((W, 275), pygame.SRCALPHA)
        for y in range(275): pygame.draw.line(self.grad, (10, 9, 8, int(248 * (y / 275.0)**1.05)), (0, y), (W, y))
    def start(self, npc, greeting):
        self.npc, self.emotion, self.history, self.last_line, self.input_txt = npc, 'neutro', [{'role':'assistant','content':greeting}], greeting, ''
        self.waiting = self.ended = False; self.enter_ts = pygame.time.get_ticks(); self.scroll = 0; self.turns_used, self.max_turns = 0, 4; self.dyn_opts, self.dyn_tones = list(), list()
    def get_opts(self, day=1):
        if self.turns_used >= 1:
            pt = (self.i18n.lang == 'pt')
            pool = [('Explique melhor o que quer dizer com isso.' if pt else 'Explain more clearly what you mean by that.', 'RATIONAL'),
                    ('Perdoe-me, estou febril e falando sem pensar.' if pt else 'Forgive me, I am feverish and speaking without thought.', 'GUILTY'),
                    ('Nao tente me sondar — diga logo o que pretende!' if pt else 'Do not try to probe me — say plainly what you want!', 'HOSTILE'),
                    ('Talvez voce tenha razao... mas nada disso importa agora.' if pt else 'Perhaps you are right... yet none of it matters now.', 'SAD')]
            sh = self.turns_used % len(pool); rot = pool[sh:] + pool[:sh]
            return [x[0] for x in rot[:3]], [x[1] for x in rot[:3]]
        for k, v in self.prompts.items():
            if k in (self.npc or ''):
                if k == 'Sonya' and day <= 2 and 'early_en' in v:
                    return v.get('early_' + self.i18n.lang, list()), v.get('early_tones', list())
                return v.get(self.i18n.lang, list()), v.get('tones', list())
        d = self.prompts.get('default', dict()); return d.get(self.i18n.lang, list()), d.get('tones', list())
    def draw(self, surf, mpos, state=None):
        folder = match_asset(CHARS_DIR, self.npc or '', 'razumikhin'); spr = None
        used_sfx = 'neutro'
        for sfx in ('neutro', 'preocupado', 'corpo') if self.emotion == 'neutro' else (self.emotion, 'neutro', 'corpo'):
            spr = self.res.image(f'personagens/{folder}/{folder}_{sfx}.png', (490, 560), True)
            if spr: used_sfx = sfx; break
        if spr and self.emotion != 'neutro' and used_sfx != self.emotion:
            tints = {'raiva':(255,212,205,255),'desconfiado':(248,224,205,255),'triste':(210,224,250,255),'preocupado':(222,232,250,255),'aliviado':(255,244,218,255)}
            if self.emotion in tints:
                spr = spr.copy(); spr.fill(tints[self.emotion], special_flags=pygame.BLEND_RGBA_MULT)
        if spr:
            t = min(1.0, (pygame.time.get_ticks() - self.enter_ts) / 400.0); ease = 1.0 - (1.0 - t) ** 3
            spr = spr.copy(); sw, sh = spr.get_size(); mask = pygame.Surface((sw, sh), pygame.SRCALPHA); mask.fill((255,255,255,255))
            for b in range(18):
                a = int(255 * (b / 18.0))
                pygame.draw.line(mask, (255,255,255,a), (0,b), (sw,b))
                pygame.draw.line(mask, (255,255,255,a), (b,0), (b,sh))
                pygame.draw.line(mask, (255,255,255,a), (sw-1-b,0), (sw-1-b,sh))
            spr.blit(mask, (0,0), special_flags=pygame.BLEND_RGBA_MULT)
            spr = spr.copy(); sw, sh = spr.get_size()
            for b in range(16):
                a = int(255 * (b / 16.0))
                pygame.draw.line(spr, (255,255,255,a), (0,b), (sw,b))
                pygame.draw.line(spr, (255,255,255,a), (b,0), (b,sh))
                pygame.draw.line(spr, (255,255,255,a), (sw-1-b,0), (sw-1-b,sh))
            spr=spr.copy(); sw,sh=spr.get_size(); mk=pygame.Surface((sw,sh),pygame.SRCALPHA); mk.fill((255,255,255,255)); [pygame.draw.line(mk,(255,255,255,int(255*b/18)),(0,b),(sw,b)) or pygame.draw.line(mk,(255,255,255,int(255*b/18)),(b,0),(b,sh)) or pygame.draw.line(mk,(255,255,255,int(255*b/18)),(sw-1-b,0),(sw-1-b,sh)) for b in range(18)]; spr.blit(mk,(0,0),special_flags=pygame.BLEND_RGBA_MULT); surf.blit(spr, spr.get_rect(midbottom=(W//2, H + 12 + int(42*(1-ease)))))
        surf.blit(self.top_grad, (0, 60)); tx, ty, tw = 80, 74, 1120
        ns = self.res.f_title.render(self.npc or '', True, C_GOLD); surf.blit(ns, (tx, ty))
        emo_lbl = self.i18n.t(f'emo.{self.emotion}') if f'emo.{self.emotion}' in self.i18n.strings else self.emotion.upper()
        draw_pill(surf, self.res.f_ui_sm, emo_lbl, tx + 16 + ns.get_width(), ty + 5, PILL_COLS.get(emo_lbl, (218, 190, 115)))
        pt = (self.i18n.lang == 'pt')
        tlbl = self.res.f_ui_sm.render(f"{'Rodada' if pt else 'Beat'}: {self.turns_used}/{self.max_turns}", True, C_MUTED)
        surf.blit(tlbl, (tx + tw - tlbl.get_width(), ty + 8))
        all_lines = list()
        for msg in self.history:
            who = 'Raskolnikov: ' if msg['role']=='user' else ''; col = C_GOLD if msg['role']=='user' else C_TEXT
            for l in wrap_text(who + msg['content'], self.res.f_text, tw): all_lines.append((l, col))
        if self.waiting:
            dots = '.' * (1 + (pygame.time.get_ticks() // 350) % 3)
            all_lines.append((f'{self.npc} está pensando{dots}' if pt else f'{self.npc} is thinking{dots}', C_MUTED))
        max_sc = max(0, len(all_lines) - 3); self.scroll = max(0, min(self.scroll, max_sc))
        vis = all_lines[max(0, len(all_lines)-3-self.scroll) : len(all_lines)-self.scroll]; yf = ty + 38
        for l, col in vis:
            surf.blit(self.res.f_text.render(l, True, (8, 7, 6)), (tx + 1, yf + 1)); surf.blit(self.res.f_text.render(l, True, col), (tx, yf)); yf += 26
        surf.blit(self.grad, (0, H - 275)); self.prompt_btns = list(); cx, cw = 80, 1120
        if self.ended and not self.waiting:
            r_end = pygame.Rect(cx, H - 125, 560, 42); hov = r_end.collidepoint(mpos)
            pygame.draw.rect(surf, (42, 34, 22), r_end, border_radius=8); pygame.draw.rect(surf, C_GOLD, r_end, 1, border_radius=8)
            el = f"1. {self.npc} {'retirou-se com o passar da hora (Continuar)' if pt else 'took leave as time passed (Continue)'}"
            surf.blit(self.res.f_sub.render(el, True, (255,235,175) if hov else C_GOLD), (cx + 16, H - 115))
            self.prompt_btns.append(('NPC_LEFT', 'EXIT', r_end)); return
        if not self.waiting and getattr(self, 'show_hints', True):
            opts, tones = self.get_opts(state.day if state else 1); yo = H - 196
            for i, txt in enumerate(opts[:3]):
                r = pygame.Rect(cx, yo, cw, 28); hov = r.collidepoint(mpos); ox = cx + (8 if hov else 0)
                s_opt = self.res.f_sub.render(f'{i+1}. {txt}', True, (255,235,175) if hov else C_GOLD); surf.blit(s_opt, (ox, yo + 3))
                tn = tones[i] if i < len(tones) else 'NEUTRAL'
                if getattr(self, 'show_tags', True):
                    tk, tv = GameState.tone_info(None, tn)
                    tname = self.i18n.t(f'prof.{tk}').split('&')[0].strip().title()
                    pct = check_chance(state, self.npc, tn) if state else 60
                    draw_pill(surf, self.res.f_ui_sm, f'{tn} (+{tv}% {tname} | {pct}%)', ox + s_opt.get_width() + 12, yo + 1, PILL_COLS.get(tn, C_GOLD))
                self.prompt_btns.append((txt, tn, r)); yo += 31
            r4 = pygame.Rect(cx, yo, cw, 28); hov4 = r4.collidepoint(mpos); ox4 = cx + (8 if hov4 else 0)
            surf.blit(self.res.f_sub.render(f"4. {'Encerrar conversa' if pt else 'End conversation'}", True, (245,145,135) if hov4 else C_SUSP), (ox4, yo + 3))
            self.prompt_btns.append(('EXIT_CHAT', 'EXIT', r4))
        ix, iy, iw, ih = cx, H - 52, cw - 120, 36; pygame.draw.rect(surf, (18,16,14,235), (ix,iy,iw,ih), border_radius=8)
        pygame.draw.rect(surf, C_GOLD if not self.waiting else C_MUTED, (ix,iy,iw,ih), 1, border_radius=8)
        cur = '|' if (not self.waiting and (pygame.time.get_ticks()//500)%2==0) else ''
        txt = (self.input_txt + cur) if self.input_txt else (cur + ' ' + self.i18n.t('chat.placeholder') if not self.waiting else self.i18n.t('chat.thinking'))
        surf.blit(self.res.f_sub.render(txt[-72:], True, C_TEXT if self.input_txt else C_MUTED), (ix+14, iy+7))
        if getattr(self, 'show_tags', True) and not self.waiting:
            albl = 'AUTORAL: +15% Psique | 1.5x Impacto' if pt else 'AUTHORIAL: +15% Psyche | 1.5x Impact'
            aw = self.res.f_ui_sm.size(albl)[0] + 18
            draw_pill(surf, self.res.f_ui_sm, albl, ix + iw - aw - 8, iy + 6, C_GOLD)
        self.btn_send = Button((ix+iw+12, iy, 108, ih), self.i18n.t('btn.send'), self.res.f_ui, fg=C_GOLD, align='center'); self.btn_send.draw(surf, mpos)
