"""Pistas de cada cenario. Posicoes e textos ficam em data/clues.json e data/item_spots.json, conferidos sobre a pintura."""
import json, sys
from pathlib import Path
BASE = Path(sys._MEIPASS) if getattr(sys, 'frozen', False) else Path(__file__).resolve().parent.parent
CLUES = json.loads((BASE / 'data' / 'clues.json').read_text(encoding='utf-8'))
SPOTS = json.loads((BASE / 'data' / 'item_spots.json').read_text(encoding='utf-8'))

# trechos dos textos antigos: saves anteriores nao guardavam as pistas ja recolhidas, so o diario
LEGACY = [
    ('lore_g1', 'O calor de julho entra pela vidraca suja.', 'July heat seeps through the dirty pane.'),
    ('lore_g2', 'Volumes de direito lembram seu artigo.', 'Law books recall your article.'),
    ('coin_g1', 'Encontrou 2 Rublos esquecidos na fresta!', 'Found 2 Rubles forgotten in the crack!'),
    ('lore_s1', 'Tinta deixada pelos pintores Nikolai e Mitka.', 'Paint left by painters Nikolai and Mitka.'),
    ('coin_s1', 'Recolheu 2 Rublos caidos perto do corrimao.', 'Picked up 2 Rubles near the handrail.'),
    ('lore_c1', 'Entulho coberto de musgo longe dos zeladores.', 'Mossy rubble away from caretakers.'),
    ('coin_c1', 'Achou 3 Rublos escondidos atras do barril!', 'Found 3 Rubles hidden behind the barrel!'),
    ('lore_h1', 'A praca poeirenta chama por arrependimento.', 'Dusty square calls for repentance.'),
    ('coin_h1', 'Recolheu 3 Rublos perdidos na multidão.', 'Picked up 3 Rubles lost in the crowd.'),
    ('lore_t1', 'Copos vazios onde Marmeladov chorou.', 'Empty glasses where Marmeladov wept.'),
    ('coin_t1', 'Sobrou 3 Rublos sob o banco de madeira.', '3 Rubles left beneath the wooden bench.'),
    ('lore_b1', 'A agua turva acalma a febre por um instante.', 'Murky water calms your fever briefly.'),
    ('coin_b1', 'Encontrou 2 Rublos presos entre as pedras.', 'Found 2 Rubles wedged between stones.'),
    ('lore_p1', 'Relogios e aneis guardam a avareza de Alyona.', 'Watches and rings keep Alyona greed.'),
    ('trap_p1', 'Toque agudo ecoa no silencio (+4% Suspeita).', 'Sharp ring echoes in silence (+4% Suspicion).'),
    ('lore_ab1', 'Arranhoes onde os pintores trabalhavam.', 'Scratches where painters worked.'),
    ('trap_ab1', 'Ele anota quem entra e sai (+3% Suspeita).', 'He notes entries and exits (+3% Suspicion).'),
    ('lore_so1', 'A chama ilumina as paginas sobre Lazaro.', 'Flame lights pages about Lazarus.'),
    ('lore_so2', 'Voce percebe que alguem escuta ao lado.', 'You notice someone listening next door.'),
    ('lore_k1', 'O ultimo orgulho de Katerina Ivanovna.', 'Katerina Ivanovna last pride.'),
    ('lore_k2', 'Costuras feitas madrugada adentro pela familia.', 'Stitches sewn late at night for the family.'),
    ('lore_po1', 'Notas vermelhas sobre seu artigo filosofico.', 'Red notes on your philosophical article.'),
    ('trap_po1', 'Mexer na mesa desperta suspeita (+4% Suspeita).', 'Touching the desk draws suspicion (+4% Suspicion).'),
    ('lore_ps1', 'Paginas de intimacoes do distrito.', 'Pages of district summonses.'),
    ('trap_ps1', 'O escrivao encara suas maos (+3% Suspeita).', 'Clerk stares at your hands (+3% Suspicion).'),
    ('lore_pu1', 'O cuidado silencioso acalma sua mente (-5% Paranoia).', 'Quiet care calms your mind (-5% Paranoia).'),
    ('coin_pu1', 'Sua mae deixou 4 Rublos dobrados para emergencia!', 'Mother left 4 Rubles folded for emergencies!'),
    ('lore_lo1', 'O cinismo de Svidrigailov paira no ar.', 'Svidrigailov cynicism hangs in the air.'),
    ('coin_lo1', 'Encontrou 4 Rublos deixados sobre o feltro.', 'Found 4 Rubles left upon the felt.'),
]


def scene_key(loc):
    if 'Apartment Building' in loc: return 'Building'
    return next((k for k in CLUES if k in loc), '')


def get_scene_clues(loc): return CLUES.get(scene_key(loc), [])


def item_spot(loc, name, idx=0):
    """(x, y, dica_pt, dica_en) relativos ao cenario."""
    for k, v in SPOTS.get(scene_key(loc), {}).items():
        if k.lower() in name.lower(): return v
    x, y = [(0.28, 0.82), (0.65, 0.86), (0.45, 0.90)][idx % 3]
    return [x, y, 'caído no chão', 'lying on the floor']


def total_clues_count(): return sum(len(v) for v in CLUES.values())


def legacy_clues():
    return [(cid, txt) for cid, a, b in LEGACY for txt in (a, b)]
