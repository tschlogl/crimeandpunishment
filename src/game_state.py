import json, sys
from pathlib import Path
from telemetry import log_event
BASE = Path(sys._MEIPASS) if getattr(sys, 'frozen', False) else Path(__file__).resolve().parent.parent
DATA = BASE / 'data'
SCENES = {'Garret':'bg_garret.png','Stairwell':'bg_stairwell.png','Haymarket':'bg_haymarket.png','Tavern':'bg_tavern.png','Sonya':'bg_sonya_room.png','Police Station':'bg_police_station.png','Porfiry':'bg_porfiry_office.png','Apartment Building':'bg_pawnbroker_building.png','Pawnbroker':'bg_pawnbroker_apt.png','Bridge':'bg_bridge.png','Pulcheria':'bg_pulcheria.png','Katerina':'bg_katerina.png','Courtyard':'bg_courtyard.png','Lodging':'bg_svidrigailov.png'}
CHARS_DIR = {'Raskolnikov':'raskolnikov','Sonya':'sonya','Porfiry':'porfiry','Dunya':'dunya','Svidrigailov':'svidrigailov','Razumikhin':'razumikhin','Pulcheria':'pulcheria','Katerina':'katerina','Ilya':'ilya','Volkov':'volkov'}
ITEMS_IMG = {'coin':'item_coin.png','handkerchief':'item_handkerchief.png','bottle':'item_bottle.png','old newspaper':'item_old_newspaper.png','Fresh Newspaper':'item_fresh_newspaper.png','Note':'item_note.png','axe':'item_axe.png','Testament':'item_bible.png','Cross':'item_cross.png','rag':'item_rag.png','letter':'item_letter.png','vodka':'item_vodka.png','bundle':'item_bundle.png'}
def match_asset(table, key, default):
    for k, v in table.items():
        if k in key: return v
    return default
