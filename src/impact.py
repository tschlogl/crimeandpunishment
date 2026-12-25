"""Peso de cada fala: tom + interlocutor + teste de pericia. A IA so da a reacao, nunca os numeros."""
import re

# tom: (redencao, vinculo, suspeita diante da lei)
TONES = {
    'HOSTILE': (-2, -6, 4), 'DEFIANT': (-1, -3, 3), 'ACCUSATORY': (-1, -5, 3), 'PARANOID': (0, -3, 5),
    'ANXIOUS': (0, -1, 3), 'EVASIVE': (0, -2, 3), 'DELIRIOUS': (0, -1, 4), 'DESPERATE': (1, 1, 3),
    'FATALISTIC': (0, 1, 2), 'RATIONAL': (0, 3, -1), 'PHILOSOPHICAL': (0, 4, 1), 'POLITE': (0, 3, -2),
    'FORMAL': (0, 2, -2), 'CAUTIOUS': (0, 1, -1), 'DIRECT': (0, 1, 1), 'SAD': (1, 3, 1),
    'EMPATHIC': (3, 6, 0), 'CONCERNED': (2, 5, 0), 'PROTECTIVE': (2, 4, 0), 'GUILTY': (3, 3, 5), 'PLEADING': (2, 4, 3),
    'NEUTRAL': (0, 1, 0), 'NONSENSE': (0, -3, 2),
}
LAW = ('Porfiry', 'Ilya', 'Volkov')
SOFT = ('GUILTY', 'PLEADING', 'EMPATHIC', 'CONCERNED', 'PROTECTIVE', 'SAD', 'DESPERATE')
WORDS = [
    ('GUILTY', r'perd[oã]|desculp|culpa|arrepend|remorso|forgive|sorry|guilt|regret'),
    ('HOSTILE', r'idiota|imbecil|gordo|maldit|cala|suma|v[aá] embora|vagabund|odeio|shut up|damn|hate you|fool|get out'),
    ('PARANOID', r'me segu|me vigi|sabe de alg|quem mandou|desconfia|following me|who sent|watching me'),
    ('PROTECTIVE', r'n[aã]o vou deixar voc|proteg|por minha causa|n[aã]o precisa se sacrific|protect|for my sake|not let you'),
    ('EMPATHIC', r'obrigad|ajud|cuid|como (voc[eê]|o senhor|a senhora) est|gosto de|amo|thank|help|care|how are you|love'),
    ('PHILOSOPHICAL', r'homem extraordin|direito de|moral|justi[cç]a|deus|alma|extraordinary|justice|god|soul'),
    ('EVASIVE', r'nada demais|esque[cç]a|deixa pra l|n[aã]o importa|nothing|never ?mind|forget it'),
    ('POLITE', r'por favor|bom dia|boa (tarde|noite)|com licen|please|good (day|morning|evening)'),
]
VICTIM = r'(velha|usur|agiota|ali?[oô]na|al[iy]+ona|lizav|irm[aã] dela|duas mulheres|pawnbroker|old woman|her sister)'
CONFESS = [r'\b(matei|assassinei)\b[^.!?]{0,40}' + VICTIM, r'fui eu que[m]? (a |as )?mat', r'(eu )?sou (o|um) assassino',
           r'confesso (o|meu) crime', r"\bi (have )?(killed|murdered)\b[^.!?]{0,40}" + VICTIM, r"\bi('m| am) (the|a) (murderer|killer)", r'i confess (to )?(the|my) (crime|murder)']


def guess_tone(txt):
    for tone, pat in WORDS:
        if re.search(pat, txt, re.I): return tone
    return 'RATIONAL'


HARSH = ('HOSTILE', 'DEFIANT', 'ACCUSATORY', 'PARANOID')


def fair_tone(lm_tone, txt):
    """Modelos pequenos chamam qualquer pergunta seca de hostil. So aceita tom duro se o texto tiver sinal disso."""
    mine = guess_tone(txt)
    if mine == 'PROTECTIVE': return mine
    if lm_tone in HARSH and mine not in HARSH and not re.search(r'!|minta|mentir|mentira|prove|prenda|desafi|deixe-me|me deixe|liar|lying|arrest|leave me', txt, re.I): return 'DIRECT'
    return lm_tone or mine


def is_confession(txt):
    if re.search(r"\b(n[aã]o|nunca|jamais|never|did not|didn't|not)\s+(\w+\s+)?(matei|assassinei|kill|murder|fui eu|sou)", txt, re.I): return False
    if re.search(r'\bse eu\b|\bif i\b|sonh|dizem|disse(ram)? que|quem (disse|falou)|acha que|pensa que|como se|mentira|n[aã]o [eé] verdade|na hist[oó]ria|dream|they say|you think|as if|not true|\?', txt, re.I): return False
    return any(re.search(p, txt, re.I) for p in CONFESS)


def turn_effects(state, npc, tone, typed=False, check=None, reaction='neutra'):
    """Retorna (suspeita, redencao, vinculo, desconfianca do NPC)."""
    dr, dfam, law_s = TONES.get(tone, (0, 1, 0)); tr = state.traits
    is_law = any(k in npc for k in LAW)
    ds = law_s if is_law else (1 if tone in ('PARANOID', 'HOSTILE') else 0)
    if is_law and dr > 0: dr = 1 if tone in ('GUILTY', 'PLEADING') else 0
    if 'Sonya' in npc and dr > 0: dr += 1
    dfam += {'aproxima': 2, 'afasta': -3}.get(reaction, 0)
    if check is True:
        dfam += 2; ds -= 1 if ds else 0; dr += 1 if dr > 0 else 0
    elif check is False:
        dfam -= 2; ds += 2 if is_law else 0; dr = max(0, dr - 1) if dr > 0 else dr
    if typed: ds, dr, dfam = [int(round(v * 1.5)) for v in (ds, dr, dfam)]
    if ds > 0:
        if tr.get('pride', 0) >= 80: ds = ds + 2 if is_law else 0
        if tr.get('rationalism', 0) >= 80 and is_law: ds = max(1, ds // 2)
        if tr.get('paranoia', 0) >= 80: ds = max(0, ds - 3)
        if state.redemption >= 70: ds = max(0, ds - 3)
    if tr.get('guilt', 0) >= 80 and dr > 0: dr += 2
    if dr > 0: dr = max(1, int(round(dr * (1.0 - state.redemption / 125.0))))   # os ultimos passos da redencao custam mais
    fam = state.relations.get(npc, {}).get('fam', 15)
    if dfam > 0:
        if state.skills.get('Persuasion', 0) >= 3: dfam += 1
        if tr.get('empathy', 0) >= 80: dfam += 2
        dfam = max(1, int(round(dfam * (1.0 - fam / 135.0)))) if fam < 100 else 0
    dsusp = {'HOSTILE': 6, 'ACCUSATORY': 6, 'PARANOID': 8, 'EVASIVE': 4, 'DEFIANT': 3, 'DELIRIOUS': 5, 'ANXIOUS': 3}.get(tone, -3 if tone in SOFT or tone in ('RATIONAL', 'POLITE', 'FORMAL', 'PHILOSOPHICAL') else 0)
    return max(-8, min(10, ds)), max(-6, min(9, dr)), max(-14, min(14, dfam)), dsusp


def apply_effects(state, npc, eff, emo):
    ds, dr, dfam, dsusp = eff
    state.suspicion = max(0, min(100, state.suspicion + ds)); state.redemption = max(0, min(100, state.redemption + dr))
    state.update_relation(npc, dfam, dsusp, emo)
