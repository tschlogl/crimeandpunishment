import json, re, threading, urllib.request, urllib.error
from difflib import SequenceMatcher
from canon_tracker import sonya_arc_rule
from impact import fair_tone, HARSH
from telemetry import log_event
from line_reader import read_line

HOST = 'http://localhost' + chr(58) + '1234'
EMOS = ['neutro', 'preocupado', 'raiva', 'triste', 'aliviado', 'desconfiado']
TOM = ['HOSTILE', 'DEFIANT', 'PARANOID', 'EVASIVE', 'GUILTY', 'PLEADING', 'EMPATHIC', 'CONCERNED', 'PROTECTIVE', 'DIRECT', 'RATIONAL', 'PHILOSOPHICAL', 'POLITE']
SCHEMA = {'type': 'json_schema', 'json_schema': {'name': 'fala', 'strict': True, 'schema': {'type': 'object', 'properties': {
    'emocao': {'type': 'string', 'enum': EMOS}, 'fala': {'type': 'string'},
    'tom_jogador': {'type': 'string', 'enum': TOM}, 'reacao': {'type': 'string', 'enum': ['aproxima', 'neutra', 'afasta']}},
    'required': ['emocao', 'fala', 'tom_jogador', 'reacao']}}}
_model = {'id': None, 'bad': set()}   # bad: modelos que gastam a resposta inteira pensando


def _get(path, timeout=4):
    with urllib.request.urlopen(HOST + path, timeout=timeout) as r: return json.loads(r.read().decode('utf-8'))


def pick_model():
    """Usa o modelo ja carregado; se nao houver, o menor modelo de conversa instalado (o LM Studio carrega sozinho)."""
    try: rows = [m for m in _get('/api/v0/models')['data'] if m.get('type') in ('llm', 'vlm') and m['id'] not in _model['bad']]
    except (urllib.error.HTTPError, KeyError, ValueError): return 'local-model'
    if not rows: return 'local-model'
    def size(m):
        n = re.findall(r'(\d+(?:\.\d+)?)b(?![a-z])', m['id'].lower()); return float(n[0]) if n else 99.0
    rows.sort(key=lambda m: (m.get('state') != 'loaded', size(m), m.get('type') != 'llm'))
    return rows[0]['id']


def clean_line(txt, npc=''):
    t = re.sub(r'<think>.*?</think>', '', txt or '', flags=re.I | re.S)
    t = re.sub(r'<<.*?(>>|$)', '', t, flags=re.S)
    t = re.sub(r'(SUSPEITA|REDENCAO|ESTAGIO|TOM|SAIR|OPTS)\s*:\s*[+\-\w]+\|?.*$', '', t, flags=re.S)
    t = re.sub(r'[\[<][^\]>]{1,40}[\]>]', '', t)
    names = [re.escape(w) for w in npc.split()] or ['NPC']
    t = re.sub(r'^\s*(?:(?:' + '|'.join(names) + r')\s*)+:\s*', '', t, flags=re.I)
    t = re.split(r'\n+\s*(?:Rodion|Rask[oó]lnikov)\s*:', t, maxsplit=1, flags=re.I)[0]
    t = re.sub(r'\s+', ' ', t).strip(' "“”'); t = re.sub(r'^[\s,;.:\-—]+(?=\w)', '', t)
    if len(t) > 420:
        cut = max(t.rfind(p, 0, 420) for p in '.!?…'); t = t[:cut + 1] if cut > 80 else t[:417] + '...'
    return t if re.search(r'\w{2}', t) else ''


def repeats(txt, history):
    low = txt.lower()
    for m in history:
        old = m['content'].lower()
        if old and len(low) > 14 and SequenceMatcher(None, low, old).ratio() > 0.72: return True
        if m['role'] == 'assistant' and len(old) > 30 and old[:40] in low: return True
    return False


