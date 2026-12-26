def canon_checks(state):
    """Marcos do romance: lista de (cumprido, texto)."""
    pt = (state.lang == 'pt')
    met = set(getattr(state, 'met_npcs', []))
    known = getattr(state, 'known_locs', set())
    return [
        (getattr(state, 'razumikhin_visited', False),
         'Recebeu Razumíkhin no delírio febril da água-furtada' if pt else 'Received Razumikhin during the garret fever'),
        (any('Haymarket' in l or 'Tavern' in l for l in known),
         'Vagou pelas ruas sufocantes da Praça Sennáia e tabernas' if pt else 'Wandered Haymarket Square and stifling taverns'),
        (any('Sonya' in n for n in met),
         'Cruzou o caminho de Sônia Marmeládova' if pt else 'Crossed paths with Sonya Marmeladova'),
        (any('Porfiry' in n for n in met),
         'Enfrentou os jogos psicológicos de Porfíri Petróvitch' if pt else 'Faced the psychological duels of Porfiry Petrovich'),
        (len(getattr(state, 'truth_told', [])) > 0,
         'Contou a verdade a alguém antes do fim' if pt else 'Told someone the truth before the end'),
        (state.suspicion < 85 or state.stage == 'public_confession',
         'Evitou ser preso antes de decidir o próprio destino' if pt else 'Avoided premature arrest before choosing fate'),
        (state.stage == 'public_confession',
         'Ajoelhou-se na Praça Sennáia para a confissão pública' if pt else 'Knelt in Haymarket Square for public confession'),
    ]

def canon_report(state):
    pt = (state.lang == 'pt'); checks = canon_checks(state)
    hits = [desc for ok, desc in checks if ok]
    score = int(round(100 * len(hits) / len(checks)))
    if score >= 75:
        verdict = 'Fiel ao Romance de Dostoiévski' if pt else 'Faithful to Dostoevsky Novel'
    elif score >= 40:
        verdict = 'Caminho Híbrido / Divergente' if pt else 'Hybrid / Divergent Path'
    else:
        verdict = 'Destino Alternativo em São Petersburgo' if pt else 'Alternate Fate in St. Petersburg'
    return score, verdict, hits

def sonya_arc_rule(state, truth=False):
    if truth: return "SONYA: Raskolnikov has confessed the double murder to you. You suffer with him and gently urge him to kneel at the crossroads and confess to everyone."
    if state.day <= 2:
        return "SONYA TIMELINE (Days 1-2): You barely know Raskolnikov—only as a poor student who pitied the Marmeladov family. Be shy, speak only of Katerina Ivanovna, the children, and hardship. You DO NOT know about any murder, DO NOT mention Lazarus, and DO NOT ask him to confess."
    if state.day <= 4:
        return "SONYA TIMELINE (Days 3-4): You are grateful for his kindness to your family and sense his deep inner torment. You may speak of faith or Lazarus only if he brings it up, but you STILL DO NOT know who committed the murder."
    return "SONYA TIMELINE (Days 5-7): Raskolnikov's torment has reached a crisis. If he reveals his crime or seeks salvation, you suspect the truth; urge him gently toward repentance, taking up his cross, and public confession."
