import pygame
from game_state import ITEMS_IMG, match_asset
from ui_widgets import C_GOLD, C_TEXT, C_SUSP, Button, wrap_text, draw_panel

class InventoryView:
    def __init__(self, res, i18n):
        self.res, self.i18n, self.selected, self.npc_mode, self.slots = res, i18n, None, False, []
        self.btn_close = self.btn_action = None
    def open(self, inv, npc_mode=False):
        self.npc_mode = npc_mode; self.selected = inv[0] if inv else None
    def draw(self, surf, state, npc_name, mpos):
        w, h = surf.get_size(); s = pygame.Surface((w, h), pygame.SRCALPHA); s.fill((10,9,8,225)); surf.blit(s, (0,0))
        mx, my, mw, mh = 120, 60, 1040, 600; bg = self.res.image('ui/bg_mochila.png', (mw, mh))
        if bg: surf.blit(bg, (mx, my))
        else: draw_panel(surf, (mx,my,mw,mh), (22,19,17,252))
        pygame.draw.rect(surf, C_GOLD, (mx,my,mw,mh), 1, border_radius=8)
        draw_panel(surf, (mx+22, my+16, 360, 42), (16, 14, 12, 220))
        surf.blit(self.res.f_title.render(self.i18n.t('inv.title'), True, C_GOLD), (mx+34, my+21))
        self.btn_close = Button((mx+mw-126, my+18, 104, 36), self.i18n.t('btn.close'), self.res.f_ui, fg=C_SUSP, align='center')
        self.btn_close.draw(surf, mpos); self.slots = []
        gx, gy, step, box = (mx + 305, my + 168, 92, 82) if bg else (mx + 30, my + 80, 129, 115)
        for idx in range(12):
            r = pygame.Rect(gx + (idx % 3) * step, gy + (idx // 3) * step, box, box)
            if idx < len(state.inventory):
                k = state.inventory[idx]; sel = (self.selected == k)
                draw_panel(surf, r, (64,52,34,230) if sel else (22,18,15,210))
                pygame.draw.rect(surf, C_GOLD if sel else (105,86,56), r, 2 if sel else 1, border_radius=6)
                arq = match_asset(ITEMS_IMG, k, 'item_coin.png'); img = self.res.image(f'itens/{arq}', (box-22, box-22), True)
                if img: surf.blit(img, img.get_rect(center=r.center))
                self.slots.append((k, r))
            else:
                draw_panel(surf, r, (14,12,10,145)); pygame.draw.rect(surf, (62,50,38), r, 1, border_radius=6)
        dx, dy, dw, dh = (mx + 635, my + 84, 380, 488) if bg else (mx + 440, my + 80, 570, 490)
        draw_panel(surf, (dx, dy, dw, dh), (18, 15, 13, 232)); pygame.draw.rect(surf, (105, 86, 48), (dx, dy, dw, dh), 1, border_radius=8)
        self.btn_action = None
        if self.selected and self.selected in state.inventory:
            k = self.selected; arq = match_asset(ITEMS_IMG, k, 'item_coin.png'); img_hd = self.res.image(f'itens/{arq}', (165, 165), True)
            if img_hd: surf.blit(img_hd, img_hd.get_rect(center=(dx + dw // 2, dy + 100)))
            surf.blit(self.res.f_title.render(k, True, C_GOLD), (dx + 22, dy + 198)); yd = dy + 236
            for l in wrap_text(state.items.get(k,{}).get('description',''), self.res.f_sub, dw - 44)[:6]:
                surf.blit(self.res.f_sub.render(l, True, C_TEXT), (dx + 22, yd)); yd += 22
            lbl = self.i18n.t('inv.show', npc=npc_name.upper()) if self.npc_mode else self.i18n.t('inv.use')
            self.btn_action = Button((dx + 22, dy + dh - 56, dw - 44, 42), lbl, self.res.f_ui, fg=C_GOLD, align='center')
            self.btn_action.draw(surf, mpos)
