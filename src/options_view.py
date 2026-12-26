import pygame
from ornament import frame
from ui_widgets import C_GOLD, C_TEXT, C_MUTED, C_SUSP, Button, Slider, draw_panel
class OptionsView:
    def __init__(self, res, i18n):
        self.res, self.i18n, self.btns, self.sliders, self.btn_back = res, i18n, {}, {}, None
    def draw(self, surf, cfg, mpos):
        w, h = surf.get_size(); s = pygame.Surface((w, h), pygame.SRCALPHA); s.fill((10,9,8,225)); surf.blit(s, (0,0))
        mx, my, mw, mh = w//2 - 380, h//2 - 301, 760, 602; draw_panel(surf, (mx,my,mw,mh), (18,16,14,250))
        frame(surf, (mx,my,mw,mh))
        t = self.res.f_title.render(self.i18n.t('opt.title'), True, C_GOLD); surf.blit(t, t.get_rect(center=(w//2, my+38)))
        cw = (mw - 96) // 2
        if 'MUSIC' not in self.sliders: self.sliders['MUSIC'] = Slider((mx+40, my+78, cw, 48), '', cfg.music_vol, self.res.f_ui_sm)
        if 'SFX' not in self.sliders: self.sliders['SFX'] = Slider((mx+56+cw, my+78, cw, 48), '', cfg.sfx_vol, self.res.f_ui_sm)
        self.sliders['MUSIC'].val, self.sliders['MUSIC'].label = cfg.music_vol, self.i18n.t('opt.music', v=int(round(cfg.music_vol*100)))
        self.sliders['SFX'].val, self.sliders['SFX'].label = cfg.sfx_vol, self.i18n.t('opt.sfx', v=int(round(cfg.sfx_vol*100)))
        self.sliders['MUSIC'].draw(surf); self.sliders['SFX'].draw(surf)
        disp = self.i18n.t(f'opt.{cfg.display_mode}'); res_s = f'{cfg.res_wh[0]}x{cfg.res_wh[1]}'; spd = self.i18n.t(f'opt.spd_{cfg.text_speed}'); hnt = self.i18n.t('opt.on' if cfg.show_hints else 'opt.off'); tg = self.i18n.t('opt.on' if cfg.show_tags else 'opt.off')
        rows = [('DISP',self.i18n.t('opt.display',m=disp)),('RES',self.i18n.t('opt.res',r=res_s)),('LANG',self.i18n.t('menu.lang')),('SPEED',self.i18n.t('opt.speed',s=spd)),('HINTS',self.i18n.t('opt.hints',v=hnt)),('TAGS',self.i18n.t('opt.tags',v=tg)),('SOFT',self.i18n.t('opt.soft',v=self.i18n.t('opt.on_f' if cfg.soft_fx else 'opt.off_f'))),('OWN',self.i18n.t('opt.own',v=self.i18n.t('opt.on_f' if cfg.own_words else 'opt.off_f'))),('EASY',self.i18n.t('opt.easy',v=self.i18n.t('opt.on_f' if cfg.easy_games else 'opt.off_f'))),('NARR',self.i18n.t('opt.narr',v=self.i18n.t('opt.on_f' if cfg.narrator else 'opt.off_f'))),('VOICE',self.i18n.t('opt.voices',v=self.i18n.t('opt.on_f' if cfg.voices else 'opt.off_f'))),('RESET',self.i18n.t('opt.reset'))]
        self.btns = {}
        for i, (k, lbl) in enumerate(rows):
            bx = mx + 40 + (i % 2) * (cw + 16); by = my + 142 + (i // 2) * 56
            b = Button((bx, by, cw, 44), lbl, self.res.f_ui_sm, fg=C_SUSP if k=='RESET' else C_GOLD if k in ('SPEED','HINTS') else C_TEXT, align='center')
            b.draw(surf, mpos); self.btns[k] = b
        ctrl = self.res.f_ui_sm.render(self.i18n.t('opt.controls'), True, C_MUTED); surf.blit(ctrl, ctrl.get_rect(center=(w//2, my+mh-88)))
        cr = self.res.f_ui_sm.render(self.i18n.t('opt.credits'), True, (112, 102, 88)); surf.blit(cr, cr.get_rect(center=(w//2, my+mh-68)))
        self.btn_back = Button((mx+40, my+mh-52, mw-80, 38), self.i18n.t('btn.back'), self.res.f_ui, fg=C_SUSP, align='center'); self.btn_back.draw(surf, mpos)
