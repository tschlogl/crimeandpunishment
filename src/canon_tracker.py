def canon_report(state):
    pt = (state.lang == 'pt')
    met = set(getattr(state, 'met_npcs', []))
    known = getattr(state, 'known_locs', set())
    checks = [
        (getattr(state, 'razumikhin_visited', False),
         'Recebeu Razumikhin no delirio febril da agua-furtada' if pt else 'Received Razumikhin during the garret fever'),
        (any('Haymarket' in l or 'Tavern' in l for l in known),
         'Vagou pelas ruas sufocantes da Praca Sennaya e tabernas' if pt else 'Wandered Haymarket Square and stifling taverns'),
        (any('Sonya' in n for n in met),
         'Cruzou o caminho de Sonia Marmeladova' if pt else 'Crossed paths with Sonya Marmeladova'),
        (any('Porfiry' in n for n in met),
         'Enfrentou os jogos psicologicos de Porfiri Petrovich' if pt else 'Faced Porfiry Petrovich psychological duels'),
        (state.suspicion < 85 or state.stage == 'public_confession',
         'Evitou ser preso antes de decidir o proprio destino' if pt else 'Avoided premature arrest before choosing fate'),
        (state.stage == 'public_confession',
         'Ajoelhou-se na Praca Sennaya para a confissao publica' if pt else 'Knelt in Haymarket Square for public confession'),
    ]
    hits = [desc for ok, desc in checks if ok]
    score = int(round(100 * len(hits) / len(checks)))
    if score >= 75:
        verdict = 'Fiel ao Romance de Dostoievski' if pt else 'Faithful to Dostoevsky Novel'
    elif score >= 40:
        verdict = 'Caminho Hibrido / Divergente' if pt else 'Hybrid / Divergent Path'
    else:
        verdict = 'Destino Alternativo em Sao Petersburgo' if pt else 'Alternate Fate in St. Petersburg'
    return score, verdict, hits

def sonya_arc_rule(state):
    if state.day <= 2:
        return "SONYA TIMELINE (Days 1-2): You barely know Raskolnikov—only as a poor student who pitied the Marmeladov family. Be shy, speak only of Katerina Ivanovna, the children, and hardship. You DO NOT know about any murder, DO NOT mention Lazarus, and DO NOT ask him to confess."
    if state.day <= 4:
        return "SONYA TIMELINE (Days 3-4): You are grateful for his kindness to your family and sense his deep inner torment. You may speak of faith or Lazarus ONLY if he brings it up, but you STILL DO NOT know he committed murder unless he explicitly confesses to you right now."
    return "SONYA TIMELINE (Days 5-7): Raskolnikov's torment has reached a crisis. If he reveals his crime or seeks salvation, urge him gently toward repentance, taking up his cross, and public confession."
