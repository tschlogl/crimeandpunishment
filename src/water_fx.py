import math, pygame

class CanalWaterFX:
    def __init__(self, bg_surf):
        self.y0, self.y1 = 368, 720
        self.h = self.y1 - self.y0
        self.strip = bg_surf.subsurface((0, self.y0, bg_surf.get_width(), self.h)).copy()
        self.mask = pygame.Surface((bg_surf.get_width(), self.h), pygame.SRCALPHA)
        pts = [(445, 0), (545, 0), (860, 175), (1280, 290), (1280, self.h), (795, self.h), (485, 130)]
        pygame.draw.polygon(self.mask, (255, 255, 255, 255), pts)

    def draw(self, surf, t, ox):
        w = self.strip.get_width()
        water = pygame.Surface((w, self.h), pygame.SRCALPHA)
        for dy in range(0, self.h, 2):
            p = dy / float(self.h)
            amp = 0.6 + 2.0 * (p ** 1.1)
            dx = int(amp * math.sin(dy * 0.16 - t * 2.4))
            water.blit(self.strip, (dx, dy), (0, dy, w, 2))
            if int((dy + t * 22) % 20) < 2:
                rx = int(495 + 310 * p + 14 * math.sin(t * 3.5 + dy * 0.12))
                pygame.draw.line(water, (255, 215, 135, int(44 * (1.0 - p * 0.5))), (rx, dy), (rx + int(18 + 28 * p), dy), 1)
        water.blit(self.mask, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
        surf.blit(water, (ox, self.y0 - 4))
