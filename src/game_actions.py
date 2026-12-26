import os, pygame
from manuscript import archive_book
from achievements import check_achievements
from save_system import save_game, SLOTS
from game_state import SCENES
from story_view import apply_day
import mind, story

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
    if g.state.porfiry_pact_ready() and 'pact_hint' not in g.state.flags:
        g.state.flags.append('pact_hint'); m = 'Porfíri baixou a guarda. Talvez aceite ouvir uma proposta sua.' if g.state.lang == 'pt' else 'Porfiry has lowered his guard. He might hear out a proposal from you.'; g.state.add_log(m); g.notify(m)
    t = g.state.turns[g.state.turn_idx]; info = g.state.locs[g.state.location]
    eff = info.get('time_effects', {}).get(t, '')
    if reset and mind.panic_due(g.state): panic(g)
    g.v_exp.set_text(info['description'] + ' ' + story.place_text(g.state, g.state.location, None) + (' ' + eff if eff else ''), reset, mind.intrusion(g.state))

def new_day(g):
    """Depois de virar o dia: evento, cartela e auto-save. O oitavo dia nunca chega."""
    ev = apply_day(g.state)
    if g.state.suspicion >= 100 or not ev: refresh_env(g, True); return
    save_game(g.state); save_game(g.state, SLOTS['dawn']); refresh_env(g, True); g.res.play_sfx('sfx_sino', 0.8); g.v_journey.play(g, str(g.state.day), g.v_story.open)

def panic(g):
    """Ataque de panico: no maximo um por dia, quando o pavor transborda."""
    g.state.panic_day = g.state.day; key = next((k for k in SCENES if k in g.state.location), 'Garret')
    g.v_night.open(dict(mind.DATA['panic'], bg=key), lambda: (save_game(g.state), refresh_env(g, True))); g.mode = 'NIGHT'

def night_then(g, day, fn):
    """Algumas noites Raskolnikov nao atravessa dormindo: a cena acontece antes de o dia virar na tela."""
    n = mind.night_for(g.state, day)
    if not n: fn(); return
    g.state.nights_done.append(str(day)); away = 'Garret' not in g.state.location
    g.v_night.open(n, fn, ('Você volta ao quarto pelas ruas vazias e se deita sem tirar o casaco.', 'You go back to your room through empty streets and lie down without taking off your coat.') if away else None); g.mode = 'NIGHT'

def pass_time(g, periods):
    if g.state.turn_idx == 3 and mind.night_for(g.state, g.state.day): night_then(g, g.state.day, lambda: pass_time(g, periods)); return
    day = g.state.day; turned = g.state.advance(periods); story.on_time(g, day)
    if turned: g.state.location = next(l for l in g.state.locs if story.is_garret(l)); new_day(g)
    else: save_game(g.state); refresh_env(g, True)

def switch_lang(g, nl):
    old_keys = list(g.state.locs.keys()) if g.state else list()
    idx = old_keys.index(g.state.location) if (g.state and g.state.location in old_keys) else 0
    g.i18n.load(nl); g.cfg.lang = nl; g.cfg.save()
    if g.state:
        g.state.load_lang(nl); new_keys = list(g.state.locs.keys())
        g.state.location = new_keys[min(idx, len(new_keys) - 1)]; refresh_env(g, False)
