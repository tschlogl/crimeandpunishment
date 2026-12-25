"""Regras de busca de cada cenario (data/search_profiles.json). Uma busca vale por periodo: fechar e reabrir nao zera o relogio."""
import json
from game_state import BASE
from search_clues import scene_key
from psyche import shift
from skills import level

PROFILES = json.loads((BASE / 'data' / 'search_profiles.json').read_text(encoding='utf-8'))
DEFAULT = {'rule': 'calm', 'secs': 15, 'hold': 700, 'reward': {'rubles': 1}, 'clear': {}, 'pt': '', 'en': ''}
NAMES = {'rubles': ('Rublos', 'Rubles'), 'suspicion': ('Suspeita', 'Suspicion'), 'redemption': ('Redenção', 'Redemption'), 'dread': ('Pavor', 'Dread'), 'paranoia': ('Paranoia', 'Paranoia'),
         'guilt': ('Culpa', 'Guilt'), 'empathy': ('Empatia', 'Empathy'), 'pride': ('Orgulho', 'Pride'), 'rationalism': ('Racionalismo', 'Rationalism')}
GAZE = (3400, 900, 2100)  # olhos baixos, erguendo, olhando


def apply_fx(state, fx):
    """Soma um dicionario de efeitos no estado, sempre entre 0 e 100."""
    for k, v in fx.items():
        if k == 'rubles': state.rubles = max(0, state.rubles + v)
        elif k in state.traits: shift(state, k, v)
        else: setattr(state, k, max(0, min(100, getattr(state, k) + v)))


def fx_text(fx, pt):
    return ', '.join(f"{v:+d}{'' if k == 'rubles' else '%'} {NAMES[k][0 if pt else 1] if k != 'rubles' or abs(v) != 1 else ('Rublo' if pt else 'Ruble')}" for k, v in fx.items())


def slot(state): return f'{state.location}|{state.day}|{state.turn_idx}'


class SearchRun:
    """Estado de uma busca: relogio que so anda quando nada esta na tela, tentativas, fosforos e atencao."""
    def __init__(self, state):
        self.key, self.p = slot(state), PROFILES.get(scene_key(state.location), DEFAULT); self.rule = self.p['rule']; ob = level(state, 'Observation')
        self.p = dict(self.p, hold=int(self.p.get('hold', 700) * (1 - 0.07 * ob)), **({'secs': self.p['secs'] + 1.5 * ob} if self.p.get('secs') else {}))   # Observacao: mao mais rapida e mais tempo
        self.t, self.tries, self.matches, self.attention, self.over = 0.0, self.p.get('tries', 0), self.p.get('matches', 0), 0.0, None

    def secs_left(self): return max(0.0, self.p.get('secs', 0) - self.t / 1000.0)
    def bonus_ok(self):
        """A recompensa do cenario depende de ter jogado bem a regra dele."""
        return {'calm': self.secs_left() > 0, 'steps': self.secs_left() > self.p.get('secs', 0) * 0.35, 'dark': self.matches >= self.p.get('matches', 0) - 1,
                'crowd': self.tries >= 2, 'watched': self.attention < 35}[self.rule]

    def gaze(self):
        """(fase, fracao) do vigia: 0 olhos baixos, 1 erguendo, 2 olhando."""
        ph = self.t % sum(GAZE)
        for i, d in enumerate(GAZE):
            if ph < d: return i, ph / d
            ph -= d
        return 0, 0.0

    def light(self):
        """Quanto resta da chama do fosforo atual, de 0 a 1."""
        return self.secs_left() / self.p['secs'] if self.rule == 'dark' and self.matches else 0.0

    def tick(self, dt, digging):
        """Avanca o relogio e devolve um aviso: 'match' (fosforo apagou) ou None. self.over diz como a busca acabou."""
        if self.over: return None
        self.t += dt
        if self.rule == 'steps' and self.secs_left() <= 0: self.over = 'caught'
        elif self.rule == 'watched':
            ph = self.gaze()[0]
            if digging: self.attention += dt * (0.058 if ph == 2 else 0.014 if ph == 1 else 0.0)
            else: self.attention = max(0.0, self.attention - dt * 0.004)
            if self.attention >= 100: self.over = 'caught'
        elif self.rule == 'dark' and self.secs_left() <= 0:
            self.matches -= 1; self.t = 0.0
            if self.matches <= 0: self.over = 'darkness'
            return 'match'
        return None

    def miss(self):
        """Vasculhar um canto vazio custa algo diferente em cada lugar."""
        if self.rule == 'crowd':
            self.tries -= 1
            if self.tries <= 0: self.over = 'crowd'
        elif self.rule == 'steps': self.t += 2500
        elif self.rule == 'dark': self.t += 1500
        elif self.rule == 'watched': self.attention = min(100.0, self.attention + 12)


OVER = {
    'caught': ({'suspicion': 6, 'dread': 8}, 'Você foi visto mexendo onde não devia. Largou tudo e recuou.', 'You were seen touching what you should not. You dropped everything and stepped back.'),
    'darkness': ({'dread': 7, 'paranoia': 2}, 'O último fósforo apagou. No escuro, algo respirou junto com você.', 'The last match went out. In the dark, something breathed along with you.'),
    'crowd': ({'suspicion': 3, 'dread': 4}, 'Já repararam em você. Melhor voltar mais tarde.', 'They have noticed you. Better to come back later.')}


def locked(state): return slot(state) in getattr(state, 'search_lock', [])


def lock(state): state.search_lock = [s for s in state.search_lock if s != slot(state)][-5:] + [slot(state)]
