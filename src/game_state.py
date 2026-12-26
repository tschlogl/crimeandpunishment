import json, sys
from item_effects import apply_item
from pathlib import Path
from telemetry import log_event
from skills import START as SKILL_START
BASE = Path(sys._MEIPASS) if getattr(sys, 'frozen', False) else Path(__file__).resolve().parent.parent
DATA = BASE / 'data'
SCENES = {'Stairwell':'bg_stairwell.png','Garret':'bg_garret.png','Haymarket':'bg_haymarket.png','Tavern':'bg_tavern.png','Sonya':'bg_sonya_room.png','Porfiry':'bg_porfiry_office.png','Police Station':'bg_police_station.png','Apartment Building':'bg_pawnbroker_building.png','Pawnbroker':'bg_pawnbroker_apt.png','Bridge':'bg_bridge.png','Pulcheria':'bg_pulcheria.png','Katerina':'bg_katerina.png','Courtyard':'bg_courtyard.png','Lodging':'bg_svidrigailov.png','Kitchen':'bg_kitchen.png','Garden':'bg_garden.png','Empty Room':'bg_empty.png','Train':'bg_train.png','Dream':'bg_dream.png'}
CHARS_DIR = {'Sonya':'sonya','Porfiry':'porfiry','Dunya':'dunya','Svidrigailov':'svidrigailov','Razumikhin':'razumikhin','Pulcheria':'pulcheria','Katerina':'katerina','Ilya':'ilya','Volkov':'volkov','Raskolnikov':'raskolnikov'}
ITEMS_IMG = {'coin':'item_coin.png','handkerchief':'item_handkerchief.png','bottle':'item_bottle.png','old newspaper':'item_old_newspaper.png','Fresh Newspaper':'item_fresh_newspaper.png','Note':'item_note.png','axe':'item_axe.png','Testament':'item_bible.png','Cross':'item_cross.png','rag':'item_rag.png','letter':'item_letter.png','vodka':'item_vodka.png','bundle':'item_bundle.png'}
def match_asset(table, key, default):
    for k, v in table.items():
        if k in key: return v
    return default

PT_LOCS = {'Stairwell':'Escadaria','Garret':'Quarto de Raskólnikov','Courtyard':'Pátio Tranquilo','Haymarket':'Praça Sennáia','Tavern':'Taberna','Bridge':'Ponte Voznesensky','Apartment Building':'Prédio da Usurária','Pawnbroker':'Apto. da Usurária','Sonya':'Quarto de Sônia','Katerina':'Casa de Katerina','Porfiry':'Gabinete de Porfíri','Police Station':'Delegacia de Polícia','Pulcheria':'Pensão de Pulkhéria','Lodging':'Quarto de Svidrigáilov','Kitchen':'Cozinha da Patroa','Garden':'Jardim de Verão'}
def loc_label(name, pt):
    if pt:
        for k, v in PT_LOCS.items():
            if k in name: return v
    return name.split('(')[0].strip()
