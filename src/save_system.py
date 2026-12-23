import json
from pathlib import Path
from telemetry import log_event
SAVE_FILE = Path(__file__).resolve().parent.parent / 'saves' / 'slot1.json'
def has_save(): return SAVE_FILE.exists()
def save_game(state):
    SAVE_FILE.parent.mkdir(exist_ok=True)
    data = {'lang':state.lang,'day':state.day,'turn_idx':state.turn_idx,'location':state.location,'known_locs':list(state.known_locs),'suspicion':state.suspicion,'redemption':state.redemption,'stage':state.stage,'razumikhin_visited':state.razumikhin_visited,'inventory':state.inventory,'traits':state.traits,'met_npcs':state.met_npcs,'relations':state.relations,'journal':state.journal,'chronicle':state.chronicle}
    SAVE_FILE.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding='utf-8')
    log_event('GAME_SAVED', location=state.location, day=state.day, turn=state.turn_idx)
def load_game(state):
    d = json.loads(SAVE_FILE.read_text(encoding='utf-8'))
    state.load_lang(d['lang']); state.day = d.get('day', 1); state.turn_idx, state.location = d['turn_idx'], d['location']
    state.known_locs = set(d.get('known_locs', [state.location]))
    state.suspicion, state.redemption, state.stage = d['suspicion'], d['redemption'], d['stage']
    state.razumikhin_visited, state.inventory = d['razumikhin_visited'], d['inventory']
    state.traits = d.get('traits', state.traits); state.met_npcs = d.get('met_npcs', state.met_npcs); state.relations = d.get('relations', state.relations); state.journal = d.get('journal', state.journal); state.chronicle = d.get('chronicle', state.chronicle)
    log_event('GAME_LOADED', location=state.location, day=state.day)
