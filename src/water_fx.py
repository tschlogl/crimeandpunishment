import math, random, pygame

class CanalWaterFX:
    def __init__(self, bg_surf):
        w, h = bg_surf.get_size()
        self.y0, self.h = 370, h - 370
        self.mask = pygame.Surface((w, self.h), pygame.SRCALPHA)
        pts = [(445, 0), (545, 0), (880, 175), (w, 290), (w, self.h), (810, self.h), (490, 125)]
        pygame.draw.polygon(self.mask, (255, 255, 255, 255), pts)
        self.glints = [[random.uniform(0.05, 0.95), random.uniform(0.05, 0.95), random.uniform(18, 55), random.uniform(0.6, 1.5), random.uniform(0, 6.28)] for _ in range(38)]

    def draw(self, surf, t, ox):
        w = self.mask.get_width()
        layer = pygame.Surface((w, self.h), pygame.SRCALPHA)
        for u, v, base_w, spd, ph in self.glints:
            s = 0.5 + 0.5 * math.sin(t * spd + ph)
            alpha = int(26 * (s ** 2))
            if alpha < 3: continue
            y = int(v * self.h)
            x_center = 470 + u * (w - 470) + math.sin(t * 0.7 + ph) * 14
            rw = int(base_w * (0.4 + 0.9 * v) * (0.7 + 0.5 * s))
            col = (245, 205, 130, alpha) if ph < 3.14 else (175, 200, 190, alpha)
            pygame.draw.line(layer, col, (int(x_center - rw // 2), y), (int(x_center + rw // 2), y), 1 + int(v))
        layer.blit(self.mask, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
        surf.blit(layer, (ox, self.y0 - 4))
