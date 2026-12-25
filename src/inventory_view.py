import pygame
from game_state import ITEMS_IMG, match_asset
from item_effects import is_used
from ui_widgets import C_GOLD, C_TEXT, C_SUSP, C_MUTED, Button, wrap_text, draw_panel
PT_ITEMS = {"mother's letter":'Carta de Pulkhéria', 'copper coins':'Moedas de Cobre', 'kopek':'Moedas de Copeque', 'rag':'Trapo Ensanguentado', 'axe':'Machado de Carpinteiro', 'vodka':'Garrafa de Vodca', 'coin':'Copeques Gastos', 'handkerchief':'Lenço Desfiado', 'bottle':'Garrafa Empoeirada', 'old newspaper':'Jornal Antigo', 'fresh newspaper':'Jornal de Hoje', 'note':'Bilhete Policial', 'testament':'Novo Testamento', 'cross':'Cruz de Cipreste', 'bundle':'Trouxa Penhorada'}
EFF_INFO = {
    'reread_letter_and_feel_familial_pressure': ('Efeito (uso único): +10% Redenção', 'Effect (one-time): +10% Redemption', (120, 210, 140)),
    'grip_axe_and_reminisce_horror': ('Efeito: Depende do local ou interlocutor...', 'Effect: Depends on location or listener...', (225, 145, 115)),
    'reflect_on_faith_and_redemption': ('Efeito (uso único): +20% Redenção', 'Effect (one-time): +20% Redemption', (120, 210, 140)),
    'read_testament_for_solace_or_guilt': ('Efeito (uso único): +6% Redenção, +6% Culpa', 'Effect (one-time): +6% Redemption, +6% Guilt', (120, 210, 140)),
    'examine_rag_and_spiral_into_paranoia': ('Efeito (uso único): +10% Paranoia, +5% Culpa', 'Effect (one-time): +10% Paranoia, +5% Guilt', (225, 145, 115)),
    'examine_bundle_and_face_guilt_for_Lizaveta': ('Efeito (uso único): +12% Culpa, +4% Redenção', 'Effect (one-time): +12% Guilt, +4% Redemption', (170, 160, 230)),
    'comfort_self_if_ill': ('Efeito (uso único): -5% Paranoia', 'Effect (one-time): -5% Paranoia', (120, 210, 140)),
    'read_newspaper_for_news_or_thoughts': ('Efeito (uso único): +4% Paranoia, +3% Racionalismo', 'Effect (one-time): +4% Paranoia, +3% Rationalism', C_GOLD),
    'drink_vodka_for_oblivion': ('Efeito (consumível): -10% Suspeita, -5% Redenção', 'Effect (consumable): -10% Suspicion, -5% Redemption', C_GOLD),
}
def item_label(k, pt):
    if not pt: return k
    kl = k.lower()
    for p, v in PT_ITEMS.items():
        if p in kl: return v
    return k

