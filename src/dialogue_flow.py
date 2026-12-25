"""Fluxo da conversa: envio, resposta da IA (sempre aplicada na thread principal), verdade, pacto e confissao."""
import json, random
from game_state import BASE
from impact import turn_effects, apply_effects, is_confession, LAW
from lm_studio import query_npc_async
from rpg_checks import roll_check
from save_system import save_game
from achievements import check_achievements

BEATS = json.loads((BASE / 'data' / 'dialogue_beats.json').read_text(encoding='utf-8'))


def beats_for(npc):
    return next((v for k, v in BEATS.items() if k in (npc or '')), None)


def start_talk(g, npc):
    s = g.state; b = beats_for(npc); n = s.talk_count.get(npc, 0); used = s.talk_used.get(npc, 0)
    pool = b['greet_' + s.lang] if b else [s.chars[npc]['greeting']]
    gr = pool[0] if n == 0 else pool[1 + (n - 1) % (len(pool) - 1)]
    s.talk_count[npc] = n + 1; g.v_dia.start(npc, gr, used); g.dia_token += 1
    s.add_log(f'Spoke with {npc}.'); s.add_story(npc, gr); g.mode = 'DIA'


def leave_talk(g):
    npc = g.v_dia.npc; g.dia_token += 1; g.v_dia.waiting = False
    if g.v_dia.turns_used: g.state.talk_used[npc] = g.v_dia.turns_used
    if g.v_dia.ended or g.v_dia.turns_used >= g.v_dia.max_turns: g.state.departed_npcs.add(npc)
    save_game(g.state); g.mode = 'EXP'


def special_opts(state, npc):
    if not npc or not state: return []
    pt = state.lang == 'pt'; law = any(k in npc for k in LAW); out = []
    if 'Sonya' in npc and npc not in state.truth_told and state.day >= 3 and state.rel_stat('Sonya') >= 40:
        out.append(('TRUTH', 'Contar a verdade a Sônia.' if pt else 'Tell Sonya the truth.'))
    if 'Sonya' in npc and npc in state.truth_told and state.can_confess():
        out.append(('SURRENDER', 'Ir com Sônia até a praça e confessar.' if pt else 'Walk with Sonya to the square and confess.'))
    if 'Porfiry' in npc and state.porfiry_pact_ready():
        out.append(('PACT', 'Propor um pacto de silêncio a Porfíri.' if pt else 'Offer Porfiry a pact of silence.'))
    if law and (state.can_confess() or npc in state.truth_told):
        out.append(('SURRENDER', 'Confessar o crime e se entregar.' if pt else 'Confess the crime and surrender.'))
    return out


def do_special(g, act):
    s = g.state; pt = s.lang == 'pt'
    if act == 'TRUTH':
        send_ai(g, 'Fui eu que matei a velha usurária. E Lizavieta também.' if pt else 'I am the murderer. I killed the old woman, and Lizaveta too.', False, 'GUILTY')
    else: g.ask_end('porfiry_pact' if act == 'PACT' else 'public_confession')


def tell_truth(g, npc):
    s = g.state; s.truth_told.append(npc); s.traits['guilt'] = min(100, s.traits['guilt'] + 12)
    if 'Sonya' in npc:
        s.stage = 'confessed_to_sonya'; s.redemption = min(100, s.redemption + 18); s.traits['pride'] = max(0, s.traits['pride'] - 15); s.update_relation(npc, 12, 0, 'triste')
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


def send_ai(g, txt, typed=False, tone=None, llm=None):
    d, s = g.v_dia, g.state
    if d.waiting or d.ended or not txt.strip(): return False
    d.turns_used += 1
    if s.tea_bonus: s.tea_bonus = False; d.max_turns += 1
    if typed and d.max_turns < 7: d.max_turns += 1
    if d.turns_used == 1 and s.traits.get('rationalism', 0) >= 80: d.max_turns += 1
    entry = {'role': 'user', 'content': txt}
    if llm: entry['llm'] = llm
    d.history.append(entry); s.add_story('Rodion Raskolnikov', txt); note = ''; check = None
    if npc_truth := (is_confession(txt) and d.npc not in s.truth_told): note = tell_truth(g, d.npc)
    if tone and not typed and not npc_truth and not llm:
        check, pct = roll_check(s, d.npc, tone); d.show_check(check, pct)
        note += ' His words land convincingly on you.' if check else ' His words sound false or clumsy to you.'
    if typed: g.res.play_sfx('sfx_pena')
    final = d.turns_used >= d.max_turns
    if final: note += ' This is the last exchange: end the conversation naturally in this reply.'
    d.waiting = True; d.scroll = 0; g.dia_token += 1; tok = g.dia_token
    query_npc_async(s, d.npc, d.history, note, txt, lambda r: g.inbox.put((tok, r, typed, tone, check, final, npc_truth)))
    return True


def fallback_line(g, eff, truth=False):
    d = g.v_dia; b = beats_for(d.npc); lang = g.state.lang
    if b and truth: return b['truth_' + lang], b['truth_emo']
    said = {m['content'] for m in d.history}
    if not b: return '...', 'neutro'
    kind = 'warm' if eff[2] >= 3 else ('cold' if eff[2] < 0 else 'neutral')
    for k in (kind, 'neutral', 'warm' if kind != 'cold' else 'cold', 'cold', 'warm'):
        pool = [x for x in b[f'{k}_{lang}'] if x not in said]
        if pool: return random.choice(pool), {'warm': 'aliviado', 'cold': 'raiva', 'neutral': 'preocupado'}[k]
    return ('(Silêncio.)' if lang == 'pt' else '(Silence.)'), 'neutro'


def pump_inbox(g):
    while not g.inbox.empty():
        tok, r, typed, tone, check, final, truth = g.inbox.get()
        if tok != g.dia_token or not g.state or not g.v_dia.waiting: continue
        d, s = g.v_dia, g.state; tone = tone or r['tone']; pt = s.lang == 'pt'; old_red = s.redemption
        if typed: s.record_tone(tone); s.record_tone(tone, 0.5)
        eff = turn_effects(s, d.npc, tone, typed, check, r['reaction']); txt, emo = r['txt'], r['emo']
        if not txt:
            txt, emo = fallback_line(g, eff, truth)
            if r['err'] != 'repeat' and not g.lm_warned: g.lm_warned = True; g.notify('LM Studio sem resposta: usando as falas escritas do jogo.' if pt else 'LM Studio is not answering: using the written lines.')
        apply_effects(s, d.npc, eff, emo); d.receive(txt, emo, eff); s.add_story(d.npc, txt)
        if old_red < 100 <= s.redemption: s.suspicion = max(0, s.suspicion - 15); g.notify(g.i18n.t('msg.redemption_max'))
        for a in check_achievements(s): g.notify(('Conquista: ' if pt else 'Achievement: ') + a)
        rel = s.relations[d.npc]
        if final or (d.turns_used >= 2 and (rel['fam'] <= 2 or rel['susp'] >= 90) and s.traits.get('empathy', 0) < 80):
            d.ended = True; s.departed_npcs.add(d.npc); s.add_log(f'{d.npc} ended the conversation and left.')
        if s.suspicion >= 100: g.finish('captured')
