import sys
import html, json, re
from datetime import datetime
from pathlib import Path

BOOKS_DIR = (Path(sys.executable).resolve().parent if getattr(sys, 'frozen', False) else Path(__file__).resolve().parent.parent) / 'saves' / 'books'
EPIGRAPHS = {
    1: ("On an exceptionally hot evening early in July a young man came out of the garret in which he lodged in S. Place and walked slowly towards K. Bridge.", "Numa noite excepcionalmente quente do comeco de julho, um jovem saiu da agua-furtada onde morava na travessa S. e caminhou lentamente em direcao a ponte K."),
    2: ("Pain and suffering are always inevitable for a large intelligence and a deep heart.", "A dor e o sofrimento sao sempre inevitaveis para uma grande inteligencia e um coracao profundo."),
    3: ("To go wrong in one's own way is better than to go right in someone else's.", "Errar pelo proprio caminho e melhor do que acertar pelo caminho alheio."),
    4: ("Would not one tiny crime be wiped out by thousands of good deeds?", "Um crime minusculo nao seria apagado por milhares de boas acoes?"),
    5: ("If he has a conscience he will suffer for his mistake. That will be his punishment — as well as the prison.", "Se ele tiver consciencia, sofrera pelo proprio erro. Esse sera o seu castigo — alem da prisao.")
}

def get_epigraph(day, lang='en'):
    return EPIGRAPHS.get(((day - 1) % 5) + 1, EPIGRAPHS[1])[0 if lang == 'en' else 1]

def narrate_event(txt, pt=False):
    if m := re.match(r'^Arrived at (.+)\.$', txt):
        return f"Sem encontrar sossego em seus pensamentos febris, Raskolnikov atravessou as ruas abafadas ate alcancar {m.group(1)}." if pt else f"Finding no rest in his feverish thoughts, Raskolnikov crossed the stifling streets until he reached {m.group(1)}."
    if m := re.match(r'^Spoke with (.+)\.$', txt):
        return f"Ali, diante de {m.group(1)}, cada palavra parecia uma lamina testando os limites da sua propria consciencia." if pt else f"There, standing before {m.group(1)}, every spoken word felt like a blade testing the limits of his own conscience."
    if m := re.match(r'^Waited until (.+)\.$', txt):
        return f"As horas arrastaram-se pesadas como chumbo pela cidade ate cair o periodo de {m.group(1)}." if pt else f"The hours dragged like lead across the city until the turn of {m.group(1)} arrived."
    if 'hidden axe' in txt:
        return "Com as maos tremulas sob o sofa gasto, seus dedos tocaram o ferro frio e implacavel do machado escondido." if pt else "With trembling hands beneath the worn sofa, his fingers brushed against the cold, unforgiving iron of the hidden axe."
    if m := re.match(r'^Picked up (.+)\.$', txt):
        return f"Guardou consigo {m.group(1)}, como quem recolhe mais um fragmento de um destino inevitavel." if pt else f"He kept {m.group(1)} with him, gathering another fragment of an inescapable fate."
    return txt

def epilogue_prose(ending, pt=False):
    if ending == 'public_confession':
        return ("Na praca Sennaya, sob o olhar perplexo da multidao, Raskolnikov ajoelhou-se e beijou a terra que havia profanado. O peso sobre-humano do orgulho finalmente cedeu lugar a verdade, abrindo o longo caminho da Siberia e da redencao." if pt else "In Haymarket Square, beneath the bewildered gaze of the crowd, Raskolnikov knelt and kissed the earth he had defiled. The superhuman weight of pride finally gave way to truth, opening the long road to Siberia and redemption.")
    return ("Os passos firmes da policia ecoaram na escada estreita antes que houvesse tempo para fuga. Encurralado pelas proprias palavras e pelas provas implacaveis de Sao Petersburgo, Raskolnikov viu as portas da cela se fecharem — levando consigo o delirio que nenhuma lei humana poderia calar." if pt else "The heavy footsteps of the police echoed up the narrow stairwell before any escape could be attempted. Cornered by his own words and the relentless evidence of St. Petersburg, Raskolnikov watched the cell doors close — carrying within him a delirium no human law could silence.")