class InventoryView:
    def __init__(self, res, i18n):
        self.res, self.i18n, self.selected, self.npc_mode, self.slots = res, i18n, None, False, []; self.zoom = None
        self.btn_close = self.btn_use = self.btn_show = self.btn_alms = self.btn_tea = None
    def open(self, inv, npc_mode=False):
        self.npc_mode = npc_mode; self.zoom = None; self.selected = inv[0] if inv else None
    def draw(self, surf, state, npc_name, mpos):
        w, h = surf.get_size(); s = pygame.Surface((w, h), pygame.SRCALPHA); s.fill((10,9,8,225)); surf.blit(s, (0,0))
        mx, my, mw, mh = 120, 60, 1040, 600; bg = self.res.image('ui/bg_mochila.png', (mw, mh))
        if bg: surf.blit(bg, (mx, my))
        else: draw_panel(surf, (mx,my,mw,mh), (22,19,17,252))
        pygame.draw.rect(surf, C_GOLD, (mx,my,mw,mh), 1, border_radius=8)
        draw_panel(surf, (mx+22, my+16, 440, 42), (16, 14, 12, 220))
        rub = getattr(state, 'rubles', 15); pt = (state.lang == 'pt')
        surf.blit(self.res.f_title.render(self.i18n.t('inv.title'), True, C_GOLD), (mx+34, my+21))
        rb = pygame.Rect(mx+474, my+16, 210, 42); draw_panel(surf, rb, (30, 24, 16, 240)); pygame.draw.rect(surf, C_GOLD, rb, 1, border_radius=8)
        cn = self.res.image('itens/item_coin.png', (28, 28), True)
        if cn: surf.blit(cn, (rb.x + 10, rb.y + 7))
        surf.blit(self.res.f_title.render(f"{rub} {'Rublos' if pt else 'Rubles'}", True, C_GOLD), (rb.x + 44, rb.y + 5))
        self.btn_close = Button((mx+mw-126, my+18, 104, 36), self.i18n.t('btn.close'), self.res.f_ui, fg=C_SUSP, align='center')
        self.btn_close.draw(surf, mpos); self.slots = []
        gx, gy, step, box = (mx + 305, my + 168, 92, 82) if bg else (mx + 30, my + 80, 129, 115)
        for idx in range(12):
            r = pygame.Rect(gx + (idx % 3) * step, gy + (idx // 3) * step, box, box)
            if idx < len(state.inventory):
                k = state.inventory[idx]; sel = (self.selected == k)
                is_u = is_used(state, k)
                draw_panel(surf, r, (64,52,34,230) if sel else (22,18,15,210))
                pygame.draw.rect(surf, C_GOLD if sel else ((95,155,105) if is_u else (105,86,56)), r, 2 if sel else 1, border_radius=6)
                arq = match_asset(ITEMS_IMG, k, 'item_coin.png'); img = self.res.image(f'itens/{arq}', (box-22, box-22), True)
                if img: surf.blit(img, img.get_rect(center=r.center))
                if is_u:
                    ck = pygame.Rect(r.right - 22, r.y + 4, 18, 18); pygame.draw.circle(surf, (34, 96, 52), ck.center, 9); pygame.draw.circle(surf, (130, 220, 150), ck.center, 9, 1)
                    surf.blit(self.res.f_ui_sm.render('v', True, (220, 255, 225)), (ck.x + 5, ck.y - 1))
                self.slots.append((k, r))
            else:
                draw_panel(surf, r, (14,12,10,145)); pygame.draw.rect(surf, (62,50,38), r, 1, border_radius=6)
        self.btn_alms = Button((mx + 22, my + mh - 104, 255, 38), 'Dar Esmola (-5 Rublos)' if pt else 'Give Alms (-5 Rubles)', self.res.f_ui_sm, fg=C_GOLD if rub >= 5 else C_SUSP, align='center')
        self.btn_tea = Button((mx + 22, my + mh - 58, 255, 38), 'Chá & Remédio (-2 Rublos)' if pt else 'Tea & Medicine (-2 Rubles)', self.res.f_ui_sm, fg=C_GOLD if rub >= 2 else C_SUSP, align='center')
        self.btn_alms.draw(surf, mpos); self.btn_tea.draw(surf, mpos)
        dx, dy, dw, dh = (mx + 635, my + 84, 380, 488) if bg else (mx + 440, my + 80, 570, 490)
        draw_panel(surf, (dx, dy, dw, dh), (18, 15, 13, 232)); pygame.draw.rect(surf, (105, 86, 48), (dx, dy, dw, dh), 1, border_radius=8)
        self.btn_use = self.btn_show = None
        if self.selected and self.selected in state.inventory:
            k = self.selected; eff = state.items.get(k, {}).get('use_effect_player', ''); is_u = is_used(state, k)
            arq = match_asset(ITEMS_IMG, k, 'item_coin.png'); img_hd = self.res.image(f'itens/{arq}', (150, 150), True)
            if img_hd: surf.blit(img_hd, img_hd.get_rect(center=(dx + dw // 2, dy + 88)))
            surf.blit(self.res.f_title.render(item_label(k, pt), True, C_GOLD), (dx + 22, dy + 174)); yd = dy + 208
            for l in wrap_text(state.items.get(k,{}).get('description',''), self.res.f_sub, dw - 44)[:7]:
                surf.blit(self.res.f_sub.render(l, True, C_TEXT), (dx + 22, yd)); yd += 21
            e_pt, e_en, e_col = EFF_INFO.get(eff, ('Efeito (uso unico): Reflexao / leitura sem alterar barras', 'Effect (one-time): Reflection / reading without stat change', C_MUTED))
            ey = dy + dh - 102; draw_panel(surf, (dx + 22, ey, dw - 44, 36), (26, 22, 18, 235)); pygame.draw.rect(surf, (78, 66, 46), (dx + 22, ey, dw - 44, 36), 1, border_radius=5)
            surf.blit(self.res.f_ui_sm.render(e_pt if pt else e_en, True, e_col), (dx + 32, ey + 9))
            bw2 = (dw - 54) // 2
            sh_lbl = (('MOSTRAR' if pt else 'SHOW') if self.npc_mode else ('EXAMINAR' if pt else 'EXAMINE'))
            us_lbl = (('JÁ USADO' if pt else 'USED') if is_u else ('USAR' if pt else 'USE'))
            self.btn_show = Button((dx + 22, dy + dh - 56, bw2, 42), sh_lbl, self.res.f_ui_sm, fg=C_TEXT, align='center')
            self.btn_use = Button((dx + 32 + bw2, dy + dh - 56, bw2, 42), us_lbl, self.res.f_ui_sm, fg=C_MUTED if is_u else C_GOLD, align='center')
            self.btn_show.draw(surf, mpos); self.btn_use.draw(surf, mpos)
            if self.zoom == k:
                r = pygame.Rect(mx + 90, my + 74, 520, 510); draw_panel(surf, r, (14, 12, 10, 246)); pygame.draw.rect(surf, C_GOLD, r, 1, border_radius=8)
                big = self.res.image(f'itens/{arq}', (460, 460), True)
                if big: surf.blit(big, big.get_rect(center=r.center))