import sys, pygame
from game_actions import apply_display, map_pos, refresh_env, pass_time, switch_lang
from dialogue_flow import start_talk, send_ai, leave_talk, do_special
from modal_events import handle_modal_event
from save_system import save_game
from impact import is_confession
from game_state import npc_label
import search_events, win_sound, local_acts, hub

DEAD_KEYS = {'~', '´', '`', '^', '¨'}

def talk_pick(g, act, tone):
    d = g.v_dia
    if act in ('EXIT_CHAT', 'NPC_LEFT'): leave_talk(g); refresh_env(g, False)
    elif tone == 'SPECIAL': do_special(g, act)
    else: g.state.record_tone(tone); send_ai(g, act, False, tone); d.used_opts.add(act)

def submit(g):
    d = g.v_dia; t = d.input_txt.strip(); pt = g.state.lang == 'pt'
    if not g.cfg.own_words: d.input_txt = ''; return
    if t and is_confession(t) and d.npc not in g.state.truth_told and not d.waiting and not d.ended:
        who = npc_label(d.npc, pt)
        def yes(): d.input_txt = ''; send_ai(g, t, True)
        g.ask('Contar a verdade?' if pt else 'Tell the truth?', f'Suas palavras soam como uma confissão. {who} vai saber o que você fez, e isso não se desfaz.' if pt else f'Your words sound like a confession. {who} will know what you did, and that cannot be undone.', 'CONTAR' if pt else 'TELL', yes); return
    if t and send_ai(g, t, True): g.v_dia.input_txt = ''

