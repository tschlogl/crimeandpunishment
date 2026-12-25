import pygame
from save_system import save_game
from manuscript import export_book
from dialogue_flow import send_ai, tell_truth, start_talk
from inventory_view import item_label
from item_effects import is_used
from menu_events import handle_menu_group
from achievements import check_achievements, unlock_many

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
            g.travel(g.v_map.sel_loc, g.v_map.sel_cost); return
        for lname, r in g.v_map.pins:
            if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1 and r.collidepoint(ev.pos): g.v_map.sel_loc = g.v_map.pinned = lname
    elif g.mode == 'ITEMS':
        if g.v_srch.btn_close and g.v_srch.btn_close.clicked(ev): g.v_srch.open_ts = 0; g.mode = 'EXP'
        elif ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1 and g.v_srch.scene_r.collidepoint(ev.pos):
            hit = False; g.v_srch.ping = (ev.pos, pygame.time.get_ticks())
            for kind, k, lbl, r, extra in g.v_srch.spots:
                if r.collidepoint(ev.pos):
                    hit = True; g.res.play_sfx('sfx_item'); axe_k = [x for x in g.state.items if 'axe' in x][0]
                    if kind == 'AXE_HIDE':
                        if axe_k not in g.state.inventory: g.state.inventory.append(axe_k)
                        g.state.collected_items.add(axe_k.lower()); g.state.suspicion = min(100, g.state.suspicion+10); g.state.add_log('Found the hidden axe under the sofa.'); g.notify('Encontrou o machado (+10% Suspeita).' if g.state.lang=='pt' else 'Found the axe (+10% Suspicion).'); g.mode = 'EXP'
                    elif kind == 'ITEM':
                        if k not in g.state.inventory: g.state.inventory.append(k)
                        g.state.collected_items.add(k.lower()); g.state.add_log(f'Picked up {k}.'); g.notify(('Recolheu: ' if g.state.lang=='pt' else 'Picked up: ') + lbl); g.mode = 'EXP'
                    else:
                        g.state.searched_clues.append(k); desc_c, stat, val = extra; g.state.add_log(desc_c); g.notify(desc_c)
                        if stat == 'susp': g.state.suspicion = min(100, g.state.suspicion + val)
                        elif stat == 'rubles': g.state.rubles = getattr(g.state, 'rubles', 0) + val
                        elif stat == 'calm': g.state.traits['paranoia'] = max(0, g.state.traits.get('paranoia', 0) - val)
                        elif stat in g.state.traits: g.state.traits[stat] = min(100, g.state.traits.get(stat, 0) + val)
                    if kind != 'trap' and g.v_srch.bonus_left() > 0:
                        g.state.rubles = getattr(g.state, 'rubles', 0) + 1; g.state.traits['paranoia'] = max(0, g.state.traits.get('paranoia', 0) - 2)
                        g.notify(('Bônus Rapidez: +1 R e -2% Paranoia!' if g.state.lang=='pt' else 'Speed Bonus: +1 R & -2% Paranoia!'))
                    for a in check_achievements(g.state): g.notify(('Conquista: ' if g.state.lang=='pt' else 'Achievement: ') + a)
                    save_game(g.state); break
            if not hit:
                g.notify('Apenas poeira antiga e sombras.' if g.state.lang=='pt' else 'Only old dust and shadows.')
    elif g.mode == 'PAUSE':
        for k, b in g.v_mod.buttons:
            if b.clicked(ev):
                if k == 'RESUME': g.mode = 'EXP'
                elif k == 'SAVE': save_game(g.state); g.notify(g.i18n.t('msg.saved')); g.mode = 'EXP'
                elif k == 'OPT': g.opt_return = 'PAUSE'; g.mode = 'OPT'
                elif k == 'MENU': save_game(g.state); g.state = None; g.mode = 'MENU'
    elif g.mode == 'TALK':
        for k, b in g.v_mod.buttons:
            if b.clicked(ev): start_talk(g, k); return
        if g.v_mod.btn_back and g.v_mod.btn_back.clicked(ev): g.mode = 'EXP'
    elif g.mode == 'INV':
        if g.v_inv.btn_alms and g.v_inv.btn_alms.clicked(ev):
            if getattr(g.state, 'rubles', 0) >= 5:
                g.state.rubles -= 5; g.state.redemption = min(100, g.state.redemption + 12); g.state.traits['empathy'] = min(100, g.state.traits.get('empathy', 0) + 10)
                if g.v_inv.npc_mode and g.v_dia.npc: g.state.update_relation(g.v_dia.npc, 15, -3)
                for a in unlock_many(['act_alms'], g.state.lang=='pt'): g.notify(('Conquista: ' if g.state.lang=='pt' else 'Achievement: ') + a)
                g.notify('Esmola entregue: +12% Redenção, +10% Empatia (-5 Rublos)' if g.state.lang=='pt' else 'Alms given: +12% Redemption, +10% Empathy (-5 Rubles)')
            return
        if g.v_inv.btn_tea and g.v_inv.btn_tea.clicked(ev):
            if getattr(g.state, 'rubles', 0) >= 2:
                g.state.rubles -= 2; g.state.traits['paranoia'] = max(0, g.state.traits.get('paranoia', 0) - 8); g.state.suspicion = max(0, g.state.suspicion - 4); g.state.tea_bonus = True
                g.notify('Chá quente alivia a febre: -8% Paranoia, +1 turno no diálogo (-2 Rublos)' if g.state.lang=='pt' else 'Hot tea eases fever: -8% Paranoia, +1 dialogue beat (-2 Rubles)')
            return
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
            else: g.res.play_sfx('sfx_pena'); g.v_inv.zoom = it if g.v_inv.zoom != it else None
        if g.v_inv.btn_use and g.v_inv.btn_use.clicked(ev):
            it = g.v_inv.selected
            if g.v_inv.npc_mode and (g.v_dia.waiting or g.v_dia.ended): return
            if is_used(g.state, it): g.notify('Este objeto já foi utilizado.' if g.state.lang == 'pt' else 'This item has already been used.')
            else:
                res_msg = g.state.use_item(it); save_game(g.state); g.notify(res_msg); g.mode = 'DIA' if g.v_inv.npc_mode else 'EXP'
                if g.v_inv.npc_mode: send_ai(g, f'(usa: {item_label(it, True)})' if g.state.lang == 'pt' else f'(uses: {it})', llm=f'*In front of you, Rodion uses an object: {it}. {g.state.items[it]["description"]}*')
                elif g.state.suspicion >= 100: g.finish('captured')
