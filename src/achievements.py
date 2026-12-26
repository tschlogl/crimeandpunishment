import sys, json
from datetime import datetime
from pathlib import Path
from canon_tracker import canon_report
from search_clues import total_clues_count

APP_DIR = Path(sys.executable).resolve().parent if getattr(sys, 'frozen', False) else Path(__file__).resolve().parent.parent
ACH_FILE = APP_DIR / 'saves' / 'achievements.json'
BOOKS_DIR = APP_DIR / 'saves' / 'books'

CATALOG = [
    ('end_confession', True, 'O Peso da Sibéria', 'The Weight of Siberia', 'Alcançou o desfecho da Confissão Pública na Praça Sennáia.', 'Reached the Public Confession ending in Haymarket Square.', 'Final Oculto: Redenção e arrependimento.', 'Hidden Ending: Redemption and repentance.'),
    ('end_porfiry', True, 'O Pacto Silencioso', 'The Silent Pact', 'Obteve impunidade legal através do pacto com Porfíri Petróvitch.', 'Obtained legal impunity through Porfiry Petrovich silent pact.', 'Final Oculto: Conquiste a confiança máxima de Porfíri.', 'Hidden Ending: Earn the highest trust of Porfiry Petrovich.'),
    ('end_captured', True, 'Encurralado pela Lei', 'Cornered by the Law', 'Foi preso pela polícia antes de decidir o próprio destino.', 'Arrested by the police before choosing your own fate.', 'Final Oculto: Deixe a suspeita chegar ao limite.', 'Hidden Ending: Let suspicion reach its breaking point.'),
    ('bond_sonya', False, 'A Luz de Sônia', 'The Light of Sonya', 'Alcançou um vínculo de pelo menos 70% com Sônia Marmeládova.', 'Reached a bond of at least 70% with Sonya Marmeladova.', 'Conquiste a confiança de Sônia Marmeládova.', 'Earn the deep trust of Sonya Marmeladova.'),
    ('bond_porfiry', False, 'Duelo Intelectual', 'Intellectual Duel', 'Alcançou um vínculo de pelo menos 75% com Porfíri Petróvitch.', 'Reached a bond of at least 75% with Porfiry Petrovich.', 'Conquiste o respeito de Porfíri Petróvitch.', 'Earn the respect of Porfiry Petrovich.'),
    ('bond_razumikhin', False, 'Irmão de Alma', 'Brother in Soul', 'Alcançou um vínculo de pelo menos 70% com Dmítri Razumíkhin.', 'Reached a bond of at least 70% with Dmitri Razumikhin.', 'Fortaleça o laço com Dmítri Razumíkhin.', 'Strengthen your bond with Dmitri Razumikhin.'),
    ('item_axe', False, 'Ferro Frio', 'Cold Iron', 'Encontrou o machado escondido sob o sofá da água-furtada.', 'Found the hidden axe beneath the garret sofa.', 'Vasculhe o quarto de Raskólnikov com atenção.', 'Search the garret carefully.'),
    ('act_alms', False, 'Mão Estendida', 'Outstretched Hand', 'Ajudou os necessitados de São Petersburgo com esmolas.', 'Helped the needy of St. Petersburg with alms.', 'Dê esmola na Praça Sennáia ou ajude as crianças de Katerina.', 'Give alms in Haymarket Square or help Katerina\'s children.'),
    ('canon_master', False, 'Cronista de Petersburgo', 'Petersburg Chronicler', 'Concluiu uma jornada com pelo menos 75% de fidelidade ao romance.', 'Completed a journey with at least 75% fidelity to the novel.', 'Siga os passos trágicos da obra de Dostoiévski.', 'Follow the tragic footsteps of Dostoevsky novel.'),
    ('search_5', False, 'Olhar Aguçado', 'Keen Eye', 'Descobriu 5 vestígios ocultos pelos cenários de São Petersburgo.', 'Discovered 5 hidden traces across St. Petersburg scenes.', 'Investigue os cenários com a lupa para encontrar pistas.', 'Investigate scenes with the lens to find clues.'),
    ('search_all', False, 'Arquivo de Petersburgo', 'Petersburg Archive', 'Coletou todos os vestígios ocultos espalhados pela cidade.', 'Collected every hidden trace scattered across the city.', 'Complete a coleção de vestígios em todos os lugares.', 'Complete the trace collection across all 14 locations.'),
    # segunda pagina: encontros com gente de outros livros. A dica e so um boato
    ('horse', False, 'O Cavalinho', 'The Little Horse', 'Atravessou o sonho da infância e acordou.', 'Went through the childhood dream and woke.', 'A primeira noite traz um sonho.', 'The first night brings a dream.'),
    ('egg_dreamer', False, 'Noites Brancas', 'White Nights', 'Conheceu o sonhador de "Noites Brancas" (1848).', 'Met the dreamer of "White Nights" (1848).', 'Alguém cumprimenta as casas, de noite, perto da água.', 'Someone greets the houses, at night, near the water.'),
    ('egg_mole', False, 'Dois e Dois São Cinco', 'Twice Two Makes Five', 'Sentou-se com o homem de "Memórias do Subsolo" (1864).', 'Sat down with the man of "Notes from Underground" (1864).', 'Há uma mesa sem vela onde se bebe.', 'Where men drink, there is a table without a candle.'),
    ('egg_prince', False, 'O Passageiro da Suíça', 'The Passenger from Switzerland', 'Sonhou com o príncipe de "O Idiota" (1868), ainda por escrever.', 'Dreamed of the prince of "The Idiot" (1868), still unwritten.', 'Nos últimos dias, feche os olhos em casa.', 'In the last days, close your eyes at home.'),
    ('egg_hermann', False, 'Três, Sete, Ás', 'Three, Seven, Ace', 'Encontrou Hermann, de "A Dama de Espadas", de Púchkin (1834).', 'Met Hermann, of Pushkin\'s "The Queen of Spades" (1834).', 'Nem todos os que esperam na delegacia foram intimados.', 'Not everyone waiting at the station was summoned.'),
    ('egg_overcoat', False, 'O Capote', 'The Overcoat', 'Foi pego pela gola por Akáki Akákievitch, de Gógol (1842).', "Was caught by the collar by Gogol's Akaky Akakievich (1842).", 'O porteiro viu um morto no pátio.', 'The porter saw a dead man in the yard.'),
    ('egg_garden', False, 'Quatro de Abril', 'The Fourth of April', 'Ouviu a história do tiro de 1866 e projetou fontes.', 'Heard the story of the shot of 1866 and designed fountains.', 'Uma capela se ergue onde alguém errou um tiro.', 'A chapel rises where someone missed a shot.'),
    ('egg_kitchen', False, 'O Prego Vazio', 'The Empty Nail', 'Voltou ao lugar onde a machadinha ficava.', 'Went back to where the hatchet used to hang.', 'Para sair à rua, passa-se por uma porta sempre aberta.', 'On the way to the street there is a door always open.'),
    ('egg_chair', False, 'Plateia', 'The Audience', 'Achou a cadeira de quem ouviu a confissão.', 'Found the chair of the man who heard the confession.', 'Quem escutava atrás da porta de Sônia?', "Who was listening behind Sonya's door?"),
]

