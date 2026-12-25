import sys, time
import json
from pathlib import Path
from telemetry import log_event
from search_clues import legacy_clues
SAVE_PATH = (Path(sys.executable).resolve().parent if getattr(sys, 'frozen', False) else Path(__file__).resolve().parent.parent) / 'saves' / 'slot1.json'
BACKUP = SAVE_PATH.with_name('slot1_anterior.json')
# slot1.json continua sendo o salvamento automatico, para os jogos antigos seguirem valendo
SLOTS = {'auto': SAVE_PATH, 'dawn': SAVE_PATH.with_name('inicio_do_dia.json'), 'prev': BACKUP, **{str(i): SAVE_PATH.with_name(f'jornada_{i}.json') for i in range(1, 7)}}
def has_save(): return any(p.exists() for p in SLOTS.values())
FIELDS = ('lang','day','turn_idx','location','suspicion','redemption','stage','razumikhin_visited','rubles','tea_bonus','inventory','journal','chronicle','traits','met_npcs','relations','searched_clues','truth_told','talk_used','talk_count','dread','panic_day','search_lock','cleared_scenes','nights_done','skills','points','insight','acts_used','beats_done','opened','flags','papers','papers_read')
OLD_NAMES = {'Pulcheria Raskolnikova':'Pulcheria Alexandrovna Raskolnikova','Avdotya (Dunya) Raskolnikova':'Dunya Raskolnikova'}
def read_save(path=None):
    try: d = json.loads((path or SAVE_PATH).read_text(encoding='utf-8')); return d if isinstance(d, dict) else None
    except (OSError, ValueError): return None
def backup_save():
    if SAVE_PATH.exists(): BACKUP.write_bytes(SAVE_PATH.read_bytes())
def write_safe(txt, path=None):
    """Grava num arquivo temporario e troca. Antivirus e indexador do Windows as vezes seguram o arquivo: insiste antes de desistir."""
    path = path or SAVE_PATH; tmp = path.with_suffix('.tmp')
    for _ in range(12):
        try: tmp.write_text(txt, encoding='utf-8'); tmp.replace(path); return True
        except OSError: time.sleep(0.02)
    log_event('SAVE_FAIL'); return False
def save_game(state, path=None):
    SAVE_PATH.parent.mkdir(parents=True, exist_ok=True)
    d = {k: getattr(state, k) for k in FIELDS}
    d['known_locs'] = list(getattr(state, 'known_locs', {state.location}))
    d['departed_npcs'] = list(getattr(state, 'departed_npcs', set()))
    d['collected_items'] = list(getattr(state, 'collected_items', set()))
    d['used_items'] = list(getattr(state, 'used_items', set()))
    write_safe(json.dumps(d, indent=2, ensure_ascii=False), path)
    log_event('SAVE_GAME', day=state.day, location=state.location)
def load_game(state, path=None):
    d = read_save(path)
    if not isinstance(d, dict): return False
    state.load_lang(d.get('lang', state.lang))
    for k in FIELDS[1:]:
        if k in d: setattr(state, k, d[k])
    for old, new in OLD_NAMES.items():
        r = state.relations.pop(old, None)
        if r and new not in state.relations: state.relations[new] = r
    state.met_npcs = [n for n in dict.fromkeys(OLD_NAMES.get(n, n) for n in state.met_npcs) if n in state.chars]
    if 'searched_clues' not in d:
        logged = {c.get('txt') for c in state.chronicle}; state.searched_clues = [c[0] for c in legacy_clues() if c[1] in logged]
    for sk in ('known_locs', 'departed_npcs', 'collected_items', 'used_items'):
        if sk in d: setattr(state, sk, set(d[sk]))
    if 'opened' not in d: __import__('story').migrate(state)
    log_event('LOAD_GAME', day=state.day, location=state.location); return True
