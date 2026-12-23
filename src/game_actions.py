import os, pygame
from lm_studio import query_npc_async
from manuscript import archive_book

W, H = 1280, 720

def trigger_ending(g):
    end_k = 'public_confession' if g.state.stage == 'public_confession' else 'captured'
    g.last_book = archive_book(g.state, end_k)
    g.mode = 'END'

def apply_display(cfg):
    os.environ['SDL_VIDEO_CENTERED'] = '1'
    if cfg.display_mode != 'win':
        sizes = pygame.display.get_desktop_sizes()
        dw, dh = sizes[0] if sizes else (1280, 720)
        return pygame.display.set_mode((dw, dh), pygame.NOFRAME)
    return pygame.display.set_mode(cfg.res_wh, pygame.RESIZABLE)

def fit_rect(win_surf):
    rw, rh = win_surf.get_size(); sc = min(rw / W, rh / H); fw, fh = int(W * sc), int(H * sc)
    return ((rw - fw) // 2, (rh - fh) // 2, fw, fh)

def map_pos(win_surf, pos):
    ox, oy, fw, fh = fit_rect(win_surf)
    return (max(0, min(W - 1, int((pos[0] - ox) * W / max(1, fw)))), max(0, min(H - 1, int((pos[1] - oy) * H / max(1, fh)))))

def refresh_env(g, reset=True):
    if g.state.stage == 'public_confession' or g.state.suspicion >= 100: trigger_ending(g); return
    t = g.state.turns[g.state.turn_idx]; info = g.state.locs[g.state.location]
    eff = info.get('time_effects', {}).get(t, '')
    g.v_exp.set_text(info['description'] + ('\n\n' + eff if eff else ''), reset)

def send_ai(g, txt, typed=False):
    if g.v_dia.waiting or g.v_dia.ended or not txt.strip(): return
    g.v_dia.turns_used += 1
    if typed and g.v_dia.max_turns < 7: g.v_dia.max_turns += 1
    time_shifted = (g.v_dia.turns_used % 2 == 0)
    if time_shifted:
        g.state.next_turn()
        g.state.add_log(f'Conversation continued into {g.state.turns[g.state.turn_idx]}.')
    g.v_dia.history.append({'role': 'user', 'content': txt}); g.state.add_story('Rodion Raskolnikov', txt)
    g.v_dia.waiting = True; g.v_dia.last_line = g.i18n.t('chat.thinking')
    sched_out = time_shifted and (g.v_dia.npc not in g.state.npcs_here())
    final_beat = (g.v_dia.turns_used >= g.v_dia.max_turns) or sched_out
    t_info = f"{g.v_dia.turns_used}/{g.v_dia.max_turns}" + (" (FINAL TURN: time passed and you must leave now)" if final_beat else "")
    def _cb(emo, resp, ds, dr, st, opts, tones, leave):
        g.v_dia.emotion, g.v_dia.last_line = emo, resp
        g.v_dia.history.append({'role': 'assistant', 'content': resp}); g.state.add_story(g.v_dia.npc, resp)
        g.state.update_relation(g.v_dia.npc, 8, max(0, ds), emo)
        if opts: g.v_dia.dyn_opts, g.v_dia.dyn_tones = opts, tones
        g.v_dia.scroll = 0
        g.state.suspicion = max(0, min(100, g.state.suspicion + ds))
        g.state.redemption = max(0, min(100, g.state.redemption + dr))
        if time_shifted: g.notify(f"{g.state.date_str()}")
        if st and st != 'manter': g.state.stage = st; g.notify(f'Milestone: {st}')
        if ds > 0: g.notify(f'Suspicion +{ds}%')
        elif dr > 0: g.notify(f'Redemption +{dr}%')
        g.v_dia.waiting = False
        if final_beat or leave or g.state.relations.get(g.v_dia.npc, {}).get('susp', 0) >= 85:
            g.v_dia.ended = True; g.state.departed_npcs.add(g.v_dia.npc)
            g.state.add_log(f'{g.v_dia.npc} ended the conversation and left.')
        if g.state.stage == 'public_confession' or g.state.suspicion >= 100: trigger_ending(g)
    query_npc_async(g.state, g.v_dia.npc, list(g.v_dia.history), t_info, _cb)

def switch_lang(g, nl):
    old_keys = list(g.state.locs.keys()) if g.state else list()
    idx = old_keys.index(g.state.location) if (g.state and g.state.location in old_keys) else 0
    g.i18n.load(nl); g.cfg.lang = nl; g.cfg.save()
    if g.state:
        g.state.load_lang(nl); new_keys = list(g.state.locs.keys())
        g.state.location = new_keys[min(idx, len(new_keys) - 1)]; refresh_env(g, False)
