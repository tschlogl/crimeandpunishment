"""Formato dos textos de data/book/*.txt: nomes de quem fala, leitura das linhas e codigo da voz de cada fala."""
import hashlib, re

WHO = {'eu': ('Raskólnikov', 'Raskolnikov'), 'porfiry': ('Porfíri Petróvitch', 'Porfiry Petrovich'), 'sonya': ('Sônia', 'Sonya'), 'dunya': ('Dúnia', 'Dunya'), 'pulcheria': ('Pulkhéria Aleksándrovna', 'Pulcheria Alexandrovna'),
       'razumikhin': ('Razumíkhin', 'Razumikhin'), 'svidrigailov': ('Svidrigáilov', 'Svidrigailov'), 'katerina': ('Katerina Ivánovna', 'Katerina Ivanovna'), 'ilya': ('Iliá Petróvitch', 'Ilya Petrovich'), 'volkov': ('Oficial Volkov', 'Officer Volkov'),
       'nastasya': ('Nastácia', 'Nastasya'), 'zametov': ('Zamiótov', 'Zametov'), 'marmeladov': ('Marmeládov', 'Marmeladov'), 'luzhin': ('Lújin', 'Luzhin'), 'nikolai': ('Nikolai', 'Nikolai'), 'stranger': ('O desconhecido', 'The stranger'),
       'lebezyatnikov': ('Lebeziátnikov', 'Lebezyatnikov'), 'polenka': ('Pólenka', 'Polenka'), 'crowd': ('Alguém na multidão', 'Someone in the crowd'), 'clerk': ('O escrivão', 'The clerk'), 'vendor': ('O jornaleiro', 'The newsboy'),
       'dreamer': ('O sonhador', 'The dreamer'), 'mole': ('O homem do subsolo', 'The man from underground'), 'prince': ('O príncipe', 'The prince'), 'hermann': ('Hermann', 'Hermann'), 'landlady': ('Praskóvia Pávlovna', 'Praskovya Pavlovna'), 'akaky': ('Akáki Akákievitch', 'Akaky Akakievich')}
NPC = {'porfiry': 'Porfiry', 'sonya': 'Sonya', 'dunya': 'Dunya', 'pulcheria': 'Pulcheria', 'razumikhin': 'Razumikhin', 'svidrigailov': 'Svidrigailov', 'katerina': 'Katerina', 'ilya': 'Ilya', 'volkov': 'Volkov'}
FX = re.compile(r'^([a-z]+)(\??)([+-]\d+)$')


def voice_id(who, en):
    """Nome do arquivo de voz: sai de quem fala e do texto em ingles, entao texto novo nunca toca a voz velha."""
    return hashlib.md5(f'{who}|{en}'.encode('utf-8')).hexdigest()[:12]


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