class GameState:
    def __init__(self, lang='en'):
        self.lang, self.turns, self.turn_idx, self.day = lang, ['Morning','Afternoon','Evening','Night'], 0, 1
        self.suspicion, self.redemption, self.stage, self.razumikhin_visited, self.rubles, self.tea_bonus = 15, 10, 'initial_turmoil', False, 15, False
        self.traits = {'pride': 40, 'rationalism': 50, 'empathy': 20, 'guilt': 30, 'paranoia': 35}
        self.met_npcs = ['Dmitri Razumikhin', 'Pulcheria Raskolnikova', 'Avdotya (Dunya) Raskolnikova']
        self.relations = {'Dmitri Razumikhin': {'fam': 65, 'susp': 5, 'emo': 'preocupado'}, 'Pulcheria Raskolnikova': {'fam': 85, 'susp': 0, 'emo': 'neutro'}, 'Avdotya (Dunya) Raskolnikova': {'fam': 85, 'susp': 0, 'emo': 'neutro'}}
        self.departed_npcs, self.collected_items, self.used_items = set(), set(), set()
        self.journal = ['July 7, 1866 - Morning: Awoke feverish in the garret under the roof.']
        self.chronicle = [{'day': 1, 'turn': 'Morning', 'who': 'NARRATOR', 'txt': 'Awoke feverish in the garret under the roof.'}]
        self.load_lang(lang)
        rask = self.chars['Rodion Raskolnikov']
        self.location = rask['default_location']
        self.known_locs = {self.location} | set(self.locs[self.location].get('exits', dict()).keys())
        self.inventory = list()
        for it in rask['inventory_items']:
            if it['name'] not in self.inventory: self.inventory.append(it['name']); self.collected_items.add(it['name'].lower())
        log_event('STATE_INIT', location=self.location, inv_count=len(self.inventory))
    def date_str(self): return f'July {6 + self.day}, 1866 - {self.turns[self.turn_idx]}'
    def add_log(self, msg):
        entry = f'{self.date_str()}: {msg}'
        if not self.journal or self.journal[-1] != entry: self.journal.append(entry); self.add_story('NARRATOR', msg)
    def add_story(self, who, txt):
        if txt and txt.strip():
            if who not in ('NARRATOR', 'Rodion Raskolnikov'):
                if who not in self.met_npcs: self.met_npcs.append(who)
                self.relations.setdefault(who, {'fam': 15, 'susp': 0, 'emo': 'neutro'})
            self.chronicle.append({'day': self.day, 'turn': self.turns[self.turn_idx], 'who': who, 'txt': txt.strip()})
    def update_relation(self, npc, dfam=8, dsusp=0, emo=None):
        if npc not in self.met_npcs: self.met_npcs.append(npc)
        r = self.relations.setdefault(npc, {'fam': 15, 'susp': 0, 'emo': 'neutro'})
        r['fam'] = max(0, min(100, r['fam'] + dfam)); r['susp'] = max(0, min(100, r['susp'] + dsusp))
        if emo: r['emo'] = emo
    def can_confess(self):
        return self.traits.get('pride', 0) <= 85 and (self.redemption >= 100 or (self.redemption >= 75 and self.traits.get('guilt', 0) >= 80))
    def load_lang(self, lang):
        self.lang = lang; sfx = '_pt' if lang == 'pt' else ''
        self.chars = json.loads((DATA / f'characters{sfx}.json').read_text(encoding='utf-8'))
        self.locs = json.loads((DATA / f'locations{sfx}.json').read_text(encoding='utf-8'))
        self.items = json.loads((DATA / f'items{sfx}.json').read_text(encoding='utf-8'))
    def available_items(self, loc=None):
        l_obj = self.locs.get(loc or self.location, dict())
        inv_low = {x.lower() for x in self.inventory}
        out = list()
        for it in l_obj.get('items_present', list()):
            nm = it['name'].lower()
            if nm not in self.collected_items and nm not in inv_low: out.append(it)
        return out
    def next_turn(self):
        if self.turn_idx < 3: self.turn_idx += 1; self.departed_npcs.clear()
        log_event('TURN_NEXT', day=self.day, turn=self.turns[self.turn_idx])
    def sleep_next_day(self):
        self.day += 1; self.turn_idx = 0; self.departed_npcs.clear()
        self.suspicion = min(100, self.suspicion + 8)
        if self.day > 7 and self.stage != 'public_confession': self.suspicion = 100
        log_event('SLEEP_DAY', day=self.day, suspicion=self.suspicion)
    def npcs_here(self):
        t = self.turns[self.turn_idx]
        return [n for n, d in self.chars.items() if n != 'Rodion Raskolnikov' and n not in self.departed_npcs and self.day >= d.get('min_day', 1) and d.get('schedule',dict()).get(t) == self.location]
    def tone_info(self, tone):
        m = {'HOSTILE':('pride',10),'DEFIANT':('pride',10),'PARANOID':('paranoia',12),'ANXIOUS':('paranoia',10),'GUILTY':('guilt',12),'PLEADING':('guilt',9),'EMPATHIC':('empathy',12),'CONCERNED':('empathy',8),'RATIONAL':('rationalism',10),'PHILOSOPHICAL':('rationalism',10)}
        return m.get(tone, ('rationalism', 4))
    def record_tone(self, tone):
        k, v = self.tone_info(tone); self.traits[k] = min(100, self.traits[k] + v)
    def use_item(self, name):
        eff = self.items.get(name,dict()).get('use_effect_player',''); desc = self.items.get(name,dict()).get('description','')
        log_event('ITEM_USE', item=name, effect=eff)
        if eff == 'drink_vodka_for_oblivion':
            if name in self.inventory: self.inventory.remove(name)
            self.suspicion = max(0, self.suspicion - 10); self.redemption = max(0, self.redemption - 5)
            return 'Cheap vodka numbs your fever (-10% Suspicion, -5% Redemption).'
        if eff in self.used_items: return desc
        self.used_items.add(eff)
        if eff == 'reread_letter_and_feel_familial_pressure':
            self.redemption = min(100, self.redemption + 10); return 'Letter reminds you of Dunya (+10% Redemption).'
        if eff == 'grip_axe_and_reminisce_horror':
            self.suspicion = min(100, self.suspicion + 15); self.redemption = max(0, self.redemption - 10)
            return 'The cold axe brings back the horror (+15% Suspicion, -10% Redemption).'
        if eff == 'reflect_on_faith_and_redemption':
            self.redemption = min(100, self.redemption + 20); return 'Cypress cross feels warm (+20% Redemption).'
        return desc
