import math, pygame

class CanalWaterFX:
    def __init__(self, bg_surf):
        self.y0, self.y1 = 365, 720
        self.h = self.y1 - self.y0
        self.strip = bg_surf.subsurface((0, self.y0, bg_surf.get_width(), self.h)).copy()
        self.mask = pygame.Surface((bg_surf.get_width(), self.h), pygame.SRCALPHA)
        pts = [(415, 0), (540, 0), (1240, self.h), (190, self.h)]
        pygame.draw.polygon(self.mask, (255, 255, 255, 255), pts)

    def draw(self, surf, t, ox):
        w = self.strip.get_width()
        water = pygame.Surface((w, self.h), pygame.SRCALPHA)
        for dy in range(0, self.h, 2):
            p = dy / float(self.h)
            amp = 1.2 + 4.8 * (p ** 1.2)
            dx = int(amp * math.sin(dy * 0.14 - t * 2.8) + 1.5 * math.cos(dy * 0.06 + t * 1.7))
            water.blit(self.strip, (dx, dy), (0, dy, w, 2))
            if int((dy + t * 26) % 24) < 2:
                rx = int(310 + 140 * p + 12 * math.sin(t * 4.0 + dy * 0.1))
                pygame.draw.line(water, (255, 210, 125, int(48 * (1.0 - p * 0.6))), (rx, dy), (rx + int(22 + 35 * p), dy), 1)
        water.blit(self.mask, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
        surf.blit(water, (ox, self.y0 - 4))
