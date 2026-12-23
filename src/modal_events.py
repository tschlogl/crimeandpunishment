import sys, pygame
from game_state import GameState
from save_system import has_save, save_game, load_game
from telemetry import log_event
from manuscript import export_book
from game_actions import apply_display, refresh_env, send_ai, switch_lang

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
            elif k == 'RESET': g.cfg.reset(True); g.cfg.apply(g.res); g.i18n.load(g.cfg.lang); g.win_surf=apply_display(g.cfg)

def handle_modal_event(g, ev):
    if g.mode == 'OPT': handle_opt(g, ev)
    elif g.mode == 'BOOKS':
        if ev.type == pygame.MOUSEWHEEL: g.v_books.scroll -= ev.y
        elif g.v_books.btn_close and g.v_books.btn_close.clicked(ev): g.mode = g.books_return
        elif g.v_books.btn_export and g.v_books.btn_export.clicked(ev) and g.v_books.books: g.res.play_sfx('sfx_pena'); g.notify(f'Livro salvo: {export_book(g.v_books.books[g.v_books.sel_idx])}')
        for idx, r in g.v_books.item_rects:
            if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1 and r.collidepoint(ev.pos): g.v_books.sel_idx, g.v_books.scroll = idx, 0
    elif g.mode == 'END':
        for act, b in getattr(g, 'end_btns', []):
            if b.clicked(ev):
                if act == 'READ_BOOK': g.res.play_sfx('sfx_pena'); g.books_return = 'END'; g.v_books.open(g.last_book); g.mode = 'BOOKS'
                elif act == 'EXPORT_BOOK': g.res.play_sfx('sfx_pena'); g.notify(f'Livro salvo: {export_book(g.last_book or g.state)}')
                elif act == 'MENU': g.state = None; g.res.play_music('main_theme'); g.mode = 'MENU'
    elif g.mode == 'MENU':
        if g.v_menu.btn_cont and g.v_menu.btn_cont.clicked(ev):
            if has_save(): g.state = GameState(g.i18n.lang); load_game(g.state); g.i18n.load(g.state.lang); refresh_env(g, True); g.res.play_music('st_petersburg_ambience'); g.mode = 'EXP'
            else: g.notify('Nenhum jogo salvo encontrado.' if g.i18n.lang == 'pt' else 'No saved game found.')
        elif g.v_menu.btn_start and g.v_menu.btn_start.clicked(ev): g.state = GameState(g.i18n.lang); g.state.razumikhin_visited = True; save_game(g.state); g.v_intro.start(); g.mode = 'INTRO'; log_event('NEW_GAME')
        elif g.v_menu.btn_books and g.v_menu.btn_books.clicked(ev): g.res.play_sfx('sfx_pena'); g.books_return = 'MENU'; g.v_books.open(); g.mode = 'BOOKS'
        elif g.v_menu.btn_opt and g.v_menu.btn_opt.clicked(ev): g.opt_return = 'MENU'; g.mode = 'OPT'
        elif g.v_menu.btn_quit and g.v_menu.btn_quit.clicked(ev): pygame.quit(); sys.exit()
    elif g.mode == 'INTRO' and ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1 and g.v_intro.click():
        refresh_env(g, True); g.res.play_music('st_petersburg_ambience'); raz = [k for k in g.state.chars if 'Razumikhin' in k][0]; gr = g.state.chars[raz]['greeting']
        g.v_dia.start(raz, gr); g.state.add_log(f'Spoke with {raz}.'); g.state.add_story(raz, gr); g.mode = 'DIA'
    elif g.mode == 'PROF':
        if g.v_prof.btn_close and g.v_prof.btn_close.clicked(ev): g.mode = g.sub_return
        elif g.v_prof.btn_tab_psy and g.v_prof.btn_tab_psy.clicked(ev): g.v_prof.tab = 'PSY'
        elif g.v_prof.btn_tab_rel and g.v_prof.btn_tab_rel.clicked(ev): g.v_prof.tab = 'REL'
        elif g.v_prof.btn_tab_loc and g.v_prof.btn_tab_loc.clicked(ev): g.v_prof.tab = 'LOC'
        for idx, r in g.v_prof.npc_rects:
            if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1 and r.collidepoint(ev.pos): g.v_prof.sel_npc = idx
        for idx, r in g.v_prof.loc_rects:
            if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1 and r.collidepoint(ev.pos): g.v_prof.sel_loc = idx
    elif g.mode == 'JRN':
        if ev.type == pygame.MOUSEWHEEL: g.v_jrn.scroll -= ev.y
        elif g.v_jrn.btn_mode and g.v_jrn.btn_mode.clicked(ev): g.res.play_sfx('sfx_pena'); g.v_jrn.book_mode = not g.v_jrn.book_mode; g.v_jrn.scroll = 0
        elif g.v_jrn.btn_export and g.v_jrn.btn_export.clicked(ev): g.res.play_sfx('sfx_pena'); g.notify(f'Livro salvo: {export_book(g.state)}')
        elif g.v_jrn.btn_close and g.v_jrn.btn_close.clicked(ev): g.mode = g.sub_return
    elif g.mode == 'MOVE':
        if g.v_map.btn_close and g.v_map.btn_close.clicked(ev): g.mode = 'EXP'
        elif g.v_map.btn_go and g.v_map.btn_go.clicked(ev): g.res.play_sfx('sfx_passos'); g.fade_ts, g.fade_next = pygame.time.get_ticks(), g.v_map.sel_loc; g.mode = 'EXP'; save_game(g.state)
        for lname, r in g.v_map.pins:
            if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1 and r.collidepoint(ev.pos): g.v_map.sel_loc = lname
    elif g.mode == 'ITEMS':
        if g.v_srch.btn_close and g.v_srch.btn_close.clicked(ev): g.mode = 'EXP'
        elif g.v_srch.btn_hint and g.v_srch.btn_hint.clicked(ev): g.v_srch.hint_until = pygame.time.get_ticks() + 2500
        elif ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
            for k, _, r in g.v_srch.spots:
                if r.collidepoint(ev.pos):
                    g.res.play_sfx('sfx_item'); axe_k = [x for x in g.state.items if 'axe' in x][0]
                    if k == 'AXE_HIDE': g.state.inventory.append(axe_k); g.state.suspicion = min(100, g.state.suspicion+10); g.state.add_log('Found the hidden axe under the sofa.'); g.notify('Found the axe (+10% Suspicion).')
                    else: g.state.inventory.append(k); g.state.locs[g.state.location]['items_present'] = [x for x in g.state.locs[g.state.location]['items_present'] if x['name']!=k]; g.state.add_log(f'Picked up {k}.'); g.notify(f'Picked up: {k}')
                    save_game(g.state); g.mode = 'EXP'; break
    elif g.mode == 'PAUSE':
        for k, b in g.v_mod.buttons:
            if b.clicked(ev):
                if k == 'RESUME': g.mode = 'EXP'
                elif k == 'SAVE': save_game(g.state); g.notify(g.i18n.t('msg.saved')); g.mode = 'EXP'
                elif k == 'OPT': g.opt_return = 'PAUSE'; g.mode = 'OPT'
                elif k == 'MENU': g.state = None; g.res.play_music('main_theme'); g.mode = 'MENU'
    elif g.mode == 'TALK':
        for k, b in g.v_mod.buttons:
            if b.clicked(ev): gr = g.state.chars.get(k,{}).get('greeting','...'); g.v_dia.start(k, gr); g.state.add_log(f'Spoke with {k}.'); g.state.add_story(k, gr); g.mode = 'DIA'
        if g.v_mod.btn_back and g.v_mod.btn_back.clicked(ev): g.mode = 'EXP'
    elif g.mode == 'INV':
        if g.v_inv.btn_close and g.v_inv.btn_close.clicked(ev): g.mode = 'DIA' if g.v_inv.npc_mode else 'EXP'
        for k, r in g.v_inv.slots:
            if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1 and r.collidepoint(ev.pos): g.v_inv.selected = k
        if g.v_inv.btn_action and g.v_inv.btn_action.clicked(ev):
            it = g.v_inv.selected
            if g.v_inv.npc_mode: g.mode = 'DIA'; desc = g.state.items.get(it,{}).get('description',''); send_ai(g, f'*Rodion Raskolnikov shows you: {it} ({desc}).*')
            else: g.notify(g.state.use_item(it)); save_game(g.state); g.mode = 'EXP'
