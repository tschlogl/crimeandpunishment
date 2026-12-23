C_REDEMP = (105, 215, 145)
import pygame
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
    s = pygame.Surface((rect[2], rect[3]), pygame.SRCALPHA)
    pygame.draw.rect(s, rgba, s.get_rect(), border_radius=8); surf.blit(s, (rect[0], rect[1]))
class Button:
    def __init__(self, rect, text, font, bg=C_CARD, hover=C_HOVER, fg=C_TEXT, align='left'):
        self.rect, self.text, self.font, self.bg, self.hover, self.fg, self.align = pygame.Rect(rect), text, font, bg, hover, fg, align
    def draw(self, surf, mpos):
        c = self.hover if self.rect.collidepoint(mpos) else self.bg
        pygame.draw.rect(surf, c, self.rect, border_radius=6); pygame.draw.rect(surf, (70,60,48), self.rect, 1, border_radius=6)
        s = self.font.render(self.text, True, self.fg)
        r = s.get_rect(center=self.rect.center) if self.align == 'center' else s.get_rect(midleft=(self.rect.x+16, self.rect.centery))
        surf.blit(s, r)
    def clicked(self, ev): return ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1 and self.rect.collidepoint(ev.pos)

class Slider:
    def __init__(self, rect, label, val, font):
        self.rect, self.label, self.val, self.font, self.drag = pygame.Rect(rect), label, val, font, False
    def draw(self, surf):
        pygame.draw.rect(surf, C_CARD, self.rect, border_radius=6); pygame.draw.rect(surf, (70,60,48), self.rect, 1, border_radius=6)
        lbl = self.font.render(self.label, True, C_TEXT); surf.blit(lbl, (self.rect.x+14, self.rect.y+6))
        bx, by, bw = self.rect.x+14, self.rect.bottom-12, self.rect.w-28
        pygame.draw.rect(surf, (55,48,40), (bx, by, bw, 6), border_radius=3)
        fw = int(bw * max(0.0, min(1.0, self.val)))
        pygame.draw.rect(surf, C_GOLD, (bx, by, fw, 6), border_radius=3)
        pygame.draw.circle(surf, C_GOLD, (bx + fw, by + 3), 7)
    def handle(self, ev):
        mp = getattr(ev, 'pos', pygame.mouse.get_pos())
        if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1 and self.rect.collidepoint(mp): self.drag = True
        elif ev.type == pygame.MOUSEBUTTONUP and ev.button == 1: self.drag = False
        if self.drag:
            bx, bw = self.rect.x+14, max(1, self.rect.w-28)
            self.val = round(max(0.0, min(1.0, (mp[0] - bx) / bw)), 2); return True
        return False

def draw_hud_icon(surf, kind, cx, cy, col):
    if kind == 'sun':
        pygame.draw.circle(surf, col, (cx, cy), 5)
        for dx, dy in [(-8,0),(8,0),(0,-8),(0,8),(-6,-6),(6,-6),(-6,6),(6,6)]: pygame.draw.line(surf, col, (cx+dx//2, cy+dy//2), (cx+dx, cy+dy), 1)
    elif kind == 'moon':
        pygame.draw.circle(surf, col, (cx, cy), 6); pygame.draw.circle(surf, (14,12,11), (cx+3, cy-2), 5)
    elif kind == 'rain':
        pygame.draw.circle(surf, col, (cx-2, cy-2), 4); pygame.draw.circle(surf, col, (cx+3, cy-1), 3)
        for dx in (-3, 0, 3): pygame.draw.line(surf, (120,180,235), (cx+dx, cy+3), (cx+dx-1, cy+7), 1)
    elif kind == 'eye':
        pygame.draw.ellipse(surf, col, (cx-8, cy-4, 16, 8), 1); pygame.draw.circle(surf, col, (cx, cy), 2)
    elif kind == 'cross':
        pygame.draw.line(surf, col, (cx, cy-6), (cx, cy+6), 2); pygame.draw.line(surf, col, (cx-4, cy-2), (cx+4, cy-2), 2)
