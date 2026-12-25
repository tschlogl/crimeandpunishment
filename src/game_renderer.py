import pygame
from game_state import npc_label
from save_system import has_save
from game_actions import W, H, fit_rect
from dialogue_flow import pump_inbox, special_opts
import search_events, win_sound, book
from ui_widgets import C_GOLD, C_TEXT, C_SUSP, Button, wrap_text, draw_panel

def draw_scene(g, sc, mode, mpos):
    """Atras de telas cheias a cena quase nao aparece: redesenha so 3x por segundo e poupa a CPU."""
    if mode in ('EXP', 'DIA', 'TALK', 'PAUSE'): g.v_exp.draw_bg_hud(sc, g.state, mpos, lambda: g.mind.scene(sc, g.state, mpos, g.cfg.soft_fx, mode == 'DIA')); g.snap = None; return
    now = pygame.time.get_ticks()
    if getattr(g, 'snap', None) is None or now - g.snap[1] > 350: g.v_exp.draw_bg_hud(sc, g.state, mpos); g.snap = (sc.copy(), now)
    else: sc.blit(g.snap[0], (0, 0))

def draw_search(g, sc, mpos):
    search_events.tick(g, mpos)
    if g.mode == 'ITEMS': g.v_srch.draw(sc, g.state, mpos)

def draw_mode(g, sc, mode, mpos):
    if g.state is None:
        g.v_menu.calm = g.cfg.soft_fx; g.v_menu.draw(sc, mpos, has_save())
        if mode == 'BOOKS': g.v_books.draw(sc, mpos)
        elif mode == 'ACH': g.v_ach.draw(sc, mpos)
        elif mode == 'SLOTS': g.v_slots.draw(sc, mpos)
        elif mode == 'OPT': g.v_opt.draw(sc, g.cfg, mpos)
        return
    if mode == 'INTRO': g.v_intro.draw(sc, mpos)
    elif mode == 'NIGHT': g.v_night.tick(mpos); g.v_night.draw(sc, g.state, mpos, g.mind, g.cfg.soft_fx)
    elif mode == 'SCENE': g.v_scene.tick(g, mpos); (g.v_scene.draw(sc, g.state, mpos) if g.mode == 'SCENE' else None)
    elif mode == 'DAWN' and g.v_journey.on(): g.v_journey.draw(sc)
    elif mode == 'DAWN': g.v_story.draw_dawn(sc, g.state, mpos)
    elif mode in ('END', 'BOOKS'):
        g.v_story.draw_end(sc, g.state, mpos)
        if mode == 'BOOKS': g.v_books.draw(sc, mpos)
    else:
        draw_scene(g, sc, mode, mpos)
        if mode == 'EXP': g.state.char_delay = g.cfg.char_delay(); g.v_exp.draw_panel(sc, g.state, mpos)
        elif mode == 'OPT': g.v_opt.draw(sc, g.cfg, mpos)
        elif mode == 'SLOTS': g.v_slots.draw(sc, mpos)
        elif mode == 'PROF': g.v_prof.draw(sc, g.state, mpos)
        elif mode == 'READ': g.v_press.draw(sc, g.state, mpos)
        elif mode == 'JRN': g.v_jrn.draw(sc, g.state, mpos)
        elif mode == 'MOVE':
            g.v_map.draw(sc, g.state, mpos)
            if g.v_map.arrived(): g.travel(g.v_map.sel_loc, g.v_map.sel_cost)
        elif mode == 'ITEMS': draw_search(g, sc, mpos)
        elif mode == 'PAUSE':
            opts = [('RESUME',g.i18n.t('pause.resume'),C_GOLD),('SAVE',g.i18n.t('pause.save'),C_TEXT),('LOAD',g.i18n.t('pause.load'),C_TEXT),('OPT',g.i18n.t('menu.options'),C_TEXT),('MENU',g.i18n.t('pause.menu'),C_SUSP)]
            g.v_mod.draw(sc, g.i18n.t('pause.title'), opts, mpos, False, width=370)
        elif mode == 'DIA':
            g.v_dia.show_hints, g.v_dia.show_tags, g.v_dia.own_words, g.v_dia.delay = g.cfg.show_hints, g.cfg.show_tags, g.cfg.own_words, g.cfg.char_delay()
            g.v_dia.draw(sc, mpos, g.state, g.v_exp.scene.tint(g.state), special_opts(g.state, g.v_dia.npc))
        elif mode == 'INV': g.v_inv.draw(sc, g.state, g.v_dia.npc, mpos)
        elif mode == 'TALK': g.v_mod.draw(sc, g.i18n.t('modal.talk'), [(p,npc_label(p, g.state.lang == 'pt'),C_TEXT) for p in g.state.npcs_here()], mpos, empty=g.i18n.t('modal.nobody'))

