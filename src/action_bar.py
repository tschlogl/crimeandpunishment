"""Barra de acoes do lugar e faixa com o proximo passo do roteiro."""
import pygame
import local_acts, story, hub
from game_state import loc_label
from ornament import leather, BRASS, BRASS_HI
from search_clues import scene_key
from ui_widgets import C_GOLD, C_MUTED, C_TEXT, C_SUSP, Button

W, H = 1280, 720


def items_left(state):
    axe = scene_key(state.location) == 'Garret' and 'axe' not in ' '.join(state.inventory).lower() and 'axe' not in ' '.join(state.collected_items)
    return len(state.available_items()) + (1 if axe else 0)


def actions(state, t):
    """Lista de (id, rotulo, cor). O que nao pode ser feito agora aparece apagado e explica o motivo ao clicar."""
    n, it = len(state.npcs_here()), items_left(state); cnt = lambda s, c: f'{s} ({c})' if c else s
    acts = [('TALK', cnt(t('exp.talk'), n), C_TEXT if n else C_MUTED), ('ITEMS', cnt(t('exp.search'), it), C_TEXT), ('MOVE', t('exp.move'), C_TEXT)]
    acts += [(a, lbl, C_GOLD if ok else C_MUTED) for a, lbl, ok in hub.available(state)]
    acts += [(a, lbl, C_GOLD if ok else C_MUTED) for a, lbl, ok in local_acts.available(state)]
    if state.turn_idx == 3: acts.append(('SLEEP', t('exp.sleep' if story.is_garret(state.location) else 'exp.home'), C_TEXT))
    else: ok = local_acts.wait_ok(state); acts.append(('WAIT' if ok else 'NO_WAIT', t('exp.wait'), C_TEXT if ok else C_MUTED))
    if state.can_confess() and any(k in state.location for k in ('Haymarket', 'Police Station')): acts.append(('CONFESS', t('exp.confess'), C_SUSP))
    return acts


def draw(surf, res, i18n, state, mpos):
    acts = actions(state, i18n.t); n = len(acts); bw = (W - 88 - 12 * (n - 1)) // n; out = []
    for i, (a, lbl, col) in enumerate(acts):
        b = Button((44 + i * (bw + 12), H - 62, bw, 46), lbl, res.f_ui, fg=col, align='center'); b.draw(surf, mpos); out.append((a, b))
    return out


def objective(surf, res, state):
    """Fita de couro no alto da cena com o que o dia pede agora."""
    title, sub = story.headline(state); a = res.f_text.render(title, True, C_GOLD); b = res.f_ui_sm.render(sub, True, C_TEXT); w = max(a.get_width(), b.get_width()) + 58
    surf.blit(leather(w, 58, (24, 18, 14, 226), 12), (16, 72)); pygame.draw.line(surf, BRASS, (28, 76), (28 + w - 60, 76), 1); pygame.draw.line(surf, BRASS, (28, 125), (28 + w - 60, 125), 1)
    pygame.draw.polygon(surf, BRASS_HI, [(36, 93), (44, 101), (36, 109), (28, 101)]); surf.blit(a, (56, 76)); surf.blit(b, (56, 101)); y = 134; pt = state.lang == 'pt'
    for x in story.sides(state)[:3]:
        t = res.f_ui_sm.render(('Paralela: ' if pt else 'Side: ') + x[state.lang][0] + f" ({loc_label(next(l for l in state.locs if story.matches(x['loc'], l)), pt)})", True, (206, 190, 156)); surf.blit(leather(t.get_width() + 34, 28, (24, 18, 14, 196), 8), (16, y)); pygame.draw.circle(surf, BRASS, (30, y + 14), 3); surf.blit(t, (40, y + 4)); y += 32
