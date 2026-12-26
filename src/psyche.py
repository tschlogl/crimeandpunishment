"""Os cinco tracos disputam a mesma mente: subir um empurra os opostos para baixo, e a soma nunca passa de CAP."""
import json
from game_state import BASE, GameState

CAP = 250
OPPOSE = {'pride': {'guilt': 0.40, 'empathy': 0.35}, 'rationalism': {'paranoia': 0.40, 'guilt': 0.15}, 'empathy': {'pride': 0.55, 'rationalism': 0.10},
          'guilt': {'pride': 0.50, 'rationalism': 0.20}, 'paranoia': {'rationalism': 0.50, 'empathy': 0.20}}
VOICES = json.loads((BASE / 'data' / 'voice_lines.json').read_text(encoding='utf-8'))


def shift(state, k, v):
    """Unico caminho para mexer num traco. Devolve o quanto ele mudou de fato."""
    t = state.traits; old = t[k]; t[k] = max(0, min(100, old + v)); up = t[k] - old
    if up <= 0: return up
    for o, f in OPPOSE[k].items(): t[o] = max(5, t[o] - int(round(up * f))) if t[o] > 5 else t[o]
    over = sum(t.values()) - CAP
    while over > 0:
        o = max((x for x in t if x != k), key=t.get); t[o] -= 1; over -= 1
    return up


def ranked(state): return sorted(state.traits, key=lambda k: -state.traits[k])


def grip(state):
    """Quantas das quatro falas a voz dominante ocupa: 1 a partir de 45%, 2 de 60%, 3 de 78%. Sempre sobra ao menos uma saida."""
    k = ranked(state)[0]; v = state.traits[k]; return k, 3 if v >= 78 else 2 if v >= 60 else 1 if v >= 45 else 0


def family(tone): return GameState.tone_info(None, tone)[0]


def pick_lines(state, pool, used, lang, seed=0):
    """Escolhe quatro falas (texto, tom, e_da_voz_dominante). pool: falas proprias do interlocutor, na ordem preferida."""
    dom, n = grip(state); lv = state.traits[dom]; own = VOICES[dom]; own = [v for v in own if v['min'] <= lv]; own = own[seed % len(own):] + own[:seed % len(own)] if own else []
    mine = [(v[lang], v['tone']) for v in own]; npc_dom = [o for o in pool if family(o[1]) == dom]; out = []
    def add(src, limit, ok=lambda o: True, voice=False):
        for o in src:
            if len(out) >= limit: return
            if o[0] not in used and ok(o) and all(o[0] != x[0] for x in out): out.append((o[0], o[1], voice))
    mixed = [x for p in zip(npc_dom, mine) for x in p] + npc_dom[len(mine):] + mine[len(npc_dom):]
    add(mixed, n, voice=True)
    add(pool, 4, lambda o: family(o[1]) != dom and state.traits[family(o[1])] >= 12 and all(o[1] != x[1] for x in out))
    add(pool, 4, lambda o: family(o[1]) != dom); add(pool, 4); add(mine, 4, voice=True)
    return out
