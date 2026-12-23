import sys, pygame
from game_actions import apply_display, map_pos, refresh_env, send_ai, switch_lang
from modal_events import handle_modal_event

DEAD_KEYS = {'~', '´', '`', '^', '¨'}

def handle_event(g, ev, mpos):
    if hasattr(ev, 'pos'): ev.pos = map_pos(g.win_surf, ev.pos)
    if ev.type == pygame.QUIT: pygame.quit(); sys.exit()
    if ev.type == pygame.KEYDOWN and ev.key == pygame.K_F11:
        ms = ['win', 'borderless']; g.cfg.display_mode = ms[(ms.index(g.cfg.display_mode) + 1) % 2]; g.win_surf = apply_display(g.cfg); g.cfg.save()
    if ev.type == pygame.KEYDOWN and ev.key == pygame.K_ESCAPE:
        if g.mode == 'BOOKS': g.mode = g.books_return
        elif g.mode in ('PROF','JRN','INV','MOVE','TALK','ITEMS'):
            g.mode = g.sub_return if g.mode in ('PROF','JRN') else ('DIA' if (g.mode=='INV' and g.v_inv.npc_mode) else 'EXP')
        elif g.mode in ('EXP','PAUSE'): g.mode = 'PAUSE' if g.mode == 'EXP' else 'EXP'
    if g.state and ev.type == pygame.KEYDOWN and g.mode in ('EXP','INV','PROF','JRN','MOVE'):
        if ev.key == pygame.K_i: (setattr(g, 'mode', 'EXP') if g.mode == 'INV' else (g.v_inv.open(g.state.inventory, False), setattr(g, 'mode', 'INV'))); return
        if ev.key == pygame.K_p: (setattr(g, 'mode', g.sub_return) if g.mode == 'PROF' else (setattr(g, 'sub_return', 'EXP'), setattr(g, 'mode', 'PROF'))); return
        if ev.key == pygame.K_j: (setattr(g, 'mode', g.sub_return) if g.mode == 'JRN' else (g.res.play_sfx('sfx_pena'), setattr(g, 'sub_return', 'EXP'), setattr(g.v_jrn, 'scroll', 0), setattr(g, 'mode', 'JRN'))); return
        if ev.key == pygame.K_m: setattr(g, 'mode', 'EXP' if g.mode == 'MOVE' else 'MOVE'); return
        if ev.key == pygame.K_F2: switch_lang(g, 'pt' if g.state.lang=='en' else 'en'); g.notify('Idioma: Portugues (F2)' if g.state.lang=='pt' else 'Language: English (F2)'); return
    if g.state and g.mode in ('EXP','DIA'):
        if g.v_exp.btn_map and g.v_exp.btn_map.clicked(ev): g.mode = 'MOVE'; return
        if g.v_exp.btn_inv and g.v_exp.btn_inv.clicked(ev): g.v_inv.open(g.state.inventory, g.mode == 'DIA'); g.mode = 'INV'; return
        if g.v_exp.btn_prof and g.v_exp.btn_prof.clicked(ev): g.sub_return = g.mode; g.mode = 'PROF'; return
        if g.v_exp.btn_jrn and g.v_exp.btn_jrn.clicked(ev): g.res.play_sfx('sfx_pena'); g.sub_return = g.mode; g.v_jrn.scroll = 0; g.mode = 'JRN'; return
    if g.mode == 'EXP':
        if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1 and mpos[0] > 780: g.v_exp.chars = len(g.v_exp.txt)
        for act, b in g.v_exp.buttons:
            if b.clicked(ev):
                if act == 'WAIT':
                    g.res.play_sfx('sfx_relogio'); g.state.next_turn()
                    g.state.add_log(f'Waited until {g.state.turns[g.state.turn_idx]}.'); refresh_env(g, True)
                elif act == 'SLEEP':
                    g.res.play_sfx('sfx_relogio'); g.state.sleep_next_day()
                    msg = g.i18n.t('msg.day2_arrival') if g.state.day == 2 else g.i18n.t('msg.day_adv', day=g.state.day)
                    g.state.add_log(msg); g.notify(msg); refresh_env(g, True)
                elif act == 'INV': g.v_inv.open(g.state.inventory, False); g.mode = 'INV'
                else: g.mode = act
    elif g.mode == 'DIA':
        if ev.type == pygame.MOUSEWHEEL: g.v_dia.scroll += ev.y
        elif ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1 and any(r.collidepoint(ev.pos) for _, _, r in g.v_dia.prompt_btns):
            t, tn, _ = [x for x in g.v_dia.prompt_btns if x[2].collidepoint(ev.pos)][0]
            if t in ('EXIT_CHAT', 'NPC_LEFT'): g.mode = 'EXP'; refresh_env(g, False)
            else: g.state.record_tone(tn); roll_dialogue_check(g, g.v_dia.npc, tn); send_ai(g, t, False)
        elif g.v_dia.btn_send and g.v_dia.btn_send.clicked(ev) and g.v_dia.input_txt.strip(): t = g.v_dia.input_txt.strip(); g.v_dia.input_txt = ''; send_ai(g, t, True)
        elif ev.type == pygame.TEXTINPUT and not g.v_dia.waiting:
            if not g.v_dia.input_txt and ev.text in ('1','2','3','4') and int(ev.text) <= len(g.v_dia.prompt_btns):
                t, tn, _ = g.v_dia.prompt_btns[int(ev.text)-1]
                if t in ('EXIT_CHAT', 'NPC_LEFT'): g.mode = 'EXP'; refresh_env(g, False)
                else: g.state.record_tone(tn); roll_dialogue_check(g, g.v_dia.npc, tn); send_ai(g, t, False)
            elif ev.text not in DEAD_KEYS and len(g.v_dia.input_txt) < 220: g.v_dia.input_txt += ev.text
        elif ev.type == pygame.KEYDOWN and not g.v_dia.waiting:
            if ev.key == pygame.K_RETURN and g.v_dia.input_txt.strip(): t = g.v_dia.input_txt.strip(); g.v_dia.input_txt = ''; send_ai(g, t, True)
            elif ev.key == pygame.K_BACKSPACE: g.v_dia.input_txt = g.v_dia.input_txt[:-1]
    else:
        handle_modal_event(g, ev)
