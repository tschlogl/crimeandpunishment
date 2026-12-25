"""Cenas do livro (data/book/*.txt): leitura do texto, condicoes, efeitos e o momento em que cada uma acontece."""
import re, story
from game_state import BASE
from impact import LAW
from search_rules import apply_fx, NAMES

WHO = {'eu': ('Raskólnikov', 'Raskolnikov'), 'porfiry': ('Porfíri Petróvitch', 'Porfiry Petrovich'), 'sonya': ('Sônia', 'Sonya'), 'dunya': ('Dúnia', 'Dunya'), 'pulcheria': ('Pulkhéria Aleksándrovna', 'Pulcheria Alexandrovna'),
       'razumikhin': ('Razumíkhin', 'Razumikhin'), 'svidrigailov': ('Svidrigáilov', 'Svidrigailov'), 'katerina': ('Katerina Ivánovna', 'Katerina Ivanovna'), 'ilya': ('Iliá Petróvitch', 'Ilya Petrovich'), 'volkov': ('Oficial Volkov', 'Officer Volkov'),
       'nastasya': ('Nastácia', 'Nastasya'), 'zametov': ('Zamiótov', 'Zametov'), 'marmeladov': ('Marmeládov', 'Marmeladov'), 'luzhin': ('Lújin', 'Luzhin'), 'nikolai': ('Nikolai', 'Nikolai'), 'stranger': ('O desconhecido', 'The stranger'),
       'lebezyatnikov': ('Lebeziátnikov', 'Lebezyatnikov'), 'polenka': ('Pólenka', 'Polenka'), 'crowd': ('Alguém na multidão', 'Someone in the crowd'), 'clerk': ('O escrivão', 'The clerk'), 'vendor': ('O jornaleiro', 'The newsboy')}
NPC = {'porfiry': 'Porfiry', 'sonya': 'Sonya', 'dunya': 'Dunya', 'pulcheria': 'Pulcheria', 'razumikhin': 'Razumikhin', 'svidrigailov': 'Svidrigailov', 'katerina': 'Katerina', 'ilya': 'Ilya', 'volkov': 'Volkov'}
FX = re.compile(r'^([a-z]+)(\??)([+-]\d+)$')


def two(t): a, _, b = t.partition('||'); return [a.strip(), (b or a).strip()]


def line(raw):
    """'{cond} quem/rosto: pt || en' ou '- narracao pt || en'. Efeitos no fim, depois de ' ~ '."""
    m = re.match(r'^\{([^}]+)\}\s*(.*)$', raw); cond, raw = (m.group(1), m.group(2)) if m else ('', raw)
    raw, _, fx = raw.partition(' ~ '); st = {'t': 'line', 'if': cond, 'fx': fx.split(), 'who': '', 'face': 'neutro'}
    if raw.startswith('- '): st['tx'] = two(raw[2:]); return st
    head, _, body = raw.partition(': '); st['who'], _, face = head.partition('/'); st['face'] = face or 'neutro'; st['tx'] = two(body); return st


def parse(txt):
    out, sc, ch, tail = {}, None, None, None
    for full in txt.splitlines():
        raw = full.strip()
        if not raw or raw.startswith('#'): continue
        if raw.startswith('== '):
            p = [x.strip() for x in raw[3:].split('|')]; sc = {'id': p[0], 'bg': p[1], 'emo': p[2] if len(p) > 2 else '', 'when': ['', ''], 'title': ['', ''], 'steps': [], 'log': None}; out[p[0]] = sc; ch = tail = None
        elif raw.startswith(('when: ', 'title: ', 'log: ')): k, _, v = raw.partition(': '); sc[k] = two(v)
        elif re.match(r'^(\{[^}]+\})?\?', raw): ch = {'t': 'choice', 'opts': [], 'if': raw[1:raw.index('}')] if raw[0] == '{' else '', 'loop': 'loop' in raw}; sc['steps'].append(ch); tail = None
        elif raw.startswith('* '):
            o = line('- ' + re.sub(r'^(\{[^}]+\})\s*', '', raw[2:])); m = re.match(r'^\{([^}]+)\}', raw[2:]); o.update({'if': m.group(1) if m else '', 'reply': [], 'out': 'out' in o['fx']}); ch['opts'].append(o)
        elif raw.startswith('!'): ch = None; tail = {'t': 'game', 'if': '', 'g': raw[1:].strip(), 'win': [], 'lose': []}; sc['steps'].append(tail)
        elif raw[:2] in ('+ ', 'x ') and tail: tail['win' if raw[0] == '+' else 'lose'].append(line(raw[2:]))
        elif full.startswith('  ') and ch: ch['opts'][-1]['reply'].append(line(raw))
        else: ch = tail = None; sc['steps'].append(line(raw))
    return out


