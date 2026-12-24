import pygame
from save_system import has_save
from game_actions import W, H, fit_rect, refresh_env
from manuscript import epilogue_prose
from canon_tracker import canon_report
from ui_widgets import C_GOLD, C_TEXT, C_MUTED, C_SUSP, C_RED, Button, wrap_text, draw_panel

def render_frame(g, mpos):
    g.res.audio.sync(g)
    sc = g.screen
    if g.mode == 'MENU': g.v_menu.draw(sc, mpos, has_save())
    elif g.mode == 'BOOKS' and g.state is None: g.v_menu.draw(sc, mpos, has_save()); g.v_books.draw(sc, mpos)
    elif g.mode == 'ACH': g.v_menu.draw(sc, mpos, has_save()); g.v_ach.draw(sc, mpos)
    elif g.mode == 'INTRO': g.v_intro.draw(sc, mpos)
    elif g.mode == 'OPT' and g.state is None: g.v_menu.draw(sc, mpos, has_save()); g.v_opt.draw(sc, g.cfg, mpos)
    elif g.mode in ('END', 'BOOKS'):
        sc.fill((12, 10, 10)); conf = (g.state.stage == 'public_confession'); pt = (g.state.lang == 'pt')
        draw_panel(sc, (170, 86, 940, 548), (20, 17, 15, 245)); pygame.draw.rect(sc, C_GOLD, (170, 86, 940, 548), 1, border_radius=10)
        hdr = g.res.f_ui_sm.render('FIM DA JORNADA  -  CONTO REGISTRADO' if pt else 'JOURNEY COMPLETE  -  TALE RECORDED', True, C_GOLD); sc.blit(hdr, hdr.get_rect(center=(W // 2, 120)))
        s = g.res.f_title.render(g.i18n.t('end.confession' if conf else 'end.captured'), True, C_RED if conf else C_SUSP); sc.blit(s, s.get_rect(center=(W // 2, 160)))
        dom = max(g.state.traits, key=g.state.traits.get); c_sc, c_verd, _ = canon_report(g.state)
        sub_end = f"{g.i18n.t('prof.arch_'+dom)}  |  {'Fidelidade ao Romance' if pt else 'Canon Alignment'}: {c_sc}% ({c_verd})"
        ar = g.res.f_italic.render(sub_end, True, C_GOLD); sc.blit(ar, ar.get_rect(center=(W // 2, 202)))
        yt = 236
        for l in wrap_text(epilogue_prose('public_confession' if conf else 'captured', pt), g.res.f_italic, 820)[:4]:
            sl = g.res.f_italic.render(l, True, C_TEXT); sc.blit(sl, sl.get_rect(center=(W // 2, yt))); yt += 28
        g.end_btns = [('READ_BOOK', Button((410, 386, 460, 44), 'LER CONTO COMPLETO' if pt else 'READ COMPLETE TALE', g.res.f_ui, fg=C_GOLD, align='center')), ('EXPORT_BOOK', Button((410, 442, 460, 44), 'EXPORTAR LIVRO (HTML)' if pt else 'EXPORT BOOK (HTML)', g.res.f_ui, fg=C_GOLD, align='center')), ('MENU', Button((410, 498, 460, 44), g.i18n.t('pause.menu'), g.res.f_ui, fg=C_SUSP, align='center'))]
        for _, b in g.end_btns: b.draw(sc, mpos)
        if g.mode == 'BOOKS': g.v_books.draw(sc, mpos)
    else:
        g.v_exp.draw_bg_hud(sc, g.state, mpos)
        if g.mode == 'EXP': g.state.char_delay = g.cfg.char_delay(); g.v_exp.draw_panel(sc, g.state, mpos)
        elif g.mode == 'OPT': g.v_opt.draw(sc, g.cfg, mpos)
        elif g.mode == 'PROF': g.v_prof.draw(sc, g.state, mpos)
        elif g.mode == 'JRN': g.v_jrn.draw(sc, g.state, mpos)
        elif g.mode == 'MOVE': g.v_map.draw(sc, g.state, mpos)
        elif g.mode == 'ITEMS': g.v_srch.draw(sc, g.state, mpos)
        elif g.mode == 'PAUSE':
            opts = [('RESUME',g.i18n.t('pause.resume'),C_GOLD),('SAVE',g.i18n.t('pause.save'),C_TEXT),('OPT',g.i18n.t('menu.options'),C_TEXT),('MENU',g.i18n.t('pause.menu'),C_SUSP)]
            g.v_mod.draw(sc, g.i18n.t('pause.title'), opts, mpos, False)
        elif g.mode == 'DIA': g.v_dia.show_hints = g.cfg.show_hints; g.v_dia.show_tags = g.cfg.show_tags; g.v_dia.draw(sc, mpos, g.state)
        elif g.mode == 'INV': g.v_inv.draw(sc, g.state, g.v_dia.npc, mpos)
        elif g.mode == 'TALK': g.v_mod.draw(sc, g.i18n.t('modal.talk'), [(p,p,C_TEXT) for p in g.state.npcs_here()], mpos)
    if g.fade_ts:
        dt = pygame.time.get_ticks() - g.fade_ts
        if dt >= 200 and g.fade_next: g.state.location = g.fade_next; g.fade_next = None; g.state.known_locs.add(g.state.location); g.state.known_locs.update(g.state.locs[g.state.location].get(chr(101)+chr(120)+chr(105)+chr(116)+chr(115), dict()).keys()); g.state.add_log(f'Arrived at {g.state.location}.'); refresh_env(g, True)
        if dt < 400:
            fs = pygame.Surface((W, H)); fs.fill((0, 0, 0)); fs.set_alpha(int(255 * (1 - abs(dt - 200) / 200.0))); sc.blit(fs, (0, 0))
        else: g.fade_ts = 0
    if g.toast and pygame.time.get_ticks() < g.toast_until:
        msg = g.toast.replace('\\', '/').split('/')[-1] if ('saves/' in g.toast.replace('\\', '/')) else g.toast
        if 'Crime_and_Punishment_' in msg and ':' not in msg: msg = ('Livro exportado: ' if (g.state and g.state.lang == 'pt') else 'Book exported: ') + msg
        tw = 610; tx = (W - tw) // 2; ln = wrap_text(msg, g.res.f_sub, tw - 32); nh = 24 + len(ln) * 22; ty = 72; draw_panel(sc, (tx, ty, tw, nh), (20, 18, 16, 245))
        pygame.draw.rect(sc, C_GOLD, (tx, ty, tw, nh), 1, border_radius=6); yn = ty + 10
        for l in ln:
            while len(l) > 4 and g.res.f_sub.size(l)[0] > tw - 32: l = l[:-4] + '...'
            sc.blit(g.res.f_sub.render(l, True, C_GOLD), (tx + 16, yn)); yn += 22
    ox, oy, fw, fh = fit_rect(g.win_surf); g.win_surf.fill((0, 0, 0)); g.win_surf.blit(pygame.transform.smoothscale(sc, (fw, fh)), (ox, oy)); pygame.display.flip()
