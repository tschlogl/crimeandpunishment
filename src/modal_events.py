import pygame
from save_system import save_game
from manuscript import export_book
from dialogue_flow import send_ai, tell_truth, start_talk
from inventory_view import item_label
from item_effects import is_used
from menu_events import handle_menu_group
import skills

def handle_modal_event(g, ev):
    if handle_menu_group(g, ev): return
    if g.mode == 'PROF':
        if g.v_prof.btn_close and g.v_prof.btn_close.clicked(ev): g.mode = g.sub_return
        for k, b in g.v_prof.tabs:
            if b.clicked(ev): g.v_prof.tab = k; g.res.play_sfx('sfx_pagina', 0.5)
        for k, b in g.v_prof.buys:
            if b.clicked(ev) and skills.buy(g.state, k): g.res.play_sfx('sfx_achado', 0.6); save_game(g.state)
        for idx, r in g.v_prof.npc_rects:
            if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1 and r.collidepoint(ev.pos): g.v_prof.sel_npc = idx
        for idx, r in g.v_prof.loc_rects:
            if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1 and r.collidepoint(ev.pos): g.v_prof.sel_loc = idx
    elif g.mode == 'JRN':
        if ev.type == pygame.MOUSEWHEEL: g.v_jrn.scroll -= ev.y
        elif g.v_jrn.btn_mode and g.v_jrn.btn_mode.clicked(ev): g.res.play_sfx('sfx_pagina'); g.v_jrn.book_mode = not g.v_jrn.book_mode; g.v_jrn.scroll = 0
        elif g.v_jrn.btn_export and g.v_jrn.btn_export.clicked(ev): g.res.play_sfx('sfx_pagina'); g.notify(f'Livro salvo: {export_book(g.state)}')
        elif g.v_jrn.btn_close and g.v_jrn.btn_close.clicked(ev): g.mode = g.sub_return
    elif g.mode == 'MOVE':
        if g.v_map.trip: return
        if g.v_map.btn_close and g.v_map.btn_close.clicked(ev): g.mode = 'EXP'
        elif g.v_map.btn_go and g.v_map.btn_go.clicked(ev):
            g.v_map.depart(g.state.location); g.res.play_sfx('sfx_passos'); return
        for lname, r in g.v_map.pins:
            if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1 and r.collidepoint(ev.pos): g.v_map.sel_loc = g.v_map.pinned = lname
    elif g.mode == 'PAUSE':
        for k, b in g.v_mod.buttons:
            if b.clicked(ev):
                if k == 'RESUME': g.mode = 'EXP'
                elif k in ('SAVE', 'LOAD'): save_game(g.state); g.v_slots.open(k.lower(), 'PAUSE'); g.mode = 'SLOTS'
                elif k == 'OPT': g.opt_return = 'PAUSE'; g.mode = 'OPT'
                elif k == 'MENU': save_game(g.state); g.state = None; g.mode = 'MENU'
    elif g.mode == 'TALK':
        for k, b in g.v_mod.buttons:
            if b.clicked(ev): start_talk(g, k); return
        if g.v_mod.btn_back and g.v_mod.btn_back.clicked(ev): g.mode = 'EXP'
    elif g.mode == 'INV':
        if g.v_inv.btn_read and not g.v_inv.npc_mode and g.v_inv.btn_read.clicked(ev): g.v_press.open(g.state); g.res.play_sfx('sfx_pagina'); g.mode = 'READ'; return
        if g.v_inv.btn_close and g.v_inv.btn_close.clicked(ev): g.mode = 'DIA' if g.v_inv.npc_mode else 'EXP'
        for k, r in g.v_inv.slots:
            if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1 and r.collidepoint(ev.pos): g.v_inv.selected = k
        if g.v_inv.btn_show and g.v_inv.btn_show.clicked(ev):
            it = g.v_inv.selected; desc = g.state.items.get(it,dict()).get('description',''); pt = g.state.lang == 'pt'
            if g.v_inv.npc_mode:
                g.mode = 'DIA'; npc = g.v_dia.npc
                if g.v_dia.waiting or g.v_dia.ended: return
                if 'axe' in it.lower():
                    if 'Sonya' in npc and npc not in g.state.truth_told: desc += ' ' + tell_truth(g, npc)
                    elif 'Porfiry' in npc and g.state.porfiry_pact_ready(): g.ask_end('porfiry_pact'); return
                    elif any(k in npc for k in ('Porfiry', 'Ilya', 'Volkov')): g.ask_end('public_confession'); return
                send_ai(g, f'(mostra: {item_label(it, True)})' if pt else f'(shows: {it})', llm=f'*Without a word, Rodion shows you an object: {it}. {desc}*')
            else: g.res.play_sfx('sfx_pagina'); g.v_inv.zoom = it if g.v_inv.zoom != it else None
        if g.v_inv.btn_use and g.v_inv.btn_use.clicked(ev):
            it = g.v_inv.selected
            if g.v_inv.npc_mode and (g.v_dia.waiting or g.v_dia.ended): return
            if is_used(g.state, it): g.notify('Este objeto já foi utilizado.' if g.state.lang == 'pt' else 'This item has already been used.')
            else:
                res_msg = g.state.use_item(it); save_game(g.state); g.notify(res_msg); g.mode = 'DIA' if g.v_inv.npc_mode else 'EXP'
                if g.v_inv.npc_mode: send_ai(g, f'(usa: {item_label(it, True)})' if g.state.lang == 'pt' else f'(uses: {it})', llm=f'*In front of you, Rodion uses an object: {it}. {g.state.items[it]["description"]}*')
                elif g.state.suspicion >= 100: g.finish('captured')
