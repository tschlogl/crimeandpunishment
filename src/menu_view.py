import math, random, pygame
from ui_widgets import C_BG, C_GOLD, C_TEXT, C_MUTED, C_SUSP
from water_fx import CanalWaterFX
from save_system import SAVE_PATH, read_save
from game_state import loc_label
from achievements import CATALOG, load_unlocked


_sum = (None, '')

def save_summary(pt):
    global _sum
    try: mt = SAVE_PATH.stat().st_mtime
    except OSError: return ''
    if _sum[0] != (mt, pt): _sum = ((mt, pt), _summary(pt))
    return _sum[1]

def _summary(pt):
    try:
        d = read_save(); loc = loc_label(d.get('location', ''), pt)
        return f" (Dia {d.get('day', 1)} - {loc})" if pt else f" (Day {d.get('day', 1)} - {loc})"
    except Exception: return ''

class MenuItem:
    def __init__(self, rect, text, font, fg):
        self.rect, self.text, self.font, self.fg = pygame.Rect(rect), text, font, fg
    def draw(self, surf, mpos):
        hov = self.rect.collidepoint(mpos); ox = self.rect.x + (12 if hov else 0)
        if hov: pygame.draw.line(surf, C_GOLD, (self.rect.x, self.rect.y + 8), (self.rect.x, self.rect.bottom - 8), 2)
        fg = (255, 236, 178) if (hov and self.fg != C_SUSP) else self.fg
        surf.blit(self.font.render(self.text, True, (10, 8, 7)), (ox + 2, self.rect.y + 10))
        surf.blit(self.font.render(self.text, True, fg), (ox, self.rect.y + 8))
    def clicked(self, ev):
        return ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1 and self.rect.collidepoint(ev.pos)

class MenuView:
    def __init__(self, res, i18n):
        self.res, self.i18n, self.water_fx = res, i18n, None
        self.btn_cont = self.btn_start = self.btn_books = self.btn_ach = self.btn_opt = self.btn_quit = None
        self.drops = [[random.randint(0, 1280), random.randint(0, 720), random.randint(10, 18), random.uniform(6.0, 10.5)] for _ in range(85)]
        self.r_grad = pygame.Surface((620, 720), pygame.SRCALPHA)
        for x in range(620): pygame.draw.line(self.r_grad, (12, 10, 9, int(215 * ((x / 620.0) ** 1.4))), (x, 0), (x, 720))
    def unlocked(self):
        now = pygame.time.get_ticks()
        if not hasattr(self, '_un') or now - self._un[0] > 1500: un = load_unlocked(); self._un = (now, [c for c in CATALOG if c[0] in un])
        return self._un[1]
    def draw(self, surf, mpos, can_continue=False):
        w, h = surf.get_size(); t_sec = pygame.time.get_ticks() / 1000.0
        bg = self.res.image('cenarios/bg_menu_principal.png', (w + 12, h + 8))
        ox = -6 + int(4 * math.sin(t_sec * 0.35))
        if bg:
            surf.blit(bg, (ox, -4))
            if self.water_fx is None: self.water_fx = CanalWaterFX(bg)
            self.water_fx.draw(surf, t_sec, ox)
        else: surf.fill(C_BG)
        glow = pygame.Surface((240, 240), pygame.SRCALPHA)
        pygame.draw.circle(glow, (255, 195, 95, max(10, int(30 + 12 * math.sin(t_sec * 5.2)))), (120, 120), 105)
        surf.blit(glow, (22, 175))
        rain = pygame.Surface(surf.get_size(), pygame.SRCALPHA)
        for d in self.drops:
            d[0] = (d[0] - d[3] * 0.28) % 1280; d[1] = (d[1] + d[3]) % 720
            pygame.draw.line(rain, (205, 215, 225, 42), (int(d[0]), int(d[1])), (int(d[0] - 3), int(d[1] + d[2])), 1)
        surf.blit(rain, (0, 0)); surf.blit(self.r_grad, (w - 620, 0))
        bx, bw, bh, top = w - 450, 390, 44, 155; r, g, b = C_GOLD
        pulse = int(10 * math.sin(t_sec * 1.4)); col_t = (min(255, r+pulse), min(255, g+pulse), b)
        surf.blit(self.res.f_title.render(self.i18n.t('menu.title'), True, (10, 8, 7)), (bx + 2, top + 2))
        surf.blit(self.res.f_title.render(self.i18n.t('menu.title'), True, col_t), (bx, top))
        pygame.draw.line(surf, (150, 122, 54), (bx, top + 46), (bx + 320, top + 46), 1)
        pt = (self.i18n.lang == 'pt'); yb = top + 74; lb = 'CARREGAR JOGO' if pt else 'LOAD GAME'
        ll = (lb + save_summary(pt)) if can_continue else (f'{lb} (Vazio)' if pt else f'{lb} (Empty)')
        un_c = len(self.unlocked()); ach_lbl = f"{'CONQUISTAS' if pt else 'ACHIEVEMENTS'} ({un_c}/{len(CATALOG)})"
        self.btn_start = MenuItem((bx, yb, bw, bh), self.i18n.t('menu.start'), self.res.f_ui, C_GOLD)
        self.btn_cont = MenuItem((bx, yb + 48, bw, bh), ll, self.res.f_ui_sm if can_continue else self.res.f_ui, C_TEXT if can_continue else C_MUTED)
        self.btn_books = MenuItem((bx, yb + 96, bw, bh), self.i18n.t('menu.books'), self.res.f_ui, C_GOLD)
        self.btn_ach = MenuItem((bx, yb + 144, bw, bh), ach_lbl, self.res.f_ui, C_GOLD)
        self.btn_opt = MenuItem((bx, yb + 192, bw, bh), self.i18n.t('menu.options'), self.res.f_ui, C_TEXT)
        self.btn_quit = MenuItem((bx, yb + 240, bw, bh), self.i18n.t('menu.quit'), self.res.f_ui, C_SUSP)
        for btn in (self.btn_start, self.btn_cont, self.btn_books, self.btn_ach, self.btn_opt, self.btn_quit): btn.draw(surf, mpos)