def build_system(state, npc, note):
    pt = state.lang == 'pt'; rel = state.relations.get(npc, {'fam': 15, 'susp': 0}); fam = rel.get('fam', 15)
    bond = 'devoted ally' if fam >= 75 else ('warm' if fam >= 50 else ('guarded acquaintance' if fam >= 20 else 'hostile or cold'))
    unknown = [c for c in state.chars if c not in ('Rodion Raskolnikov', npc) and c not in state.met_npcs]
    lang = 'natural Brazilian Portuguese (use "você" or "o senhor", never "vós" or "tu"; spell names Ródia, Rodion, Sônia, Dúnia, Lújin, Porfíri)' if pt else 'English'
    truth = npc in state.truth_told
    arc = sonya_arc_rule(state, truth) if 'Sonya' in npc else ('Rodion has confessed the murder of the old pawnbroker to you. You remember it.' if truth else 'You have no proof and Rodion has not confessed the murder to you.')
    return (f'{state.chars[npc]["persona"]}\nScene: day {state.day} of 7, {state.turns[state.turn_idx]}, {state.location}, St. Petersburg, July 1866. '
            f'You are face to face with Rodion Raskolnikov; speak to him directly, never about him as if absent, never as him.\nYour bond with him: {bond}. Distrust of him: {rel.get("susp", 0)}%. {arc}\n'
            f'Rodion has not met: {", ".join(unknown) or "nobody relevant"}. Do not assume he has.\n{note}\n'
            f'Rules: react to his LAST line specifically. Never repeat your earlier lines or his. No greeting again. "fala" is 1 to 3 short spoken sentences in {lang}, no narration, no tags. '
            '"tom_jogador" is the tone of his last line; a plain question is DIRECT, not HOSTILE. "reacao": does that line bring you closer (aproxima), nothing (neutra) or push you away (afasta).')


def ask(state_view, npc, history, note):
    """Devolve dict(emo, txt, tone, reaction, err)."""
    msgs = [{'role': 'user', 'content': '(Rodion aproxima-se.)'}] + [{'role': m['role'], 'content': m.get('llm', m['content'])} for m in history[-11:]]
    if len(msgs) > 1 and msgs[1]['role'] == 'user': msgs.pop(0)
    err = ''
    for attempt in range(2):
        extra = '' if attempt == 0 else '\nIMPORTANT: your previous attempt repeated an old line. Say something new.'
        body = {'model': _model['id'], 'messages': [{'role': 'system', 'content': build_system(state_view, npc, note) + extra}] + msgs,
                'temperature': 0.7 + 0.2 * attempt, 'max_tokens': 260, 'response_format': SCHEMA, 'reasoning_effort': 'none'}
        try:
            if not _model['id']: body['model'] = _model['id'] = pick_model()
            req = urllib.request.Request(HOST + '/v1/chat/completions', data=json.dumps(body).encode('utf-8'), headers={'Content-Type': 'application/json'})
            with urllib.request.urlopen(req, timeout=90) as r: raw = json.loads(r.read().decode('utf-8'))['choices'][0]
            if not raw['message'].get('content') and raw.get('finish_reason') == 'length': _model['bad'].add(body['model']); _model['id'] = None; err = 'thinking'; continue
            raw = raw['message'].get('content') or ''
            try: d = json.loads(raw)
            except ValueError: d = {'fala': raw}
            txt = clean_line(str(d.get('fala', '')), npc)
            if txt and not repeats(txt, history):
                return {'emo': d.get('emocao') if d.get('emocao') in EMOS else 'neutro', 'txt': txt, 'tone': d.get('tom_jogador') if d.get('tom_jogador') in TOM else None, 'reaction': d.get('reacao', 'neutra'), 'err': ''}
            err = 'repeat'
        except urllib.error.HTTPError as e: err = f'HTTP {e.code}'; _model['id'] = None
        except Exception as e: err = type(e).__name__; _model['id'] = None; break
    return {'emo': None, 'txt': '', 'tone': None, 'reaction': 'neutra', 'err': err}


def query_npc_async(state, npc, history, note, player_txt, done, typed=False, judge=None):
    hist = [dict(m) for m in history]
    def _run():
        extra, tone, check = '', None, None
        if typed:
            try: _model['id'] = _model['id'] or pick_model()
            except Exception: pass
            mine = [m['content'] for m in hist if m['role'] == 'user']; heard = next((m['content'] for m in reversed(hist) if m['role'] == 'assistant'), '')
            tone = read_line(HOST, _model['id'], player_txt, heard, mine[:-1]); check, extra = judge(tone)
            if tone == 'NONSENSE': hist[-1]['llm'] = '(Rodion murmurs something feverish and senseless.)'
        try: res = ask(state, npc, hist, note + extra)
        except Exception as e: res = {'emo': None, 'txt': '', 'tone': None, 'reaction': 'neutra', 'err': type(e).__name__}
        res['tone'] = tone or fair_tone(res['tone'], player_txt); res['check'] = check
        if res['tone'] not in HARSH and res['reaction'] == 'afasta': res['reaction'] = 'neutra'
        if res['err']: log_event('LM_FALLBACK', npc=npc, error=res['err'])
        done(res)
    threading.Thread(target=_run, daemon=True).start()
