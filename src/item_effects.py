"""Efeitos dos objetos da mochila. Um uso por objeto, menos o machado, que muda conforme o lugar."""
from telemetry import log_event

# efeito: (atributo, valor, texto pt, texto en)
SIMPLE = {
    'reread_letter_and_feel_familial_pressure': (('redemption', 10),), 'reflect_on_faith_and_redemption': (('redemption', 20),),
    'read_testament_for_solace_or_guilt': (('redemption', 6), ('guilt', 6)), 'examine_rag_and_spiral_into_paranoia': (('paranoia', 10), ('guilt', 5)),
    'examine_bundle_and_face_guilt_for_Lizaveta': (('guilt', 12), ('redemption', 4)), 'comfort_self_if_ill': (('paranoia', -5),),
    'read_newspaper_for_news_or_thoughts': (('paranoia', 4), ('rationalism', 3)), 'read_evolving_news_article': (('paranoia', 4),),
}
TXT = {
    'reread_letter_and_feel_familial_pressure': ('A carta traz de volta o rosto de Dúnia (+10% Redenção).', 'The letter brings back Dunya\'s face (+10% Redemption).'),
    'reflect_on_faith_and_redemption': ('A cruz de cipreste fica morna na sua mão (+20% Redenção).', 'The cypress cross grows warm in your hand (+20% Redemption).'),
    'read_testament_for_solace_or_guilt': ('"Eu sou a ressurreição e a vida." (+6% Redenção, +6% Culpa)', '"I am the resurrection and the life." (+6% Redemption, +6% Guilt)'),
    'examine_rag_and_spiral_into_paranoia': ('A mancha parece crescer enquanto você olha (+10% Paranoia, +5% Culpa).', 'The stain seems to grow as you look (+10% Paranoia, +5% Guilt).'),
    'examine_bundle_and_face_guilt_for_Lizaveta': ('Um brinquedo de criança. Ela não deveria estar lá (+12% Culpa, +4% Redenção).', 'A child\'s toy. She should not have been there (+12% Guilt, +4% Redemption).'),
    'comfort_self_if_ill': ('Você enxuga a testa e respira fundo (-5% Paranoia).', 'You wipe your brow and breathe deeply (-5% Paranoia).'),
    'read_newspaper_for_news_or_thoughts': ('Meia coluna sobre a usurária. Nenhum nome, ainda (+4% Paranoia, +3% Racionalismo).', 'Half a column on the pawnbroker. No names, yet (+4% Paranoia, +3% Rationalism).'),
    'read_evolving_news_article': ('A cidade inteira fala do crime (+4% Paranoia).', 'The whole city is talking of the crime (+4% Paranoia).'),
}


def _add(s, k, v):
    if k in s.traits: s.traits[k] = max(0, min(100, s.traits[k] + v))
    else: setattr(s, k, max(0, min(100, getattr(s, k) + v)))


def is_used(state, name):
    eff = state.items.get(name, {}).get('use_effect_player', '')
    if eff == 'grip_axe_and_reminisce_horror' and any(k in state.location for k in ('Bridge', 'Courtyard')): return False
    return name in state.used_items or eff in state.used_items


def apply_item(s, name):
    it = s.items.get(name, {}); eff, desc, pt = it.get('use_effect_player', ''), it.get('description', ''), s.lang == 'pt'
    log_event('ITEM_USE', item=name, effect=eff); s.used_items.update((name, eff))
    if eff == 'drink_vodka_for_oblivion':
        if name in s.inventory: s.inventory.remove(name)
        _add(s, 'suspicion', -10); _add(s, 'redemption', -5)
        return 'A vodca apaga a febre por algumas horas (-10% Suspeita, -5% Redenção).' if pt else 'The vodka numbs your fever for a few hours (-10% Suspicion, -5% Redemption).'
    if eff == 'grip_axe_and_reminisce_horror':
        if any(k in s.location for k in ('Bridge', 'Courtyard')):
            if name in s.inventory: s.inventory.remove(name)
            _add(s, 'suspicion', -20); _add(s, 'paranoia', 10); s.add_log('Got rid of the axe where nobody will look.')
            if 'Bridge' in s.location: return 'O machado afunda sem ruído nas águas escuras (-20% Suspeita, +10% Paranoia).' if pt else 'The axe sinks without a sound into the dark water (-20% Suspicion, +10% Paranoia).'
            return 'O machado some debaixo da pedra solta (-20% Suspeita, +10% Paranoia).' if pt else 'The axe disappears beneath the loose stone (-20% Suspicion, +10% Paranoia).'
        _add(s, 'suspicion', 10); _add(s, 'guilt', 15); _add(s, 'pride', 15)
        return 'O ferro frio desperta culpa e desafio (+15% Culpa, +15% Orgulho, +10% Suspeita).' if pt else 'The cold iron stirs guilt and defiance (+15% Guilt, +15% Pride, +10% Suspicion).'
    for k, v in SIMPLE.get(eff, ()): _add(s, k, v)
    return TXT[eff][0 if pt else 1] if eff in TXT else desc
