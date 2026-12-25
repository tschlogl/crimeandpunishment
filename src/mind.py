"""A mente de Raskolnikov: o pavor sobe e desce com o dia, ganha um rosto (medo, panico, vertigem, paranoia) e cobra as noites."""
import json, random
from game_state import BASE
from search_rules import apply_fx

DATA = json.loads((BASE / 'data' / 'mind.json').read_text(encoding='utf-8'))
NIGHTS = json.loads((BASE / 'data' / 'nights.json').read_text(encoding='utf-8'))
LABEL = {'calmo': ('Sereno', 'Composed', (150, 186, 160)), 'medo': ('Com medo', 'Afraid', (150, 176, 214)), 'panico': ('Em pânico', 'Panicking', (236, 104, 92)),
         'vertigem': ('Com vertigem', 'Reeling', (186, 156, 220)), 'paranoia': ('Perseguido', 'Hunted', (222, 168, 96))}


def target(s):
    """Para onde o pavor caminha: o que ele teme, o que fez e a hora do dia."""
    t = s.traits; return min(100, t['paranoia'] * 0.42 + s.suspicion * 0.34 + t['guilt'] * 0.24 + (10 if s.turn_idx == 3 else 0) - s.redemption * 0.10)


def drift(s): s.dread = int(max(0, min(100, round(s.dread + (target(s) - s.dread) * 0.35))))


def feeling(s):
    """Emocao que domina agora. Abaixo de 35 a mente aguenta."""
    d = s.dread; t = s.traits
    if d < 35: return 'calmo'
    if d >= 78: return 'panico'
    if any(k in s.location for k in ('Bridge', 'Stairwell', 'Building')) or t['guilt'] > max(t['paranoia'], s.suspicion) + 10: return 'vertigem'
    return 'paranoia' if t['paranoia'] >= 60 or s.suspicion >= 55 else 'medo'


def level(s): return 0.0 if s.dread < 35 else min(1.0, (s.dread - 25) / 65.0)


def intrusion(s):
    """Frase que se intromete na descricao do lugar quando o pavor e alto."""
    if s.dread < 45: return ''
    rnd = random.Random(f'{s.day}{s.turn_idx}{s.location}'); return rnd.choice(DATA['thoughts'][feeling(s)])[0 if s.lang == 'pt' else 1]


def whispers(s): return [w[0 if s.lang == 'pt' else 1] for w in DATA['whispers']]


def panic_due(s): return s.dread >= 82 and s.panic_day != s.day and s.day <= 7


def night_for(s, day): return NIGHTS.get(str(day)) if str(day) not in s.nights_done else None


def settle(s, night, won, choice):
    """Fecha a noite: resultado da prova, escolha e registro no diario."""
    lines = []
    for fx in ((night['win_fx'] if won else night['lose_fx']), choice['fx']): apply_fx(s, fx); lines.append(fx)
    s.add_log(choice['log'][0 if s.lang == 'pt' else 1]); return lines
