"""Pericias compradas com pontos. A Lucidez vem do que o jogador vive (roteiro, noites, pistas, falas convincentes); cada 100 vira um ponto."""
ORDER = ('Academia', 'Persuasion', 'Observation', 'Streetwise')
START, TOP, STEP = {'Academia': 2, 'Observation': 1, 'Persuasion': 1, 'Streetwise': 0}, 5, 100
GAIN = {'beat': 45, 'night': 30, 'clue': 6, 'check': 7, 'met': 12}
NAMES = {'Academia': ('Academia', 'Academia'), 'Persuasion': ('Persuasão', 'Persuasion'), 'Observation': ('Observação', 'Observation'), 'Streetwise': ('Ruas', 'Streetwise')}
TEXT = {'Academia': ('+8% por nível em falas racionais, filosóficas e formais. Nível 3: uma rodada a mais em toda conversa.', '+8% per level on rational, philosophical and formal lines. Level 3: one more beat in every conversation.'),
        'Persuasion': ('+8% por nível em falas gentis, diretas ou desafiadoras. Nível 3: o vínculo cresce mais depressa.', '+8% per level on kind, direct or defiant lines. Level 3: bonds grow faster.'),
        'Observation': ('+8% por nível em falas de culpa e cautela. Cada nível deixa a busca mais rápida e dá mais tempo.', '+8% per level on guilty and cautious lines. Each level makes searching faster and gives more time.'),
        'Streetwise': ('+8% por nível em falas evasivas. Cada nível corta 1% da suspeita que sobe à noite. Nível 3: viagens longas gastam um período a menos.', '+8% per level on evasive lines. Each level cuts 1% of nightly suspicion. Level 3: long trips take one period less.')}


def level(state, k): return state.skills.get(k, 0)
def price(state, k): return level(state, k) + 1
def can_buy(state, k): return level(state, k) < TOP and state.points >= price(state, k)


def buy(state, k):
    if not can_buy(state, k): return False
    state.points -= price(state, k); state.skills[k] = level(state, k) + 1; return True


def gain(g, why, times=1):
    """Soma Lucidez e avisa quando nasce um ponto."""
    s = g.state; s.insight += GAIN[why] * times; n = s.insight // STEP; s.insight %= STEP
    if n: s.points += n; g.notify('Você ganhou um ponto de perícia. Gaste no Perfil [P].' if s.lang == 'pt' else 'You earned a skill point. Spend it in the Profile [P].'); g.res.play_sfx('sfx_achado', 0.5)
