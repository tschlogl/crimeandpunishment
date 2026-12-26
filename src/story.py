"""Roteiro dos sete dias (data/story.json): um passo ativo por vez abre lugares e pessoas; entre os passos o jogador explora livremente."""
import json
from game_state import BASE, loc_label
from skills import gain

DATA = json.loads((BASE / 'data' / 'story.json').read_text(encoding='utf-8')); DAYS, SIDES = DATA['days'], DATA['sides']
PLACES = json.loads((BASE / 'data' / 'places.json').read_text(encoding='utf-8'))
TURN_PT = ('de manhã', 'à tarde', 'ao entardecer', 'à noite'); TURN_EN = ('in the morning', 'in the afternoon', 'in the evening', 'at night')


def is_garret(loc): return 'Garret' in loc and 'Stairwell' not in loc
def matches(key, loc): return is_garret(loc) if key == 'Garret' else key in loc and not (key == 'Pawnbroker' and 'Building' in loc)


def current(s):
    """O proximo passo do dia, ou None quando o dia ficou livre."""
    return next((b for b in DAYS.get(str(s.day), []) if b['id'] not in s.beats_done), None)


def is_open(s, loc): return loc == s.location or any(matches(k, loc) for k in (*DATA['start'], *s.opened))
def open_locs(s): return [l for l in s.locs if is_open(s, l)]


def unlock(s, keys):
    new = [k for k in keys if k not in s.opened]; s.opened += new
    for l in s.locs:
        if any(matches(k, l) for k in new): s.known_locs.add(l)
    return new


def finish(g, b, missed=False):
    s = g.state; s.beats_done.append(b['id']); new = unlock(s, b.get('opens', [])); i = 0 if s.lang == 'pt' else 1
    if missed: return
    if b.get('log'): s.add_log(b['log'][i]); g.notify(b['log'][i])
    if new: g.notify(('Agora você pode ir a: ' if i == 0 else 'You can now go to: ') + ', '.join(loc_label(l, i == 0) for l in s.locs if any(matches(k, l) for k in new)) + '.')
    gain(g, 'beat')


def on_talk(g, npc):
    b = current(g.state)
    if b and b['kind'] == 'talk' and any(k in npc for k in b['who']): finish(g, b)


def on_visit(g):
    b = current(g.state)
    if b and b['kind'] == 'visit' and not b.get('scene') and matches(b['loc'], g.state.location): finish(g, b)


def on_time(g, old_day):
    """Chamado quando o tempo anda. Passo perdido abre o caminho do mesmo jeito, mas sem lucidez e com um pouco de suspeita."""
    s = g.state; b = current(s)
    if s.day == old_day:
        if b and 'until' in b and s.turn_idx > b['until']: finish(g, b, True)
        return
    for b in DAYS.get(str(old_day), []):
        if b['id'] in s.beats_done: continue
        if b['kind'] == 'sleep': s.beats_done.append(b['id']); continue
        finish(g, b, True); s.suspicion = max(s.suspicion, min(99, s.suspicion + 3)); g.notify(('Você deixou para trás: ' if s.lang == 'pt' else 'You left behind: ') + b[s.lang][0] + ' (+3% ' + ('Suspeita' if s.lang == 'pt' else 'Suspicion') + ').')


def places(s, b):
    """Onde cumprir o passo agora. Lista de (lugar, turno); vazia quando ninguem esta ao alcance."""
    if b['kind'] == 'sleep': return [(l, s.turn_idx) for l in s.locs if is_garret(l)]
    if b['kind'] == 'visit': return [(l, max(s.turn_idx, b.get('from', 0))) for l in s.locs if matches(b['loc'], l)]
    out = []
    for t in range(s.turn_idx, 4):
        for n, d in s.chars.items():
            l = d.get('schedule', {}).get(s.turns[t])
            if any(k in n for k in b['who']) and l in s.locs and s.day >= d.get('min_day', 1) and (is_open(s, l) or any(matches(k, l) for k in b.get('opens', []))) and not (t == s.turn_idx and n in s.departed_npcs): out.append((l, t))
        if out: return out
    return out


def sides(s, secret=False):
    """Missoes paralelas abertas hoje. Os encontros (secret) nao aparecem na lista de objetivos: so quem esta no lugar certo os ve."""
    ok = __import__('book').ok; return [b for b in SIDES if (secret or not b.get('secret')) and b['day'] <= s.day <= b['to'] and b['id'] not in s.beats_done and ok(s, b.get('need', ''))]


def place_text(s, loc, k):
    """k: 'map' (o que se faz la) ou None (o que se ve agora, de dia ou de noite)."""
    d = next((v for n, v in PLACES.items() if n == loc or loc.startswith(n + ' (')), None); return d[k or ('night' if s.turn_idx > 1 else 'day')][0 if s.lang == 'pt' else 1] if d else ''


def side_here(s): return [b for b in sides(s, True) if matches(b['loc'], s.location) and s.turn_idx >= b.get('from', 0)]


def reachable(s, loc):
    """Aberto pelo roteiro, ou destino do passo atual ou de uma missao paralela."""
    b = current(s); return is_open(s, loc) or bool(b and loc in [l for l, _ in places(s, b)]) or any(matches(x['loc'], loc) for x in sides(s))


def headline(s):
    """(titulo, detalhe) para a faixa de objetivo."""
    pt = s.lang == 'pt'; b = current(s)
    if not b: return ('Dia livre', 'Explore, converse ou decida o seu destino.') if pt else ('Free day', 'Explore, talk, or settle your fate.')
    p = places(s, b)
    if b['kind'] == 'sleep' or not p: return b[s.lang][0], b[s.lang][1]
    l, t = p[0]; when = '' if t == s.turn_idx else ' ' + (TURN_PT if pt else TURN_EN)[t]
    return b[s.lang][0], f"{b[s.lang][1]} ({loc_label(l, pt)}{when})"


def migrate(s):
    """Saves de antes do roteiro: dias passados contam como vividos e todo lugar ja conhecido continua aberto."""
    s.beats_done = [b['id'] for d, bs in DAYS.items() if int(d) < s.day for b in bs] + ([] if s.day > 1 or s.turn_idx == 0 and not s.talk_count else ['d1_raz'])
    s.opened = list(DATA['start']); keys = {k for bs in DAYS.values() for b in bs for k in b.get('opens', [])}
    unlock(s, [k for k in sorted(keys) if any(matches(k, l) for l in s.known_locs)] + (['Haymarket'] if 'd1_raz' in s.beats_done else []))