def build_book_data(state, ending=None):
    pt = (state.lang == 'pt'); end_k = ending or ('public_confession' if state.stage == 'public_confession' else ('captured' if state.suspicion >= 100 else 'ongoing'))
    end_title = ('Confissao Publica' if end_k == 'public_confession' else ('Encurralado pela Lei' if end_k == 'captured' else 'Jornada em Curso')) if pt else ('Public Confession' if end_k == 'public_confession' else ('Cornered by the Law' if end_k == 'captured' else 'Ongoing Journey'))
    dom = max(state.traits, key=state.traits.get)
    paras = []; cur_d = None
    for it in getattr(state, 'chronicle', []):
        d = it.get('day', 1)
        if d != cur_d:
            cur_d = d
            paras.append({'kind': 'ch', 'txt': f'Capitulo {d} - {d + 6} de Julho de 1866' if pt else f'Chapter {d} - July {d + 6}, 1866'})
            paras.append({'kind': 'epi', 'txt': f'"{get_epigraph(d, state.lang)}"'})
        who, tx = it.get('who', ''), it.get('txt', '')
        if who == 'NARRATOR': paras.append({'kind': 'nar', 'txt': narrate_event(tx, pt)})
        else: paras.append({'kind': 'dlg', 'who': who, 'txt': tx})
    if end_k in ('public_confession', 'captured'):
        paras.append({'kind': 'ch', 'txt': 'Epilogo - O Desfecho' if pt else 'Epilogue - The Reckoning'})
        paras.append({'kind': 'nar', 'txt': epilogue_prose(end_k, pt)})
    return {'id': datetime.now().strftime('%Y%m%d_%H%M%S'), 'date': datetime.now().strftime('%d/%m/%Y %H:%M'), 'lang': state.lang, 'ending': end_k, 'ending_title': end_title, 'archetype': dom, 'traits': dict(state.traits), 'days': state.day, 'paras': paras}

def archive_book(state, ending=None):
    BOOKS_DIR.mkdir(parents=True, exist_ok=True)
    data = build_book_data(state, ending)
    (BOOKS_DIR / f"conto_{data['id']}.json").write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding='utf-8')
    return data

def list_books():
    if not BOOKS_DIR.exists(): return []
    out = []
    for p in sorted(BOOKS_DIR.glob('conto_*.json'), reverse=True):
        try: out.append(json.loads(p.read_text(encoding='utf-8')))
        except Exception: pass
    return out

def export_book(state_or_book):
    data = state_or_book if isinstance(state_or_book, dict) else build_book_data(state_or_book)
    out = BOOKS_DIR.parent / f"Crime_and_Punishment_Conto_{data['id']}.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    pt = (data.get('lang') == 'pt')
    title = f"Crime e Castigo - {data['ending_title']}" if pt else f"Crime and Punishment - {data['ending_title']}"
    body = []
    for p in data['paras']:
        k, tx = p['kind'], html.escape(p['txt'])
        if k == 'ch': body.append(f'<h2>{tx}</h2>')
        elif k == 'epi': body.append(f'<blockquote>{tx}</blockquote>')
        elif k == 'nar': body.append(f'<p class="nar"><em>{tx}</em></p>')
        else: body.append(f'<p class="dlg"><strong>{html.escape(p.get("who",""))}:</strong> — {tx}</p>')
    doc = f'<!DOCTYPE html><html><head><meta charset="utf-8"><title>{title}</title><style>body{{background:#f4ecd8;color:#2b1e14;font-family:Georgia,serif;max-width:740px;margin:48px auto;padding:40px;line-height:1.8;box-shadow:0 8px 30px rgba(0,0,0,.15)}}h1{{text-align:center;color:#7a231e}}h2{{border-bottom:1px solid #cbb994;padding-bottom:6px;margin-top:34px;color:#5a221c}}blockquote{{font-style:italic;color:#5e4936;border-left:3px solid #8a2c26;padding-left:16px}}.nar{{color:#4e3c2c}}.dlg{{text-indent:1.5em}}</style></head><body><h1>{title}</h1>{"".join(body)}</body></html>'
    out.write_text(doc, encoding='utf-8')
    return str(out)