PT_NPCS = {'Sonya':'Sônia Marmeládova','Porfiry':'Porfíri Petróvitch','Dunya':'Dúnia Raskólnikova','Svidrigailov':'Arkádi Svidrigáilov','Razumikhin':'Dmítri Razumíkhin','Pulcheria':'Pulkhéria Aleksándrovna','Katerina':'Katerina Ivánovna','Ilya':'Escrivão Iliá','Volkov':'Oficial Volkov','Raskolnikov':'Rodion Raskólnikov'}
def npc_label(name, pt): return match_asset(PT_NPCS, name or '', name or '') if pt else (name or '')
class GameState:
    def __init__(self, lang='en'):
        self.lang, self.turns, self.turn_idx, self.day = lang, ['Morning','Afternoon','Evening','Night'], 0, 1
        self.dread, self.panic_day, self.search_lock, self.cleared_scenes, self.nights_done = 20, 0, [], [], []
        self.skills, self.points, self.insight, self.acts_used, self.beats_done, self.opened = dict(SKILL_START), 0, 0, [], [], ['Garret', 'Stairwell', 'Courtyard']
        self.flags, self.papers, self.papers_read = [], [], []   # escolhas nas cenas do livro, jornais guardados e ja lidos
        self.suspicion, self.redemption, self.stage, self.razumikhin_visited, self.rubles, self.tea_bonus = 15, 10, 'initial_turmoil', False, 15, False
        self.traits = {'pride': 40, 'rationalism': 50, 'empathy': 20, 'guilt': 30, 'paranoia': 35}
        self.met_npcs = ['Dmitri Razumikhin', 'Pulcheria Alexandrovna Raskolnikova', 'Dunya Raskolnikova']
        self.relations = {'Dmitri Razumikhin': {'fam': 55, 'susp': 5, 'emo': 'preocupado'}, 'Pulcheria Alexandrovna Raskolnikova': {'fam': 75, 'susp': 0, 'emo': 'neutro'}, 'Dunya Raskolnikova': {'fam': 65, 'susp': 0, 'emo': 'neutro'}}
        self.searched_clues, self.truth_told, self.talk_used, self.talk_count = list(), list(), dict(), dict()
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
    @property
    def suspicion(self): return self._susp
    @suspicion.setter
    def suspicion(self, v): self._susp = max(0, min(100 if self.day > 5 else 95, v))   # ate a confissao do pintor, Porfiri prefere deixa-lo solto: ninguem perde o miolo do livro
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
    def rel_stat(self, key, field='fam', default=0):
        for n, d in self.relations.items():
            if key in n: return d.get(field, default)
        return default
    def porfiry_pact_ready(self):
        return self.day >= 6 and self.rel_stat('Porfiry', 'fam', 0) >= 75 and self.rel_stat('Porfiry', 'susp', 0) <= 45
    def can_confess(self):
        if self.traits.get('pride', 40) > 85 or self.day < 6: return False
        g = self.traits.get('guilt', 30)
        if self.redemption >= 100 or (self.redemption >= 75 and g >= 80): return True
        if self.day >= 7 and any('Sonya' in n for n in self.truth_told): return True   # como no livro: quem contou a Sonia pode ir ate a praca
        return self.rel_stat('Sonya', 'fam', 0) >= 70 and self.redemption >= 60 and g >= 60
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
        if self.turn_idx < 3: self.turn_idx += 1; self.departed_npcs.clear(); self.talk_used.clear()
        log_event('TURN_NEXT', day=self.day, turn=self.turns[self.turn_idx])
    def sleep_next_day(self):
        self.day += 1; self.turn_idx = 0; self.departed_npcs.clear(); self.talk_used.clear()
        self.suspicion = min(100, self.suspicion + 8 - self.skills.get('Streetwise', 0))
        if self.day > 7 and self.stage != 'public_confession': self.suspicion = 100
        log_event('SLEEP_DAY', day=self.day, suspicion=self.suspicion)
    def advance(self, periods):
        """Avanca periodos; depois da madrugada amanhece outro dia. Retorna True se o dia virou."""
        day = self.day
        for _ in range(periods):
            if self.turn_idx < 3: self.next_turn()
            else: self.sleep_next_day()
            __import__('mind').drift(self)
        return self.day != day
    def npcs_here(self):
        t = self.turns[self.turn_idx]
        return [n for n, d in self.chars.items() if n != 'Rodion Raskolnikov' and n not in self.departed_npcs and self.day >= d.get('min_day', 1) and d.get('schedule',dict()).get(t) == self.location]
    def tone_info(self, tone):
        m = {'HOSTILE':('pride',10),'DEFIANT':('pride',10),'PARANOID':('paranoia',12),'ANXIOUS':('paranoia',10),'GUILTY':('guilt',12),'PLEADING':('guilt',9),'EMPATHIC':('empathy',12),'CONCERNED':('empathy',8),'RATIONAL':('rationalism',8),'PHILOSOPHICAL':('rationalism',8),'ACCUSATORY':('pride',6),'DIRECT':('pride',4),'EVASIVE':('paranoia',6),'CAUTIOUS':('paranoia',3),'DELIRIOUS':('paranoia',8),'PROTECTIVE':('empathy',8),'SAD':('guilt',6),'DESPERATE':('guilt',8),'FATALISTIC':('guilt',5),'POLITE':('empathy',3)}
        return m.get(tone, ('rationalism', 4))
    def record_tone(self, tone, mult=1.0):
        k, v = GameState.tone_info(None, tone); v = max(1, int(round(v * mult * (1.0 if self.traits[k] < 50 else 0.5 if self.traits[k] < 75 else 0.25)))); __import__('psyche').shift(self, k, v)
    def use_item(self, name): return apply_item(self, name)