def load_unlocked():
    data = {}
    if ACH_FILE.exists():
        try: data = json.loads(ACH_FILE.read_text(encoding='utf-8'))
        except Exception: data = {}
    if BOOKS_DIR.exists():
        fmap = {'public_confession': 'end_confession', 'porfiry_pact': 'end_porfiry', 'captured': 'end_captured'}
        for p in BOOKS_DIR.glob('conto_*.json'):
            try:
                b = json.loads(p.read_text(encoding='utf-8')); k = fmap.get(b.get('ending'))
                if k and k not in data: data[k] = b.get('date', 'Registrado')
            except Exception: pass
    return data

def save_unlocked(data):
    ACH_FILE.parent.mkdir(parents=True, exist_ok=True)
    ACH_FILE.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding='utf-8')

def unlock_many(keys, pt=True):
    data = load_unlocked(); newly = []; now = datetime.now().strftime('%d/%m/%Y')
    names = {c[0]: (c[2] if pt else c[3]) for c in CATALOG}
    for k in keys:
        if k and k not in data: data[k] = now; newly.append(names.get(k, k))
    if newly: save_unlocked(data)
    return newly

def check_achievements(state, ending=None):
    if not state: return []
    hit = []
    if ending == 'public_confession': hit.append('end_confession')
    elif ending == 'porfiry_pact': hit.append('end_porfiry')
    elif ending == 'captured': hit.append('end_captured')
    if state.rel_stat('Sonya', 'fam', 0) >= 70: hit.append('bond_sonya')
    if state.rel_stat('Porfiry', 'fam', 0) >= 75: hit.append('bond_porfiry')
    if state.rel_stat('Razumikhin', 'fam', 0) >= 70: hit.append('bond_razumikhin')
    if any('axe' in i.lower() for i in getattr(state, 'inventory', [])): hit.append('item_axe')
    found_n = len(set(getattr(state, 'searched_clues', [])))
    if found_n >= 5: hit.append('search_5')
    if found_n >= total_clues_count(): hit.append('search_all')
    if ending and canon_report(state)[0] >= 75: hit.append('canon_master')
    return unlock_many(hit, state.lang == 'pt')