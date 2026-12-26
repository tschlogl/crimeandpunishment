"""Quem conta as novidades: Nastacia em casa, e outros com menos assunto. Tambem jornais, pechincha e missoes paralelas na barra de acoes."""
import json, random
import book, story
from game_state import BASE, loc_label
from save_system import save_game

G = json.loads((BASE / 'data' / 'gossip.json').read_text(encoding='utf-8')); PRESS = json.loads((BASE / 'data' / 'press.json').read_text(encoding='utf-8'))
ACTS = ('SIDE', 'NEWS', 'PAPER', 'HAGGLE')


def teller(s):
    """Quem fofoca aqui e agora."""
    for k, d in G.items():
        if any(story.matches(p, s.location) for p in d['where']) and s.turn_idx in d['turns'] and s.day >= d.get('day', 1): return k
    return None


def today(s): return next((p for p in PRESS if p.get('day') == s.day), None)


def available(s):
    i = 0 if s.lang == 'pt' else 1; out = [(f"SIDE:{b['id']}", (b['act'][i] if b.get('act') else ('Cena paralela', 'Side scene')[i]), True) for b in story.side_here(s)[:2]]; w = teller(s); p = today(s)
    if w: out.append((f'NEWS:{w}', book.WHO[w][i], True))
    if p and any(k in s.location for k in ('Haymarket', 'Tavern')) and p['id'] not in s.papers: out.append(('PAPER', ('Jornal (1 R)', 'Paper (1 R)')[i], s.rubles >= 1))
    if 'Haymarket' in s.location and f'haggle{s.day}' not in s.flags and s.turn_idx < 3: out.append(('HAGGLE', ('Pechinchar', 'Haggle')[i], True))
    return out


def hint(s):
    """O proximo passo, dito por quem viu voce passar."""
    b = story.current(s); xs = story.sides(s); out = []
    for x, main in ([(b, True)] if b and b['kind'] != 'sleep' else []) + [(x, False) for x in xs[:1]]:
        p = story.places(s, x); w = [loc_label(p[0][0], l) for l in (True, False)] if p else ['', '']; h = [[y[0][0].lower() + y[0][1:], y[1]] for y in (x['pt'], x['en'])]
        out.append([f"{('Antes de tudo' if main else 'E, se sobrar tempo')}: {h[0][0]}. {h[0][1]}" + (f" ({w[0]})" if w[0] else ''), f"{('First of all' if main else 'And if you have the time')}: {h[1][0]}. {h[1][1]}" + (f" ({w[1]})" if w[1] else '')])
    return out or [['Por hoje, mais nada. Vá dormir.', 'Nothing more for today. Go and sleep.']]


def scene(s, w):
    """Monta a conversa do dia: cumprimento, duas novidades ainda nao ouvidas, o proximo passo e a despedida."""
    d = G[w]; ln = lambda tx, face='neutro', fx=(): {'t': 'line', 'if': '', 'fx': list(fx), 'who': w, 'face': face, 'tx': tx}
    pool = [(k, n) for k, n in enumerate(d['news']) if book.ok(s, n.get('if', '')) and s.day <= n.get('to', 9) and f'{w}{k}' not in s.flags]; said = pool[:2]
    rep = [ln(n['tx'], fx=[f'#{w}{k}'] + n.get('fx', [])) for k, n in said] or [ln(d['dry'])]; t = lambda pt, en: [pt, en]
    opts = [{'t': 'line', 'tx': t('O que andam falando?', 'What are people saying?'), 'if': '', 'fx': [], 'reply': rep, 'out': False}]
    if d.get('hint'): opts.append({'t': 'line', 'tx': t('O que eu faço agora?', 'What should I do now?'), 'if': '', 'fx': [], 'reply': [ln(h) for h in hint(s)], 'out': False})
    if d.get('gift') and f'{w}gift{s.day}' not in s.flags: opts.append({'t': 'line', 'tx': d['gift']['ask'], 'if': '', 'fx': [f'#{w}gift{s.day}'], 'reply': [ln(d['gift']['tx'], fx=d['gift']['fx'])], 'out': False})
    opts.append({'t': 'line', 'tx': d['bye'], 'if': '', 'fx': ['out'], 'reply': [], 'out': True})
    return {'id': 'news', 'bg': s.location, 'emo': ('manha', 'tarde', 'noite', 'noite')[s.turn_idx], 'when': d['when'], 'title': list(book.WHO[w]), 'log': None, 'steps': [ln(random.Random(f'{s.day}{s.turn_idx}').choice(d['hello'])), {'t': 'choice', 'loop': True, 'if': '', 'opts': opts}]}


def back(g):
    from game_actions import refresh_env
    g.mode = 'EXP'; refresh_env(g, False); save_game(g.state)


def do(g, act):
    s = g.state; a, _, x = act.partition(':'); pt = s.lang == 'pt'
    if a == 'SIDE': b = next(b for b in story.SIDES if b['id'] == x); book.play(g, book.SCENES[b['scene']], lambda: book.close(g, b))
    elif a == 'NEWS': book.play(g, scene(s, x), lambda: back(g))
    elif a == 'PAPER':
        if s.rubles < 1: g.notify('Nem um rublo para o jornal.' if pt else 'Not even a rouble for the paper.'); return
        s.rubles -= 1; s.papers.append(today(s)['id']); g.res.play_sfx('sfx_pagina'); g.v_press.open(s, today(s)['id'], 'EXP'); g.mode = 'READ'; save_game(s)
    else:
        s.flags.append(f'haggle{s.day}')
        def fin():
            n = g.v_scene.last_offer; s.rubles += n; back(g); g.notify((f'Você guarda {n} rublos.' if n else 'Ele guarda a bolsa e vai embora.') if pt else (f'You pocket {n} roubles.' if n else 'He puts the purse away and leaves.'))
        g.v_scene.last_offer = 0; book.play(g, book.SCENES['haggle'], fin)
