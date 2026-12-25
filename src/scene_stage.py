"""Palco das cenas do livro: cenario com a luz da hora e retratos de quem fala."""
import math, pygame
from game_state import SCENES as BG, match_asset
from portrait_fx import feather
from scene_fx import load_place

W, H, BAR = 1280, 720, 48
TINT = {'noite': (104, 116, 160), 'tarde': (255, 232, 204), 'chuva': (150, 162, 182), 'manha': (240, 236, 228), 'febre': (232, 190, 160), 'neve': (206, 220, 240)}
FACE = {'choro': 'triste', 'medo': 'preocupado', 'panico': 'preocupado', 'exausto': 'triste', 'vertigem': 'preocupado', 'paranoia': 'desconfiado'}   # rostos que so Raskolnikov tem


class Stage:
    def portrait(self, who, face, dim):
        k = (who, face, dim)
        if k not in self.faces:
            rel = f'personagens/raskolnikov/raskolnikov_sem_chapeu_{face}.png' if who == 'eu' else f'personagens/{who}/{who}_{FACE.get(face, face)}.png'
            img = self.res.image(rel, (430, 500), True) or self.res.image(f'personagens/{who}/{who}_neutro.png', (400, 440), True); im = feather(img.copy()) if img else None
            if im and dim: im.fill((118, 112, 116, 255), special_flags=pygame.BLEND_RGBA_MULT)
            self.faces[k] = im
        return self.faces[k]

    def _paint(self, name, night):
        if name == 'Siberia': return pygame.image.load(str(self.res.path('ui/finais/siberia.jpg'))).convert(), True
        return load_place(self.res, match_asset(BG, name, 'bg_garret.png'), 'Night' if night else 'Morning')

    def _back(self, surf, now):
        k = (self.sc['bg'], self.sc['emo'])
        if k not in self.bgs: b, dark = self._paint(k[0], k[1] == 'noite'); b = pygame.transform.smoothscale(b, (W + 80, H + 46)); b.fill((236, 236, 246) if dark else TINT.get(k[1], (214, 208, 204)), special_flags=pygame.BLEND_RGB_MULT); self.bgs = {k: b}
        t = now / 1000.0; surf.blit(self.bgs[k], (-40 + 30 * math.sin(t * 0.11), -23 + 14 * math.cos(t * 0.09)))
        if self.stage in ('GAME', 'RULES'): v = pygame.Surface((W, H)); v.set_alpha(170); surf.blit(v, (0, 0))

    def _line(self, surf, font, txt, y, col, a=255):
        for o, c in ((2, (4, 3, 3)), (0, col)): s = font.render(txt, True, c); s.set_alpha(a); surf.blit(s, s.get_rect(center=(W // 2 + o, y + o)))