SCENES = {}
for _p in sorted((BASE / 'data' / 'book').glob('*.txt')): SCENES.update(parse(_p.read_text(encoding='utf-8')))


def ok(s, cond):
    """Condicoes: marca, !marca, dayN (a partir do dia), suspN, truth (Sonia sabe), pact, paper:id."""
    for c in filter(None, cond.split(',')):
        no = c.startswith('!'); c = c.lstrip('!')
        if re.match(r'^day\d$', c): v = s.day >= int(c[3])
        elif re.match(r'^susp\d+$', c): v = s.suspicion >= int(c[4:])
        elif c == 'truth': v = any('Sonya' in n for n in s.truth_told)
        elif c == 'pact': v = s.porfiry_pact_ready()
        elif c.startswith('paper:'): v = c[6:] in s.papers
        elif c.startswith('done:'): v = c[5:] in s.beats_done
        else: v = c in s.flags
        if v == no: return False
    return True


def apply(g, toks):
    """Aplica os efeitos de uma fala e devolve so o que aparece na tela."""
    s = g.state; shown = {}
    for t in toks:
        m = FX.match(t)
        if m and m.group(1) in NPC:
            n = next(k for k in s.chars if NPC[m.group(1)] in k); v = int(m.group(3)); s.update_relation(n, 0 if m.group(2) else v, v if m.group(2) else 0)
        elif m and m.group(1) in NAMES: shown[m.group(1)] = shown.get(m.group(1), 0) + int(m.group(3))
        elif t.startswith('#') and t[1:] not in s.flags: s.flags.append(t[1:])
        elif t.startswith('give:'):
            k = next(i for i in s.items if t[5:].lower() in i.lower())
            if k not in s.inventory: s.inventory.append(k); s.collected_items.add(k.lower())
        elif t.startswith('lose:'): s.inventory[:] = [i for i in s.inventory if t[5:].lower() not in i.lower()]
        elif t.startswith('press:') and t[6:] not in s.papers: s.papers.append(t[6:])
        elif t.startswith('open:'): story.unlock(s, [t[5:]])
        elif t.startswith('sfx_'): g.res.play_sfx(t)
        elif t == '@truth':
            n = next(k for k in s.chars if 'Sonya' in k)
            if n not in s.truth_told: __import__('truth').tell_truth(g, n, False)
        elif t == '@pact': s.flags.append('pact_sealed')
    apply_fx(s, shown); s.suspicion = min(99, s.suspicion); return shown


def play(g, sc, fn):
    g.v_scene.open(g.state, sc, fn); g.mode = 'SCENE'


def due(s):
    """Cena principal que acontece agora, neste lugar."""
    b = story.current(s)
    return b if b and b.get('scene') and story.matches(b['loc'], s.location) and s.turn_idx >= b.get('from', 0) else None


def auto(g):
    """Chamado a cada quadro na exploracao: chegar ao lugar certo na hora certa abre a cena."""
    b = due(g.state)
    if b: play(g, SCENES[b['scene']], lambda: close(g, b))


def close(g, b):
    from game_actions import refresh_env, trigger_ending
    from save_system import save_game
    s = g.state; g.mode = 'EXP'
    if b in story.SIDES: s.beats_done.append(b['id']); story.unlock(s, b.get('opens', [])); __import__('skills').gain(g, 'beat')
    else: story.finish(g, b)
    lg = SCENES[b['scene']]['log']
    if lg: s.add_log(lg[0 if s.lang == 'pt' else 1])
    if 'pact_sealed' in s.flags: trigger_ending(g, 'porfiry_pact'); return
    refresh_env(g, True); save_game(s)


def confess(g):
    """A confissao publica: a praca, a delegacia e a Siberia, antes da tela final."""
    from game_actions import trigger_ending
    fin = lambda: trigger_ending(g, 'public_confession'); epi = lambda: g.v_journey.play(g, 'siberia', lambda: play(g, SCENES['siberia'], fin)); st = lambda: play(g, SCENES['station'], epi)
    st() if 'Police' in g.state.location else play(g, SCENES['earth'], st)
