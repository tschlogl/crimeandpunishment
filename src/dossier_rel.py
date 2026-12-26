import pygame
from game_state import loc_label, npc_label, CHARS_DIR, SCENES, match_asset
from ui_widgets import wrap_text
from canon_tracker import canon_report
from old_photo import medallion

INK, INK_RED = (36, 24, 16), (138, 34, 30)

def draw_bar(surf, font, x, y, w, lbl, val, col):
    surf.blit(font.render(f'{lbl}: {val}%', True, col), (x, y))
    pygame.draw.rect(surf, (186, 170, 140), (x, y + 22, w, 9), border_radius=5)
    pygame.draw.rect(surf, col, (x, y + 22, int(w * val / 100), 9), border_radius=5)

def draw_relations(view, surf, state, mx, my):
    npcs = [c for c in state.chars if c != 'Rodion Raskolnikov']
    met = set(getattr(state, 'met_npcs', [])); rels = getattr(state, 'relations', {})
    cur = npcs[min(view.sel_npc, len(npcs) - 1)]; known = cur in met
    if known:
        info = rels.get(cur, {'fam': 15, 'susp': 0, 'emo': 'neutro'}); folder = match_asset(CHARS_DIR, cur, 'razumikhin')
        spr = next((p for p in (medallion(view.res, f'personagens/{folder}/{folder}_{e}.png') for e in (info.get('emo', 'neutro'), 'neutro', 'corpo')) if p), None)
        if spr: surf.blit(spr, spr.get_rect(center=(mx + 370, my + 315)))
    px, pw = mx + 614, 330; view.npc_rects = []; yk = my + 84; start = max(0, min(view.sel_npc - 3, len(npcs) - 7))
    for idx in range(start, min(len(npcs), start + 7)):
        name = npcs[idx]; kn = name in met; sel = (idx == view.sel_npc); r = pygame.Rect(px, yk, pw, 31)
        s_r = pygame.Surface((r.w, r.h), pygame.SRCALPHA); s_r.fill((165, 138, 96, 135 if sel else 55)); surf.blit(s_r, r.topleft)
        pygame.draw.rect(surf, INK_RED if sel else (150, 130, 100), r, 2 if sel else 1, border_radius=5)
        disp = npc_label(name, state.lang == 'pt') if kn else view.i18n.t('prof.unknown')
        surf.blit(view.res.f_ui_sm.render(disp, True, INK_RED if (sel and kn) else INK), (r.x + 10, r.y + 6))
        if kn and rels.get(name, {}).get('susp', 0) > 0:
            st = view.res.f_ui_sm.render(f"{rels[name]['susp']}%", True, INK_RED); surf.blit(st, (r.right - st.get_width() - 10, r.y + 6))
        view.npc_rects.append((idx, r)); yk += 35
    if not known:
        for i, l in enumerate(wrap_text(view.i18n.t('prof.unknown_desc'), view.res.f_italic, pw)):
            surf.blit(view.res.f_italic.render(l, True, INK), (px, yk + 16 + i * 24))
        return
    info = rels.get(cur, {'fam': 15, 'susp': 0, 'emo': 'neutro'})
    draw_bar(surf, view.res.f_ui_sm, px, yk + 6, pw, view.i18n.t('prof.fam'), info.get('fam', 15), (28, 122, 64))
    draw_bar(surf, view.res.f_ui_sm, px, yk + 46, pw, view.i18n.t('prof.susp'), info.get('susp', 0), INK_RED)
    bio_k = 'bio.' + match_asset(CHARS_DIR, cur, 'razumikhin'); yt = yk + 88
    for l in wrap_text(view.i18n.t(bio_k), view.res.f_italic, pw)[:3]: surf.blit(view.res.f_italic.render(l, True, INK), (px, yt)); yt += 22

def draw_places(view, surf, state, mx, my):
    pt = (state.lang == 'pt'); locs = list(state.locs.keys()); known = getattr(state, 'known_locs', {state.location})
    cur = locs[min(view.sel_loc, len(locs) - 1)]; is_kn = (cur in known)
    if is_kn:
        sc = medallion(view.res, f"cenarios/{match_asset(SCENES, cur, 'bg_garret.png')}")
        if sc: surf.blit(sc, sc.get_rect(center=(mx + 370, my + 315)))
    px, pw = mx + 614, 330; view.loc_rects = []; yk = my + 84; start = max(0, min(view.sel_loc - 3, len(locs) - 7))
    for idx in range(start, min(len(locs), start + 7)):
        lname = locs[idx]; kn = lname in known; sel = (idx == view.sel_loc); r = pygame.Rect(px, yk, pw, 30)
        s_r = pygame.Surface((r.w, r.h), pygame.SRCALPHA); s_r.fill((165, 138, 96, 135 if sel else 55)); surf.blit(s_r, r.topleft)
        pygame.draw.rect(surf, INK_RED if sel else (150, 130, 100), r, 2 if sel else 1, border_radius=5)
        disp = loc_label(lname, pt) if kn else view.i18n.t('prof.loc_unknown')
        surf.blit(view.res.f_ui_sm.render(disp, True, INK_RED if (sel and kn) else INK), (r.x + 10, r.y + 6))
        view.loc_rects.append((idx, r)); yk += 34
    score, verdict, _ = canon_report(state)
    draw_bar(surf, view.res.f_ui_sm, px, yk + 6, pw, 'FIDELIDADE AO ROMANCE' if pt else 'CANON ALIGNMENT', score, (28, 84, 152))
    surf.blit(view.res.f_italic.render(verdict, True, INK_RED), (px, yk + 42))
    desc = state.locs[cur].get('description', '') if is_kn else view.i18n.t('prof.loc_unknown_desc'); yt = yk + 70
    for l in wrap_text(desc, view.res.f_italic, pw)[:3]: surf.blit(view.res.f_italic.render(l, True, INK), (px, yt)); yt += 21