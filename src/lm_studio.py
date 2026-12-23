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
    t = re.sub(r'^\s*[\[\(<][^\[\]\(\)<>]{1,25}[\]\)>]\s*', '', t).strip()
    return emo, t

def query_npc_async(state, npc, history, cb):
    def _run():
        p = state.chars[npc]['persona']; g = state.chars[npc]['greeting']; turn = state.turns[state.turn_idx]
        lang_str = 'English' if state.lang == 'en' else 'Português do Brasil'
        tr = getattr(state, 'traits', {}); psy = ', '.join(f'{k}:{v}%' for k, v in tr.items())
        rel = getattr(state, 'relations', {}).get(npc, {'fam': 15, 'susp': 0})
        jrn = ' | '.join(getattr(state, 'journal', [])[-2:])
        met = getattr(state, 'met_npcs', [])
        unknown = [c for c in state.chars if c != 'Rodion Raskolnikov' and c != npc and not any(k in c for k in ('Razumikhin','Pulcheria','Dunya')) and c not in met]
        sys_p = f'{p}\nCurrent Timeline: Day {state.day}, {turn}, Location={state.location}, Stage={state.stage}, global_suspicion={state.suspicion}/100, redemption={state.redemption}/100.\nYour personal bond with Raskolnikov: familiarity={rel.get("fam",15)}%, personal_suspicion={rel.get("susp",0)}%. Raskolnikov psyche: [{psy}]. Recent events: [{jrn}]. Greeting: {g}.\nSTRICT TIMELINE RULE (NO BOOK SPOILERS): You ONLY know what happened so far in this playthrough. Characters Raskolnikov has NOT met yet: [{", ".join(unknown)}]. If asked about any character in that list (such as Sonya, Porfiry, Svidrigailov) or future events from Dostoevsky novel that have not happened yet, state clearly that you do not know who that is or have never heard of them.\nStart with [neutro], [preocupado], [raiva], [triste], [aliviado] or [desconfiado]. Max 3 short sentences in {lang_str}, no XML tags or <think>.\nEnd with: <<SUSPEITA:+0|REDENCAO:+0|ESTAGIO:manter>>'
        trim = history[-12:]
        while trim and trim[0]['role'] != 'user': trim.pop(0)
        msgs = [{'role': 'system', 'content': sys_p}] + trim
        last_err = ''
        for extra in ({'reasoning_effort': 'none'}, {}):
            payload = {'model': 'local-model', 'messages': msgs, 'temperature': 0.75, 'max_tokens': 450, **extra}
            req = urllib.request.Request(f'{BASE_URL}/chat/completions', data=json.dumps(payload).encode('utf-8'), headers={'Content-Type': 'application/json'})
            try:
                with urllib.request.urlopen(req, timeout=45) as r:
                    msg = json.loads(r.read().decode('utf-8'))['choices'][0]['message']
                    bruto = (msg.get('content') or msg.get('reasoning_content') or '').strip()
                    ds, dr, st = 0, 0, 'manter'
                    m = re.search(r'<<SUSPEITA:([+-]?\d+)\|REDENCAO:([+-]?\d+)\|ESTAGIO:([a-zA-Z0-9_]+)>>', bruto)
                    if m: ds, dr, st = int(m.group(1)), int(m.group(2)), m.group(3); bruto = re.sub(r'<<SUSPEITA:.*?>>', '', bruto).strip()
                    emo, txt = parse_emotion(bruto); cb(emo, txt or '...', ds, dr, st); return
            except urllib.error.HTTPError as e:
                last_err = f'HTTP {e.code}: ' + e.read().decode('utf-8', errors='ignore')[:140]
            except Exception as e:
                last_err = str(e); break
        cb('neutro', f'(LM Studio: {last_err})', 0, 0, 'manter')
    threading.Thread(target=_run, daemon=True).start()
