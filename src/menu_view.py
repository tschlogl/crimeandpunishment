import json, math, random, pygame
from pathlib import Path
from ui_widgets import C_BG, C_GOLD, C_TEXT, C_MUTED, C_SUSP, Button, draw_panel
from water_fx import CanalWaterFX

SAVE_P = Path(__file__).resolve().parent.parent / 'saves' / 'slot1.json'

def save_summary(pt):
    if not SAVE_P.exists(): return ''
    try:
        d = json.loads(SAVE_P.read_text(encoding='utf-8'))
        loc = d.get('location', '').split('(')[0].strip()
        return f" (Dia {d.get('day', 1)} - {loc})" if pt else f" (Day {d.get('day', 1)} - {loc})"
    except Exception: return ''

class MenuView:
    def __init__(self, res, i18n):
        self.res, self.i18n, self.water_fx = res, i18n, None
        self.btn_cont = self.btn_start = self.btn_books = self.btn_opt = self.btn_quit = None
        self.drops = [[random.randint(0, 1280), random.randint(0, 720), random.randint(10, 18), random.uniform(6.0, 10.5)] for _ in range(95)]
    def draw_fx(self, surf, t):
        glow = pygame.Surface((260, 260), pygame.SRCALPHA)
        a = int(34 + 14 * math.sin(t * 5.2) + 6 * math.sin(t * 13.0))
        pygame.draw.circle(glow, (255, 195, 95, max(12, a)), (130, 130), 115)
        pygame.draw.circle(glow, (255, 225, 145, max(18, a + 15)), (130, 130), 42)
        surf.blit(glow, (12, 165))
        mist = pygame.Surface((760, 140), pygame.SRCALPHA)
        pygame.draw.ellipse(mist, (210, 215, 210, 22), (0, 20, 760, 95))
        surf.blit(mist, (80 + int(28 * math.sin(t * 0.45)), 430))
        rain = pygame.Surface(surf.get_size(), pygame.SRCALPHA)
        for d in self.drops:
            d[0] = (d[0] - d[3] * 0.28) % 1280; d[1] = (d[1] + d[3]) % 720
            pygame.draw.line(rain, (205, 215, 225, 48), (int(d[0]), int(d[1])), (int(d[0] - 3), int(d[1] + d[2])), 1)
        surf.blit(rain, (0, 0))
    def draw(self, surf, mpos, can_continue=False):
        w, h = surf.get_size(); t_sec = pygame.time.get_ticks() / 1000.0
        bg = self.res.image('cenarios/bg_menu_principal.png', (w + 12, h + 8))
        ox = -6 + int(4 * math.sin(t_sec * 0.35))
        if bg:
            surf.blit(bg, (ox, -4))
            if self.water_fx is None: self.water_fx = CanalWaterFX(bg)
            self.water_fx.draw(surf, t_sec, ox)
        else: surf.fill(C_BG)
        self.draw_fx(surf, t_sec)
        cw, ch = 460, 468; cx = w - cw - 70; top = (h - ch) // 2; mid = cx + cw // 2
        draw_panel(surf, (cx, top, cw, ch), (15, 13, 11, 228)); pygame.draw.rect(surf, C_GOLD, (cx, top, cw, ch), 1, border_radius=10)
        pulse = int(10 * math.sin(t_sec * 1.4)); r, g, b = C_GOLD
        t = self.res.f_title.render(self.i18n.t('menu.title'), True, (min(255, r+pulse), min(255, g+pulse), b))
        surf.blit(t, t.get_rect(center=(mid, top + 56)))
        pygame.draw.line(surf, (120, 98, 42), (cx + 60, top + 92), (cx + cw - 60, top + 92), 1)
        pt = (self.i18n.lang == 'pt'); bx, bw, bh, yb = cx + 44, cw - 88, 46, top + 114
        load_base = 'CARREGAR JOGO' if pt else 'LOAD GAME'
        load_lbl = (load_base + save_summary(pt)) if can_continue else (f'{load_base} (Vazio)' if pt else f'{load_base} (Empty)')
        self.btn_start = Button((bx, yb, bw, bh), self.i18n.t('menu.start'), self.res.f_ui, fg=C_GOLD, align='center')
        self.btn_cont = Button((bx, yb + 58, bw, bh), load_lbl, self.res.f_ui_sm if can_continue else self.res.f_ui, fg=C_TEXT if can_continue else C_MUTED, align='center')
        self.btn_books = Button((bx, yb + 116, bw, bh), self.i18n.t('menu.books'), self.res.f_ui, fg=C_GOLD, align='center')
        self.btn_opt = Button((bx, yb + 174, bw, bh), self.i18n.t('menu.options'), self.res.f_ui, align='center')
        self.btn_quit = Button((bx, yb + 232, bw, bh), self.i18n.t('menu.quit'), self.res.f_ui, fg=C_SUSP, align='center')
        for btn in (self.btn_start, self.btn_cont, self.btn_books, self.btn_opt, self.btn_quit): btn.draw(surf, mpos)
