import os, pygame
from manuscript import archive_book
from achievements import check_achievements
from save_system import save_game
from story_view import apply_day

W, H = 1280, 720

def trigger_ending(g, end_k='captured'):
    if g.mode == 'END': return
    g.toast, g.toast_queue = '', []
    g.state.stage = end_k if end_k != 'captured' else g.state.stage; g.dia_token += 1; g.v_dia.waiting = False; g.fade_ts, g.fade_next = 0, None
    g.last_book = archive_book(g.state, end_k); check_achievements(g.state, end_k); g.v_story.open(end_k); g.res.play_sfx('sfx_sino'); g.mode = 'END'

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
    if g.state.stage in ('public_confession', 'porfiry_pact'): trigger_ending(g, g.state.stage); return
    if g.state.suspicion >= 100: trigger_ending(g, 'captured'); return
    t = g.state.turns[g.state.turn_idx]; info = g.state.locs[g.state.location]
    eff = info.get('time_effects', {}).get(t, '')
    g.v_exp.set_text(info['description'] + (' ' + eff if eff else ''), reset)

def new_day(g):
    """Depois de virar o dia: evento, cartela e auto-save. O oitavo dia nunca chega."""
    ev = apply_day(g.state)
    if g.state.suspicion >= 100 or not ev: refresh_env(g, True); return
    save_game(g.state); refresh_env(g, True); g.res.play_sfx('sfx_sino', 0.8); g.v_story.open(); g.mode = 'DAWN'

def pass_time(g, periods):
    if g.state.advance(periods): new_day(g)
    else: save_game(g.state); refresh_env(g, True)

def switch_lang(g, nl):
    old_keys = list(g.state.locs.keys()) if g.state else list()
    idx = old_keys.index(g.state.location) if (g.state and g.state.location in old_keys) else 0
    g.i18n.load(nl); g.cfg.lang = nl; g.cfg.save()
    if g.state:
        g.state.load_lang(nl); new_keys = list(g.state.locs.keys())
        g.state.location = new_keys[min(idx, len(new_keys) - 1)]; refresh_env(g, False)
