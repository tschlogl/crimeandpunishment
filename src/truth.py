"""O que acontece quando Raskolnikov conta a verdade a alguem."""
from impact import LAW
from psyche import shift


def tell_truth(g, npc, cross_now=True):
    """cross_now falso: a cena do livro cuida da cruz, que ele so aceita no ultimo dia."""
    s = g.state; s.truth_told.append(npc); shift(s, 'guilt', 12)
    if 'Sonya' in npc:
        s.stage = 'confessed_to_sonya'; s.redemption = min(100, s.redemption + 18); shift(s, 'pride', -15); s.update_relation(npc, 12, 0, 'triste')
        if not cross_now: s.add_log('Confessed to Sonya.'); g.res.play_sfx('sfx_sino'); return ''
        cross = next(k for k in s.items if 'Cross' in k)
        if cross not in s.inventory: s.inventory.append(cross); s.collected_items.add(cross.lower())
        s.add_log("Confessed to Sonya and received her cypress cross."); g.res.play_sfx('sfx_sino')
        g.notify('Sônia lhe deu a cruz de cipreste.' if s.lang == 'pt' else 'Sonya gave you her cypress cross.')
        return 'He has JUST confessed to you that he murdered the pawnbroker Alyona and her sister Lizaveta (who was your friend). You are horrified and full of pity; you do not abandon him, you urge him to confess and give him your cypress cross.'
    if any(k in npc for k in LAW):
        s.suspicion = min(99, s.suspicion + 20)
        return 'He has JUST said to your face that he is the murderer. Stay controlled; ask whether he will repeat it formally.'
    s.redemption = min(100, s.redemption + 5); s.suspicion = min(99, s.suspicion + (0 if any(k in npc for k in ('Dunya', 'Pulcheria', 'Razumikhin', 'Svidrigailov')) else 8))
    return 'He has JUST confessed to you that he murdered the old pawnbroker and her sister. React with the full shock or irony your character would show. You will not go to the police today.'