def handle_event(g, ev, mpos):
    if hasattr(ev, 'pos'): ev.pos = map_pos(g.win_surf, ev.pos)
    if ev.type == pygame.QUIT: pygame.quit(); sys.exit()
    if ev.type == pygame.KEYDOWN and ev.key == pygame.K_F11:
        ms = ['win', 'borderless']; g.cfg.display_mode = ms[(ms.index(g.cfg.display_mode) + 1) % 2]; g.win_surf = apply_display(g.cfg); g.cfg.save()
    if getattr(g, 'btn_mute', None) and g.btn_mute.clicked(ev): win_sound.unmute(); g.res.play_sfx('sfx_sino', 0.6); return
    if g.fade_ts or (g.mode == 'MOVE' and g.v_map.trip): return
    if g.mode == 'CONFIRM':
        esc = ev.type == pygame.KEYDOWN and ev.key == pygame.K_ESCAPE; act = next((k for k, b in g.v_story.btns if b.clicked(ev)), 'NO' if esc else None)
        if act: g.mode = g.confirm[3]; (g.confirm_fn() if act == 'YES' else None)
        return
    if g.mode == 'SCENE': g.v_scene.handle(g, ev); return
    if g.mode == 'READ': g.v_press.handle(g, ev); return
    if g.mode == 'NIGHT': g.v_night.handle(g, ev); return
    if g.mode == 'ITEMS': search_events.handle(g, ev); return
    if g.mode == 'DAWN' and g.v_journey.on(): g.v_journey.handle(g, ev); return
    if g.mode == 'DAWN':
        if g.v_story.ready() and (ev.type == pygame.MOUSEBUTTONDOWN or (ev.type == pygame.KEYDOWN and ev.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_ESCAPE))): g.mode = 'EXP'
        return
    if ev.type == pygame.KEYDOWN and ev.key == pygame.K_ESCAPE:
        if g.mode == 'OPT': g.cfg.save(); g.mode = g.opt_return; return
        if g.mode == 'ACH': g.mode = 'MENU'; return
        if g.mode == 'SLOTS': g.mode = g.v_slots.back; return
        if g.mode == 'DIA' and not g.v_dia.waiting: talk_pick(g, 'EXIT_CHAT', 'EXIT'); return
        if g.mode == 'BOOKS': g.mode = g.books_return
        elif g.mode in ('PROF','JRN','INV','MOVE','TALK'):
            g.mode = g.sub_return if g.mode in ('PROF','JRN') else ('DIA' if (g.mode=='INV' and g.v_inv.npc_mode) else 'EXP')
        elif g.mode in ('EXP','PAUSE'): g.mode = 'PAUSE' if g.mode == 'EXP' else 'EXP'
    if g.state and ev.type == pygame.KEYDOWN and g.mode in ('EXP','INV','PROF','JRN','MOVE'):
        if ev.key == pygame.K_i: (setattr(g, 'mode', 'EXP') if g.mode == 'INV' else (g.v_inv.open(g.state.inventory, False), setattr(g, 'mode', 'INV'))); return
        if ev.key == pygame.K_p: (setattr(g, 'mode', g.sub_return) if g.mode == 'PROF' else (setattr(g, 'sub_return', 'EXP'), setattr(g, 'mode', 'PROF'))); return
        if ev.key == pygame.K_j: (setattr(g, 'mode', g.sub_return) if g.mode == 'JRN' else (g.res.play_sfx('sfx_pagina'), setattr(g, 'sub_return', 'EXP'), setattr(g.v_jrn, 'scroll', 0), setattr(g, 'mode', 'JRN'))); return
        if ev.key == pygame.K_m: setattr(g, 'mode', 'EXP' if g.mode == 'MOVE' else 'MOVE'); g.v_map.sel_loc = None; return
        if ev.key == pygame.K_F2: switch_lang(g, 'pt' if g.state.lang=='en' else 'en'); g.notify('Idioma: Portugues (F2)' if g.state.lang=='pt' else 'Language: English (F2)'); return
    if g.state and g.mode in ('EXP','DIA'):
        if g.v_exp.btn_map and g.mode == 'EXP' and g.v_exp.btn_map.clicked(ev): g.v_map.sel_loc = None; g.mode = 'MOVE'; return
        if g.v_exp.btn_inv and g.v_exp.btn_inv.clicked(ev): g.v_inv.open(g.state.inventory, g.mode == 'DIA'); g.mode = 'INV'; return
        if g.v_exp.btn_prof and g.v_exp.btn_prof.clicked(ev): g.sub_return = g.mode; g.mode = 'PROF'; return
        if g.v_exp.btn_jrn and g.v_exp.btn_jrn.clicked(ev): g.res.play_sfx('sfx_pagina'); g.sub_return = g.mode; g.v_jrn.scroll = 0; g.mode = 'JRN'; return
    if g.mode == 'EXP':
        if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1 and 60 < ev.pos[1] < 650:
            who = g.v_exp.cast.hit(ev.pos)
            if who: start_talk(g, who); return
            g.v_exp.click_text()
        for act, b in g.v_exp.buttons:
            if b.clicked(ev):
                if act == 'WAIT':
                    g.res.play_sfx('sfx_relogio'); nxt = g.state.turns[min(3, g.state.turn_idx + 1)]; pass_time(g, 1)
                    if g.state: g.state.add_log(f'Waited until {nxt}.')
                elif act == 'NO_WAIT': g.notify('Aqui não dá para esperar um período inteiro. Procure um teto: seu quarto, a taberna, a pensão da sua mãe.' if g.state.lang == 'pt' else 'You cannot wait here for a whole period. Find a roof: your room, the tavern, your mother\'s lodgings.')
                elif act.split(':')[0] in hub.ACTS: hub.do(g, act)
                elif act in local_acts.ACTS: local_acts.do(g, act); save_game(g.state)
                elif act == 'MOVE': g.v_map.sel_loc = None; g.mode = 'MOVE'
                elif act == 'SLEEP':
                    g.res.play_sfx('sfx_relogio'); pass_time(g, 1)
                elif act == 'CONFESS': g.ask_end('public_confession')
                elif act == 'ITEMS': search_events.begin(g)
                else: g.mode = act
                return
    elif g.mode == 'DIA':
        if ev.type == pygame.MOUSEWHEEL: g.v_dia.scroll += ev.y
        elif ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
            hit = next(((t, tn) for t, tn, r in g.v_dia.prompt_btns if r.collidepoint(ev.pos)), None)
            if g.v_dia.talking(): g.v_dia.finish_line()
            elif hit: talk_pick(g, *hit)
            elif g.v_dia.btn_send and g.v_dia.btn_send.clicked(ev): submit(g)
        elif ev.type == pygame.TEXTINPUT and not g.v_dia.waiting and not g.v_dia.ended:
            if not g.v_dia.input_txt and ev.text.isdigit() and 1 <= int(ev.text) <= len(g.v_dia.prompt_btns): talk_pick(g, *g.v_dia.prompt_btns[int(ev.text) - 1][:2])
            elif g.cfg.own_words and ev.text not in DEAD_KEYS and len(g.v_dia.input_txt) < 220: g.v_dia.input_txt += ev.text
        elif ev.type == pygame.KEYDOWN and not g.v_dia.waiting:
            if ev.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                if g.v_dia.talking() and not g.v_dia.input_txt.strip(): g.v_dia.finish_line()
                elif g.v_dia.ended: talk_pick(g, 'NPC_LEFT', 'EXIT')
                else: submit(g)
            elif ev.key == pygame.K_BACKSPACE: g.v_dia.input_txt = g.v_dia.input_txt[:-1]
    else:
        handle_modal_event(g, ev)
