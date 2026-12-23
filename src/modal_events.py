import pygame
from save_system import save_game
from manuscript import export_book
from game_actions import send_ai
from menu_events import handle_menu_group

def handle_modal_event(g, ev):
    if handle_menu_group(g, ev): return
    if g.mode == 'PROF':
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
        elif g.v_map.btn_go and g.v_map.btn_go.clicked(ev):
            g.res.play_sfx('sfx_passos'); cost = getattr(g.v_map, 'sel_cost', 0)
            for _ in range(cost): g.state.next_turn()
            if cost > 0: g.notify(f"Deslocamento pela cidade (+{cost} período{'s' if cost>1 else ''})." if g.state.lang == 'pt' else f"Cross-city travel (+{cost} period{'s' if cost>1 else ''}).")
            g.fade_ts, g.fade_next = pygame.time.get_ticks(), g.v_map.sel_loc; g.mode = 'EXP'; save_game(g.state)
        for lname, r in g.v_map.pins:
            if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1 and r.collidepoint(ev.pos): g.v_map.sel_loc = lname
    elif g.mode == 'ITEMS':
        if g.v_srch.btn_close and g.v_srch.btn_close.clicked(ev): g.mode = 'EXP'
        elif g.v_srch.btn_hint and g.v_srch.btn_hint.clicked(ev): g.v_srch.hint_until = pygame.time.get_ticks() + 2500
        elif ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
            for k, _, r in g.v_srch.spots:
                if r.collidepoint(ev.pos):
                    g.res.play_sfx('sfx_item'); axe_k = [x for x in g.state.items if 'axe' in x][0]
                    if k == 'AXE_HIDE':
                        if axe_k not in g.state.inventory: g.state.inventory.append(axe_k)
                        g.state.collected_items.add(axe_k.lower()); g.state.suspicion = min(100, g.state.suspicion+10); g.state.add_log('Found the hidden axe under the sofa.'); g.notify('Found the axe (+10% Suspicion).')
                    else:
                        if k not in g.state.inventory: g.state.inventory.append(k)
                        g.state.collected_items.add(k.lower()); g.state.add_log(f'Picked up {k}.'); g.notify(f'Picked up: {k}')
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
            if b.clicked(ev): gr = g.state.chars.get(k,dict()).get('greeting','...'); g.v_dia.start(k, gr); g.state.add_log(f'Spoke with {k}.'); g.state.add_story(k, gr); g.mode = 'DIA'
        if g.v_mod.btn_back and g.v_mod.btn_back.clicked(ev): g.mode = 'EXP'
    elif g.mode == 'INV':
        if g.v_inv.btn_alms and g.v_inv.btn_alms.clicked(ev):
            if getattr(g.state, 'rubles', 0) >= 5:
                g.state.rubles -= 5; g.state.redemption = min(100, g.state.redemption + 12); g.state.traits['empathy'] = min(100, g.state.traits.get('empathy', 0) + 10)
                if g.v_inv.npc_mode and g.v_dia.npc: g.state.update_relation(g.v_dia.npc, 15, -3)
                g.notify('Esmola entregue: +12% Redencao, +10% Empatia (-5 Rublos)' if g.state.lang=='pt' else 'Alms given: +12% Redemption, +10% Empathy (-5 Rubles)')
            return
        if g.v_inv.btn_tea and g.v_inv.btn_tea.clicked(ev):
            if getattr(g.state, 'rubles', 0) >= 2:
                g.state.rubles -= 2; g.state.traits['paranoia'] = max(0, g.state.traits.get('paranoia', 0) - 8); g.state.suspicion = max(0, g.state.suspicion - 4); g.state.tea_bonus = True
                g.notify('Cha quente alivia a febre: -8% Paranoia, +1 turno no dialogo (-2 Rublos)' if g.state.lang=='pt' else 'Hot tea eases fever: -8% Paranoia, +1 dialogue beat (-2 Rubles)')
            return
        if g.v_inv.btn_close and g.v_inv.btn_close.clicked(ev): g.mode = 'DIA' if g.v_inv.npc_mode else 'EXP'
        for k, r in g.v_inv.slots:
            if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1 and r.collidepoint(ev.pos): g.v_inv.selected = k
        if g.v_inv.btn_action and g.v_inv.btn_action.clicked(ev):
            it = g.v_inv.selected
            if g.v_inv.npc_mode: g.mode = 'DIA'; desc = g.state.items.get(it,dict()).get('description',''); send_ai(g, f'*Rodion Raskolnikov shows you: {it} ({desc}).*')
            else: g.notify(g.state.use_item(it)); save_game(g.state); g.mode = 'EXP'
