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
