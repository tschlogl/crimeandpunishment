import random

TONE_MAP = {
    'HOSTILE': ('pride', 'Persuasion'), 'DEFIANT': ('pride', 'Persuasion'), 'ACCUSATORY': ('pride', 'Observation'), 'DIRECT': ('pride', 'Persuasion'),
    'RATIONAL': ('rationalism', 'Academia'), 'PHILOSOPHICAL': ('rationalism', 'Academia'), 'FORMAL': ('rationalism', 'Academia'),
    'EMPATHIC': ('empathy', 'Persuasion'), 'CONCERNED': ('empathy', 'Persuasion'), 'PROTECTIVE': ('empathy', 'Persuasion'), 'POLITE': ('rationalism', 'Persuasion'),
    'GUILTY': ('guilt', 'Observation'), 'PLEADING': ('guilt', 'Observation'), 'SAD': ('guilt', 'Observation'), 'DESPERATE': ('guilt', 'Persuasion'), 'FATALISTIC': ('guilt', 'Academia'),
    'PARANOID': ('paranoia', 'Streetwise'), 'ANXIOUS': ('paranoia', 'Streetwise'), 'EVASIVE': ('paranoia', 'Streetwise'), 'CAUTIOUS': ('paranoia', 'Observation'), 'DELIRIOUS': ('paranoia', 'Streetwise'),
}
TONE_PT = {'HOSTILE': 'HOSTIL', 'DEFIANT': 'DESAFIADOR', 'ACCUSATORY': 'ACUSADOR', 'DIRECT': 'DIRETO', 'RATIONAL': 'RACIONAL', 'PHILOSOPHICAL': 'FILOSÓFICO',
           'FORMAL': 'FORMAL', 'EMPATHIC': 'EMPÁTICO', 'CONCERNED': 'ATENCIOSO', 'PROTECTIVE': 'PROTETOR', 'POLITE': 'EDUCADO', 'GUILTY': 'CULPADO', 'PLEADING': 'SUPLICANTE',
           'SAD': 'TRISTE', 'DESPERATE': 'DESESPERADO', 'FATALISTIC': 'FATALISTA', 'PARANOID': 'PARANOICO', 'ANXIOUS': 'ANSIOSO', 'EVASIVE': 'EVASIVO', 'CAUTIOUS': 'CAUTELOSO', 'DELIRIOUS': 'DELIRANTE', 'NEUTRAL': 'NEUTRO', 'NONSENSE': 'SEM SENTIDO'}


def tone_label(tone, pt): return TONE_PT.get(tone, tone) if pt else tone


def check_chance(state, npc, tone):
    tr_k, sk_k = TONE_MAP.get(tone, ('rationalism', 'Academia'))
    sk_v = state.skills.get(sk_k, 0) * 8
    diff = 60 if any(k in (npc or '') for k in ('Porfiry', 'Svidrigailov')) else (50 if any(k in (npc or '') for k in ('Ilya', 'Katerina', 'Volkov')) else 40)
    bond = (state.relations.get(npc, {}).get('fam', 15) - 30) // 5
    return max(15, min(95, 50 + (state.traits.get(tr_k, 40) - diff) + sk_v + bond))


def roll_check(state, npc, tone):
    pct = check_chance(state, npc, tone)
    return random.randint(1, 100) <= pct, pct
