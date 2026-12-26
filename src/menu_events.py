import sys, pygame
from game_state import GameState
from psyche import shift
import slots_view, story
from save_system import has_save, save_game, backup_save, SLOTS
from dialogue_flow import start_talk
from telemetry import log_event
from manuscript import export_book
from game_actions import apply_display, refresh_env, switch_lang

def handle_opt(g, ev):
    if g.v_opt.btn_back and g.v_opt.btn_back.clicked(ev): g.cfg.save(); g.mode = g.opt_return
    for sk, sl in g.v_opt.sliders.items():
        if sl.handle(ev):
            if sk == 'MUSIC': g.cfg.music_vol = sl.val; g.cfg.apply(g.res)
            elif sk == 'SFX': g.cfg.sfx_vol = sl.val; g.cfg.apply(g.res)
    for k, bt in g.v_opt.btns.items():
        if bt.clicked(ev):
            if k == 'RES': rs=[(1280,720),(1600,900),(1920,1080)]; g.cfg.res_wh=rs[(rs.index(g.cfg.res_wh)+1)%3]; g.win_surf=apply_display(g.cfg); g.cfg.save()
            elif k == 'DISP': ms=['win','borderless']; g.cfg.display_mode=ms[(ms.index(g.cfg.display_mode)+1)%2]; g.win_surf=apply_display(g.cfg); g.cfg.save()
            elif k == 'LANG': switch_lang(g, 'pt' if g.i18n.lang=='en' else 'en')
            elif k == 'SPEED': sp=['slow','norm','fast']; g.cfg.text_speed=sp[(sp.index(g.cfg.text_speed)+1)%3]; g.cfg.save()
            elif k == 'HINTS': g.cfg.show_hints=not g.cfg.show_hints; g.cfg.save()
            elif k == 'TAGS': g.cfg.show_tags=not g.cfg.show_tags; g.cfg.save()
            elif k == 'EASY': g.cfg.easy_games=not g.cfg.easy_games; g.cfg.save()
            elif k == 'NARR': g.cfg.narrator=not g.cfg.narrator; g.cfg.save()
            elif k == 'VOICE': g.cfg.voices=not g.cfg.voices; g.cfg.save()
            elif k == 'OWN': g.cfg.own_words=not g.cfg.own_words; g.cfg.save()
            elif k == 'SOFT': g.cfg.soft_fx=not g.cfg.soft_fx; g.cfg.save()
            elif k == 'RESET': g.cfg.reset(True); g.cfg.apply(g.res); g.i18n.load(g.cfg.lang); g.win_surf=apply_display(g.cfg)

def new_game(g):
    backup_save(); g.state = GameState(g.i18n.lang); save_game(g.state); g.v_journey.play(g, '1', lambda: (g.v_intro.start(), setattr(g, 'mode', 'INTRO'))); log_event('NEW_GAME')

def handle_intro_choice(g, res_ch):
    refresh_env(g, True)
    raz = [k for k in g.state.chars if 'Razumikhin' in k][0]
    if res_ch == 'OPEN':
        g.state.razumikhin_visited = True; shift(g.state, 'empathy', 10)
        g.state.add_log(f'Opened the door to {raz}.'); start_talk(g, raz)
    else:
        g.state.departed_npcs.add(raz); shift(g.state, 'paranoia', 12); shift(g.state, 'pride', 10); story.finish(g, story.current(g.state), True)
        g.state.add_log('Kept the garret door locked in silence until Razumikhin left.')
        g.notify('Você manteve a porta trancada (+12% Paranoia, +10% Orgulho).' if g.state.lang == 'pt' else 'You kept the door locked (+12% Paranoia, +10% Pride).')
        save_game(g.state); g.mode = 'EXP'

def handle_menu_group(g, ev):
    if g.mode == 'SLOTS': slots_view.handle(g, ev); return True
    if g.mode == 'OPT': handle_opt(g, ev); return True
    if g.mode == 'ACH':
        g.v_ach.handle(ev)
        if g.v_ach.btn_close and g.v_ach.btn_close.clicked(ev): g.mode = 'MENU'
        return True
    if g.mode == 'BOOKS':
        if ev.type == pygame.MOUSEWHEEL: g.v_books.scroll -= ev.y
        elif g.v_books.btn_close and g.v_books.btn_close.clicked(ev): g.mode = g.books_return
        elif g.v_books.btn_export and g.v_books.btn_export.clicked(ev) and g.v_books.books: g.res.play_sfx('sfx_pagina'); g.notify(f'Livro salvo: {export_book(g.v_books.books[g.v_books.sel_idx])}')
        for idx, r in g.v_books.item_rects:
            if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1 and r.collidepoint(ev.pos): g.v_books.sel_idx, g.v_books.scroll = idx, 0
        return True
    if g.mode == 'END':
        for act, b in list(g.v_story.btns):
            if b.clicked(ev):
                if act == 'READ_BOOK': g.res.play_sfx('sfx_pagina'); g.books_return = 'END'; g.v_books.open(g.last_book); g.mode = 'BOOKS'
                elif act == 'EXPORT_BOOK': g.res.play_sfx('sfx_pagina'); g.notify(f'Livro salvo: {export_book(g.last_book or g.state)}')
                elif act == 'MENU': g.state = None; g.mode = 'MENU'
        return True
    if g.mode == 'MENU':
        if g.v_menu.btn_cont and g.v_menu.btn_cont.clicked(ev):
            if has_save(): g.v_slots.open('load', 'MENU'); g.mode = 'SLOTS'
            else: g.notify('Nenhum jogo salvo encontrado.' if g.i18n.lang == 'pt' else 'No saved game found.')
        elif g.v_menu.btn_start and g.v_menu.btn_start.clicked(ev):
            pt = g.i18n.lang == 'pt'
            if SLOTS['auto'].exists(): g.ask('Começar de novo?' if pt else 'Start over?', 'O salvamento automático será substituído. A jornada atual fica guardada em "Jornada anterior".' if pt else 'The autosave will be replaced. Your current journey is kept under "Previous journey".', 'NOVO JOGO' if pt else 'NEW GAME', lambda: new_game(g))
            else: new_game(g)
        elif g.v_menu.btn_books and g.v_menu.btn_books.clicked(ev): g.res.play_sfx('sfx_pagina'); g.books_return = 'MENU'; g.v_books.open(); g.mode = 'BOOKS'
        elif g.v_menu.btn_ach and g.v_menu.btn_ach.clicked(ev): g.res.play_sfx('sfx_pagina'); g.mode = 'ACH'
        elif g.v_menu.btn_opt and g.v_menu.btn_opt.clicked(ev): g.opt_return = 'MENU'; g.mode = 'OPT'
        elif g.v_menu.btn_quit and g.v_menu.btn_quit.clicked(ev): pygame.quit(); sys.exit()
        return True
    if g.mode == 'INTRO' and ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
        res_ch = g.v_intro.click(ev)
        if res_ch: handle_intro_choice(g, res_ch)
        return True
    return False
