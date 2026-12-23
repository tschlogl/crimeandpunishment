import random

TONE_MAP = {
    'HOSTILE': ('pride', 'Persuasion'), 'DEFIANT': ('pride', 'Persuasion'),
    'RATIONAL': ('rationalism', 'Academia'), 'PHILOSOPHICAL': ('rationalism', 'Academia'),
    'EMPATHIC': ('empathy', 'Persuasion'), 'CONCERNED': ('empathy', 'Persuasion'),
    'GUILTY': ('guilt', 'Observation'), 'PLEADING': ('guilt', 'Observation'),
    'PARANOID': ('paranoia', 'Streetwise'), 'ANXIOUS': ('paranoia', 'Streetwise'),
}

def check_chance(state, npc, tone):
    tr_k, sk_k = TONE_MAP.get(tone, ('rationalism', 'Academia'))
    tr_v = state.traits.get(tr_k, 40)
    sk_v = state.chars.get('Rodion Raskolnikov', {}).get('skills', {}).get(sk_k, 1) * 8
    diff = 70 if any(k in (npc or '') for k in ('Porfiry', 'Svidrigailov')) else (55 if any(k in (npc or '') for k in ('Ilya', 'Katerina')) else 45)
    return max(15, min(95, 50 + (tr_v - diff) + sk_v))

def roll_dialogue_check(g, npc, tone):
    pct = check_chance(g.state, npc, tone)
    ok = (random.randint(1, 100) <= pct)
    pt = (g.state.lang == 'pt')
    if ok:
        if tone in ('EMPATHIC', 'CONCERNED', 'GUILTY', 'PLEADING'):
            g.state.redemption = min(100, g.state.redemption + 3)
        else:
            g.state.suspicion = max(0, g.state.suspicion - 2)
        g.state.update_relation(npc, 3, 0)
        g.notify(f"{'Teste de Pericia SUCESSO' if pt else 'Skill Check SUCCESS'} ({pct}%)")
    else:
        if any(k in (npc or '') for k in ('Porfiry', 'Ilya')):
            g.state.suspicion = min(100, g.state.suspicion + 2)
        else:
            g.state.traits['paranoia'] = min(100, g.state.traits.get('paranoia', 0) + 3)
        g.notify(f"{'Teste de Pericia FALHA' if pt else 'Skill Check FAILED'} ({pct}%)")
    return ok, pct
