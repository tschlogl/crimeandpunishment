import pygame
from ornament import leather, plate, frame, BRASS, BRASS_HI, BRASS_LO
C_REDEMP = (105, 215, 145)
C_BG, C_PANEL, C_CARD, C_HOVER = (20,18,16), (20,18,16,240), (38,33,28), (61,52,43)
C_GOLD, C_TEXT, C_MUTED, C_SUSP, C_RED = (212,175,55), (242,235,217), (158,149,133), (224,108,117), (152,195,121)
def wrap_text(txt, font, max_w):
    lines = []
    for p in txt.split('\n'):
        if not p.strip(): lines.append(''); continue
        cur = ''
        for w in p.split(' '):
            tst = (cur + ' ' + w).strip()
            if font.size(tst)[0] <= max_w: cur = tst
            else:
                if cur: lines.append(cur)
                cur = w
        if cur: lines.append(cur)
    return lines
def draw_panel(surf, rect, rgba):
    """Fundo de couro com cantos recortados; em tamanho de janela ganha textura mais visivel."""
    surf.blit(leather(int(rect[2]), int(rect[3]), rgba, 9 if rect[3] > 120 else 5), (rect[0], rect[1]))
class Button:
    def __init__(self, rect, text, font, bg=C_CARD, hover=C_HOVER, fg=C_TEXT, align='left', icon=None):
        self.icon = icon; self.rect, self.text, self.font, self.bg, self.hover, self.fg, self.align = pygame.Rect(rect), text, font, bg, hover, fg, align
    def draw(self, surf, mpos):
        hov = self.rect.collidepoint(mpos); plate(surf, self.rect, hov); fg = tuple(min(255, c + 26) for c in self.fg) if hov else self.fg; font = self.font
        s = font.render(self.text, True, fg); room = self.rect.w - (44 if self.icon else 22)
        if s.get_width() > room: s = pygame.transform.smoothscale(s, (room, int(s.get_height() * room / s.get_width())))
        sh = font.render(self.text, True, (12, 8, 6)); sh = sh if sh.get_size() == s.get_size() else pygame.transform.smoothscale(sh, s.get_size())
        r = s.get_rect(center=self.rect.center) if self.align == 'center' else s.get_rect(midleft=(self.rect.x+16, self.rect.centery))
        if self.icon: r.x += 12; surf.blit(self.icon, self.icon.get_rect(center=(r.x - 16, self.rect.centery)))
        surf.blit(sh, r.move(1, 1)); surf.blit(s, r)
    def clicked(self, ev): return ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1 and self.rect.collidepoint(ev.pos)

class Slider:
    def __init__(self, rect, label, val, font):
        self.rect, self.label, self.val, self.font, self.drag = pygame.Rect(rect), label, val, font, False
    def draw(self, surf):
        plate(surf, self.rect); lbl = self.font.render(self.label, True, C_TEXT); surf.blit(lbl, (self.rect.x+14, self.rect.y+5))
        bx, by, bw = self.rect.x+14, self.rect.bottom-12, self.rect.w-28
        pygame.draw.rect(surf, (55,48,40), (bx, by, bw, 6), border_radius=3)
        fw = int(bw * max(0.0, min(1.0, self.val)))
        pygame.draw.rect(surf, C_GOLD, (bx, by, fw, 6), border_radius=3)
        pygame.draw.circle(surf, BRASS_LO, (bx + fw, by + 3), 8); pygame.draw.circle(surf, BRASS_HI, (bx + fw, by + 3), 8, 1); pygame.draw.circle(surf, BRASS, (bx + fw, by + 3), 4)
    def handle(self, ev):
        mp = getattr(ev, 'pos', pygame.mouse.get_pos())
        if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1 and self.rect.collidepoint(mp): self.drag = True
        elif ev.type == pygame.MOUSEBUTTONUP and ev.button == 1: self.drag = False
        if self.drag:
            bx, bw = self.rect.x+14, max(1, self.rect.w-28)
            self.val = round(max(0.0, min(1.0, (mp[0] - bx) / bw)), 2); return True
        return False

def art_icon(surf, res, name, cx, cy, sz):
    """Icone pintado (assets/images/ui/icones) centrado no ponto."""
    im = res.image(f'ui/icones/{name}.png', (sz, sz), True)
    if im: surf.blit(im, im.get_rect(center=(cx, cy)))
    return im is not None