def draw_toast(g, sc):
    now = pygame.time.get_ticks()
    if not g.toast or now >= g.toast_until:
        if g.toast_queue: g.toast = g.toast_queue.pop(0); g.toast_until = now + (3000 if not g.toast_queue else 1900)
        else: g.toast = ''; return
    pt = g.i18n.lang == 'pt'; msg = g.toast
    if 'Crime_and_Punishment_' in msg: msg = ('Livro exportado: ' if pt else 'Book exported: ') + msg.replace('\\', '/').split('/')[-1]
    tw = 610; ln = wrap_text(msg, g.res.f_sub, tw - 32); nh = 20 + len(ln) * 22; k = min(1.0, (g.toast_until - now) / 260.0)
    box = pygame.Surface((tw, nh), pygame.SRCALPHA); draw_panel(box, (0, 0, tw, nh), (20, 18, 16, 245)); pygame.draw.rect(box, C_GOLD, (0, 0, tw, nh), 1, border_radius=6)
    for i, l in enumerate(ln): box.blit(g.res.f_sub.render(l, True, C_GOLD), (16, 9 + i * 22))
    box.set_alpha(int(255 * k)); y = {'DIA': 176, 'EXP': 138, 'SLOTS': 34}.get(g.mode, 72); x = 60 if g.mode == 'DIA' else (W - tw) // 2; sc.blit(box, (x, y + (34 if g.mode == 'DIA' else 0)))

def draw_mute(g, sc, mpos):
    """Aviso com botao quando o proprio Windows esta com o som do jogo no mudo."""
    g.btn_mute = None
    if not win_sound.muted() or g.mode not in ('MENU', 'EXP', 'PAUSE', 'OPT'): return
    r = pygame.Rect(W - 486 if g.state else 16, 70 if g.state else 14, 470, 46); draw_panel(sc, r, (24, 19, 16, 246)); pygame.draw.rect(sc, C_GOLD, r, 1, border_radius=6)
    sc.blit(g.res.f_ui_sm.render(g.i18n.t('snd.muted'), True, C_TEXT), (r.x + 14, r.y + 13)); g.btn_mute = Button((r.right - 156, r.y + 7, 146, 32), g.i18n.t('snd.unmute'), g.res.f_ui_sm, fg=C_GOLD, align='center'); g.btn_mute.draw(sc, mpos)

def render_frame(g, mpos):
    pump_inbox(g); g.res.audio.sync(g); sc = g.screen
    if g.mode == 'EXP' and g.state and not g.fade_ts: book.auto(g)
    if g.mode == 'CONFIRM': draw_mode(g, sc, g.confirm[3], (-1, -1)); g.v_story.draw_confirm(sc, g, mpos)
    else: draw_mode(g, sc, g.mode, mpos)
    if g.fade_ts: g.v_story.draw_fade(sc, g)
    draw_toast(g, sc); draw_mute(g, sc, mpos)
    ox, oy, fw, fh = fit_rect(g.win_surf); g.win_surf.fill((0, 0, 0)); g.win_surf.blit(sc if (fw, fh) == (W, H) else pygame.transform.smoothscale(sc, (fw, fh)), (ox, oy)); pygame.display.flip()
