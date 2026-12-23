import sys
import json
from pathlib import Path
from telemetry import log_event
SAVE_PATH = (Path(sys.executable).resolve().parent if getattr(sys, 'frozen', False) else Path(__file__).resolve().parent.parent) / 'saves' / 'slot1.json'
def has_save(): return SAVE_PATH.exists()
def save_game(state):
    SAVE_PATH.parent.mkdir(parents=True, exist_ok=True)
    d = {k: getattr(state, k) for k in ('lang','day','turn_idx','location','suspicion','redemption','stage','razumikhin_visited','rubles','tea_bonus','inventory','journal','chronicle','traits','met_npcs','relations')}
    d['known_locs'] = list(getattr(state, 'known_locs', {state.location}))
    d['departed_npcs'] = list(getattr(state, 'departed_npcs', set()))
    d['collected_items'] = list(getattr(state, 'collected_items', set()))
    d['used_items'] = list(getattr(state, 'used_items', set()))
    SAVE_PATH.write_text(json.dumps(d, indent=2, ensure_ascii=False), encoding='utf-8')
    log_event('SAVE_GAME', day=state.day, location=state.location)
def load_game(state):
    if not SAVE_PATH.exists(): return False
    d = json.loads(SAVE_PATH.read_text(encoding='utf-8'))
    state.load_lang(d.get('lang', state.lang))
    for k in ('day','turn_idx','location','suspicion','redemption','stage','razumikhin_visited','rubles','tea_bonus','inventory','journal','chronicle','traits','met_npcs','relations'):
        if k in d: setattr(state, k, d[k])
    for sk in ('known_locs', 'departed_npcs', 'collected_items', 'used_items'):
        if sk in d: setattr(state, sk, set(d[sk]))
    log_event('LOAD_GAME', day=state.day, location=state.location); return True
