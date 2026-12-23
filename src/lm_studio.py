import json, re, threading, urllib.request, urllib.error

BASE_URL = 'http://localhost' + chr(58) + '1234/v1'
EMOS = 'neutro|preocupado|raiva|triste|aliviado|desconfiado|corpo'

def parse_emotion(raw):
    t = re.sub(r'<think>.*?</think>', '', raw, flags=re.I|re.S)
    t = re.sub(r'^\s*[\[\(]AÇÃO DO JOGADOR:.*?[\]\)]\s*', '', t, flags=re.I|re.S)
    emo = 'neutro'
    m = re.match(rf'^\s*[\[\(<]({EMOS})[\]\)>]\s*(.*)', t, flags=re.I|re.S)
    if m: emo, t = m.group(1).lower(), m.group(2)
    t = re.sub(rf'</?({EMOS})>', '', t, flags=re.I)
    return emo, re.sub(r'^\s*[\[\(<][^\[\]\(\)<>]{1,25}[\]\)>]\s*', '', t).strip()

def parse_opts(raw):
    opts, tones = list(), list()
    m = re.search(r'<<OPTS:(.*?)>>', raw, flags=re.S)
    if m:
        for part in m.group(1).split('|')[:3]:
            pm = re.match(r'^\s*(.*?)\s*[\[\(]([^\[\]\(\)]+)[\]\)]\s*$', part.strip())
            txt = pm.group(1).strip() if pm else re.sub(r'[\[\(].*?[\]\)]', '', part).strip()
            tn = pm.group(2).strip().upper() if pm else 'RATIONAL'
            if txt and not re.match(r'^(reply|fala|option|opcao)\s*\d*$', txt, flags=re.I):
                opts.append(txt[:68]); tones.append(tn)
    return opts, tones

def query_npc_async(state, npc, history, turn_info, cb):
    def _run():
        p = state.chars[npc]['persona']; g = state.chars[npc]['greeting']; turn = state.turns[state.turn_idx]
        lang_str = 'English' if state.lang == 'en' else 'Português do Brasil'
        ex_opts = '<<OPTS:Não me faça perguntas agora [ANXIOUS]|Você tem razão, estou exausto [SAD]|O que você realmente quer aqui? [HOSTILE]>>' if state.lang == 'pt' else '<<OPTS:Do not question me right now [ANXIOUS]|You are right, I am exhausted [SAD]|What do you really want here? [HOSTILE]>>'
        tr = getattr(state, 'traits', dict()); psy = ', '.join(f'{k}:{v}%' for k, v in tr.items())
        rel = getattr(state, 'relations', dict()).get(npc, {'fam': 15, 'susp': 0})
        jrn = ' | '.join(getattr(state, 'journal', list())[-2:])
        met = getattr(state, 'met_npcs', list())
        unknown = [c for c in state.chars if c != 'Rodion Raskolnikov' and c != npc and not any(k in c for k in ('Razumikhin','Pulcheria','Dunya')) and c not in met]
        sys_p = f'{p}\nTimeline: Day {state.day}, {turn}, Location={state.location}, Stage={state.stage}, global_suspicion={state.suspicion}/100, redemption={state.redemption}/100. Beat: {turn_info}.\nBond: familiarity={rel.get("fam",15)}%, personal_suspicion={rel.get("susp",0)}%. Psyche: [{psy}]. Recent: [{jrn}]. Greeting: {g}.\nSTRICT TIMELINE RULE: Raskolnikov has NOT met: [{", ".join(unknown)}]. If asked about them or unoccurred novel events, say you do not know them.\nStart with [neutro], [preocupado], [raiva], [triste], [aliviado] or [desconfiado]. Max 3 short sentences in {lang_str}, no XML tags.\nEnd with 3 concrete in-character player replies in {lang_str} (with English tone tag in brackets) like {ex_opts} followed by <<SUSPEITA:+0|REDENCAO:+0|ESTAGIO:manter|SAIR:nao>>'
        trim = history[-12:]
        while trim and trim[0]['role'] != 'user': trim.pop(0)
        msgs = [{'role': 'system', 'content': sys_p}] + trim; last_err = ''
        for extra in ({'reasoning_effort': 'none'}, dict()):
            payload = {'model': 'local-model', 'messages': msgs, 'temperature': 0.78, 'max_tokens': 520, **extra}
            req = urllib.request.Request(f'{BASE_URL}/chat/completions', data=json.dumps(payload).encode('utf-8'), headers={'Content-Type': 'application/json'})
            try:
                with urllib.request.urlopen(req, timeout=45) as r:
                    msg = json.loads(r.read().decode('utf-8'))['choices'][0]['message']
                    bruto = (msg.get('content') or msg.get('reasoning_content') or '').strip()
                    opts, tones = parse_opts(bruto); bruto = re.sub(r'<<OPTS:.*?>>', '', bruto, flags=re.S)
                    ds, dr, st, leave = 0, 0, 'manter', False
                    m = re.search(r'<<SUSPEITA:([+-]?\d+)\|REDENCAO:([+-]?\d+)\|ESTAGIO:([a-zA-Z0-9_]+)(?:\|SAIR:(sim|nao))?>>', bruto, flags=re.I)
                    if m:
                        ds, dr, st = int(m.group(1)), int(m.group(2)), m.group(3)
                        leave = (m.group(4) or 'nao').lower() == 'sim'
                        bruto = re.sub(r'<<SUSPEITA:.*?>>', '', bruto).strip()
                    emo, txt = parse_emotion(bruto); cb(emo, txt or '...', ds, dr, st, opts, tones, leave); return
            except urllib.error.HTTPError as e: last_err = f'HTTP {e.code}: ' + e.read().decode('utf-8', errors='ignore')[:120]
            except Exception as e: last_err = str(e); break
        cb('neutro', f'(LM Studio: {last_err})', 0, 0, 'manter', list(), list(), False)
    threading.Thread(target=_run, daemon=True).start()
