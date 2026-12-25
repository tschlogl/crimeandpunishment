"""Busca: segurar o botao para vasculhar, revelar o achado, confirmar e so entao aplicar os efeitos."""
import math, random, pygame
from save_system import save_game
from achievements import check_achievements
from inventory_view import item_label
from search_rules import SearchRun, OVER, apply_fx, fx_text, slot, lock, locked
from search_card import FindCard, item_find, clue_find, GOOD, BAD
from search_clues import get_scene_clues
from skills import gain

STAT = {'susp': 'suspicion', 'rubles': 'rubles'}
CONFIRM_KEYS = (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE, pygame.K_ESCAPE)


def current_run(g):
    v = g.v_srch
    if v.run is None or v.run.key != slot(g.state): v.run, v.card, v.hold, v.last = SearchRun(g.state), None, None, 0
    return v.run


def begin(g):
    """Abre a janela de busca, se o lugar ainda permite neste periodo."""
    pt = g.state.lang == 'pt'
    if locked(g.state): g.notify('Já repararam em você aqui. Tente em outro período.' if pt else 'They already noticed you here. Try another period.'); return
    run = current_run(g); g.v_srch.card, g.v_srch.hold, g.v_srch.last, g.mode = None, None, 0, 'ITEMS'; g.res.play_sfx('sfx_fosforo' if run.rule == 'dark' else 'sfx_gaveta', 0.6)


def clue_fx(stat, val): return {'paranoia': -val} if stat == 'calm' else {STAT.get(stat, stat): val}


def paint(fx, pt, label=''):
    """Linhas de efeito com cor: verde ajuda, vermelho pesa."""
    out = []
    for k, v in fx.items(): bad = (v > 0) == (k in ('suspicion', 'paranoia', 'dread', 'guilt')); out.append((label + fx_text({k: v}, pt), BAD if bad else GOOD))
    return out


def reveal(g, spot):
    kind, key, lbl, r, extra = spot; v, s = g.v_srch, g.state; pt = s.lang == 'pt'; lines, fx = [], {}
    if kind == 'AXE_HIDE': key = next(x for x in s.items if 'axe' in x); lbl = item_label(key, pt); fx = {'suspicion': 10, 'dread': 6}
    elif kind == 'ghost': fx = {'dread': 6, 'paranoia': 3}
    elif kind != 'ITEM': fx = clue_fx(*extra[1:])
    lines = paint(fx, pt); bonus = dict(v.run.p['reward']) if kind not in ('trap', 'ghost') and v.run.bonus_ok() else {}
    lines += paint(bonus, pt, 'Boa busca: ' if pt else 'Well searched: ')
    if kind in ('ITEM', 'AXE_HIDE'): find = item_find(s, key, lbl, pt, lines, r.center)
    else: find = clue_find(kind, key, lbl, extra[0], v.crop(s, r.center), lines, r.center, pt)
    v.pending = (kind, key, fx, bonus, extra); v.card = FindCard(g.res, find, pt); g.res.play_sfx('sfx_sussurro' if kind == 'ghost' else 'sfx_achado')


def collect(g):
    """O jogador confirmou: agora sim o achado passa a existir no estado."""
    v, s = g.v_srch, g.state; kind, key, fx, bonus, extra = v.pending; pt = s.lang == 'pt'; g.res.play_sfx('sfx_item' if kind in ('ITEM', 'AXE_HIDE', 'coin') else 'sfx_pagina')
    if kind in ('ITEM', 'AXE_HIDE'):
        if key not in s.inventory: s.inventory.append(key)
        s.collected_items.add(key.lower()); s.add_log('Found the hidden axe under the sofa.' if kind == 'AXE_HIDE' else f'Picked up {key}.')
    elif kind == 'ghost': v.run.ghost = False; s.add_log(extra[0])
    else: s.searched_clues.append(key); s.add_log(extra[0]); gain(g, 'clue')
    apply_fx(s, fx); apply_fx(s, bonus); left = [c for c in get_scene_clues(s.location) if c['id'] not in s.searched_clues]
    if kind != 'ghost' and not left and not s.available_items() and s.location not in s.cleared_scenes:
        s.cleared_scenes.append(s.location); clr = v.run.p['clear']
        if clr: apply_fx(s, clr); g.notify(('Nada mais se esconde aqui: ' if pt else 'Nothing else hides here: ') + fx_text(clr, pt))
    for a in check_achievements(s): g.notify(('Conquista: ' if pt else 'Achievement: ') + a)
    save_game(s)


def finish_run(g):
    v, s = g.v_srch, g.state; fx, pt_t, en_t = OVER[v.run.over]; pt = s.lang == 'pt'; apply_fx(s, fx); lock(s); v.hold = None; g.mode = 'EXP'
    g.res.play_sfx('sfx_porta' if v.run.over == 'caught' else 'sfx_sussurro', 0.8); g.notify(f'{pt_t if pt else en_t} ({fx_text(fx, pt)})'); save_game(s)
    if s.suspicion >= 100: g.finish('captured')


def dig_done(g, pos):
    v = g.v_srch; v.hold = None; hit = next((sp for sp in v.spots if sp[3].collidepoint(pos)), None)
    if hit: reveal(g, hit); return
    v.puffs.append((pos, pygame.time.get_ticks())); g.res.play_sfx('sfx_madeira', 0.5); v.run.miss(); v.say = (random.randrange(4), pygame.time.get_ticks())


def tick(g, mpos):
    """Chamado a cada quadro enquanto a janela esta aberta. Com o achado na tela, o relogio nao anda."""
    v = g.v_srch; run = current_run(g); now = pygame.time.get_ticks(); dt = min(100, now - v.last) if v.last else 0; v.last = now
    if v.card:
        if v.card.done(): v.card = None; collect(g)
        return
    if not v.spots and v.seen: return
    if v.hold:
        if math.hypot(mpos[0] - v.hold[0][0], mpos[1] - v.hold[0][1]) > 30: v.hold = None
        elif now - v.hold[1] >= run.p['hold']: dig_done(g, v.hold[0])
        elif now - v.scrape > 260: v.scrape = now; g.res.play_sfx('sfx_gaveta', 0.35)
    if v.card: return
    if run.tick(dt, bool(v.hold)) == 'match' and not run.over: g.res.play_sfx('sfx_fosforo', 0.8)
    if run.rule == 'steps' and not run.over:
        gap = 520 + 90 * run.secs_left()
        if now - v.step > gap: v.step = now; g.res.play_sfx('sfx_passos', max(0.12, 1 - run.secs_left() / run.p['secs']))
    if run.over: finish_run(g)


def handle(g, ev):
    v = g.v_srch; click = ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1; esc = ev.type == pygame.KEYDOWN and ev.key == pygame.K_ESCAPE
    if v.card:
        if (v.card.btn and v.card.btn.clicked(ev)) or (ev.type == pygame.KEYDOWN and ev.key in CONFIRM_KEYS): v.card.confirm()
        return
    if esc or (v.btn_close and v.btn_close.clicked(ev)): v.hold = None; g.mode = 'EXP'
    elif click and v.scene_r.collidepoint(ev.pos): v.hold = (ev.pos, pygame.time.get_ticks()); v.scrape = 0
    elif ev.type == pygame.MOUSEBUTTONUP and ev.button == 1: v.hold = None
