"""Acoes que so existem onde fazem sentido (cha na taberna, esmola na praca), mais as regras de onde da para esperar."""
from psyche import shift
from achievements import unlock_many

# id: (lugares, preco, rotulo pt, rotulo en)
ACTS = {'TEA': (('Tavern',), 2, 'Tomar chá', 'Drink tea'), 'FAMILY_TEA': (('Pulcheria',), 0, 'Chá em família', 'Family tea'),
        'ALMS': (('Haymarket',), 5, 'Dar esmola', 'Give alms'), 'HELP': (('Katerina',), 5, 'Ajudar as crianças', 'Help the children')}


def slot(s, act): return f'{act}|{s.day}|{s.turn_idx}'


def available(s):
    """Acoes do lugar atual: (id, rotulo, pode_agora)."""
    out = []
    for a, (places, cost, pt, en) in ACTS.items():
        if not any(p in s.location for p in places) or (a == 'FAMILY_TEA' and not any('Pulcheria' in n for n in s.npcs_here())): continue
        out.append((a, (pt if s.lang == 'pt' else en) + (f' ({cost} R)' if cost else ''), s.rubles >= cost and slot(s, a) not in s.acts_used))
    return out


def do(g, a):
    s = g.state; pt = s.lang == 'pt'; cost = ACTS[a][1]
    if slot(s, a) in s.acts_used: g.notify('Você já fez isso neste período.' if pt else 'You already did that this period.'); return
    if s.rubles < cost: g.notify('Você não tem rublos suficientes.' if pt else 'You do not have enough rubles.'); return
    s.rubles -= cost; s.acts_used = s.acts_used[-7:] + [slot(s, a)]; g.res.play_sfx('sfx_item')
    if a in ('TEA', 'FAMILY_TEA'):
        shift(s, 'paranoia', -8); s.suspicion = max(0, s.suspicion - 4); s.dread = max(0, s.dread - 10); s.tea_bonus = True
        if a == 'FAMILY_TEA': s.update_relation(next(n for n in s.chars if 'Pulcheria' in n), 4)
        g.notify('O chá quente alivia a febre: -8% Paranoia, -4% Suspeita, -10% Pavor e uma rodada a mais na próxima conversa.' if pt else 'Hot tea eases the fever: -8% Paranoia, -4% Suspicion, -10% Dread and one more beat in your next talk.'); return
    s.redemption = min(100, s.redemption + 8); shift(s, 'empathy', 8)
    if a == 'HELP': s.update_relation(next(n for n in s.chars if 'Katerina' in n), 12)
    s.add_log('Gave alms to the poor.')
    for x in unlock_many(['act_alms'], pt): g.notify(('Conquista: ' if pt else 'Achievement: ') + x)
    g.notify('Você dá o que tem: +8% Redenção, +8% Empatia.' if pt else 'You give what you have: +8% Redemption, +8% Empathy.')


def wait_ok(s):
    """Esperar um periodo inteiro pede um teto seguro: o quarto, a mesa da taberna, a pensao da mae ou a casa de Sonia, se ela confia em voce."""
    l = s.location; return ('Garret' in l and 'Stairwell' not in l) or 'Tavern' in l or 'Pulcheria' in l or ('Sonya' in l and s.rel_stat('Sonya') >= 40)
