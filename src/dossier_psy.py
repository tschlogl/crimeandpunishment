"""Paginas do dossie sobre a mente: tracos que disputam espaco, pericias compradas com pontos e os destinos possiveis."""
import math, pygame
import skills
from canon_tracker import canon_checks, canon_report
from dossier_rel import INK, INK_RED
from ornament import plate, leather, BRASS, BRASS_HI
from psyche import CAP, grip
from ui_widgets import C_GOLD, C_TEXT, C_MUTED, Button, wrap_text

TRAITS = [('pride', (160, 34, 34), 'raiva'), ('rationalism', (26, 74, 134), 'neutro'), ('empathy', (26, 104, 56), 'aliviado'), ('guilt', (102, 42, 132), 'triste'), ('paranoia', (150, 80, 16), 'desconfiado')]
ABOUT = {'pride': ('Falas de desafio. Empurra Culpa e Empatia para baixo. Acima de 85% você não consegue confessar.', 'Defiant lines. Pushes Guilt and Empathy down. Above 85% you cannot confess.'),
         'rationalism': ('Falas lógicas. Acalma a Paranoia. Com 80%, conversas mais longas e metade da suspeita diante da lei.', 'Logical lines. Calms Paranoia. At 80%, longer talks and half the suspicion before the law.'),
         'empathy': ('Falas de cuidado. Quebra o Orgulho. Com 80%, os vínculos crescem mais e ninguém o abandona.', 'Caring lines. Breaks Pride. At 80%, bonds grow more and no one walks out on you.'),
         'guilt': ('Falas de remorso. Derruba o Orgulho. Com 80%, abre a confissão e aumenta a redenção.', 'Remorseful lines. Topples Pride. At 80%, opens confession and raises redemption.'),
         'paranoia': ('Falas na defensiva. Corrói a razão e alimenta o pavor. Com 80%, você percebe armadilhas e se expõe menos.', 'Guarded lines. Erodes reason and feeds dread. At 80%, you sense traps and expose yourself less.')}


def para(surf, font, txt, x, y, w, col, step=21, cap=9):
    for l in wrap_text(txt, font, w)[:cap]: surf.blit(font.render(l, True, col), (x, y)); y += step
    return y


def heading(surf, font, txt, x, y, w, col=INK_RED):
    s = font.render(txt, True, col); surf.blit(s, (x, y)); yy = y + s.get_height() // 2 + 2; pygame.draw.line(surf, (150, 124, 88), (x + s.get_width() + 10, yy), (x + w, yy), 1); return y + s.get_height() + 1


def plaque(surf, font, txt, cx, y):
    s = font.render(txt, True, C_GOLD); r = pygame.Rect(0, 0, s.get_width() + 56, 40); r.midtop = (cx, y); plate(surf, r); surf.blit(s, s.get_rect(center=r.center))


def draw_psyche(v, surf, state, mx, my, mpos):
    pt = state.lang == 'pt'; f = v.res; t = state.traits; dom, n = grip(state); plaque(surf, f.f_italic, v.i18n.t(f'prof.arch_{dom}'), mx + 370, my + 508)
    cx, cy, rad = mx + 778, my + 200, 80; an = [-math.pi / 2 + i * 2 * math.pi / 5 for i in range(5)]; pos = lambda i, k: (cx + rad * k * math.cos(an[i]), cy + rad * k * math.sin(an[i]))
    for k in (0.25, 0.5, 0.75, 1.0): pygame.draw.aalines(surf, (128, 104, 74), True, [pos(i, k) for i in range(5)])
    for i in range(5): pygame.draw.aaline(surf, (128, 104, 74), (cx, cy), pos(i, 1))
    pts = [pos(i, max(0.08, t[k] / 100)) for i, (k, _, _) in enumerate(TRAITS)]; ly = pygame.Surface(surf.get_size(), pygame.SRCALPHA)
    for i in range(5): pygame.draw.polygon(ly, (*TRAITS[i][1], 92), [(cx, cy), pts[i], pts[(i + 1) % 5]])
    surf.blit(ly, (0, 0)); pygame.draw.aalines(surf, INK, True, pts); hov = None
    for i, (k, col, _) in enumerate(TRAITS):
        s = f.f_sub.render(f"{v.i18n.t(f'prof.{k}').split('&')[0].strip().title()} {t[k]}%", True, col); c, sn = math.cos(an[i]), math.sin(an[i]); r = s.get_rect()
        if abs(c) < 0.2: r.midbottom = (cx, cy - rad - 4)
        elif sn < 0: r.midtop = (cx + (rad + 26) * c, cy + rad * sn - 26)
        else: r.midtop = (cx + (rad + 26) * c, cy + rad * sn + 6)
        r.x = max(mx + 612, min(mx + 944 - r.w, r.x)); surf.blit(s, r); pygame.draw.circle(surf, col, pts[i], 5); pygame.draw.circle(surf, INK, pts[i], 5, 1)
        if r.inflate(10, 6).collidepoint(mpos) or math.hypot(mpos[0] - pts[i][0], mpos[1] - pts[i][1]) < 12: hov = k; pygame.draw.line(surf, col, (r.x, r.bottom), (r.right, r.bottom), 1)
    k = hov or dom; x, w = mx + 614, 330; name = v.i18n.t(f'prof.{k}').split('&')[0].strip().title(); lead = ('Voz dominante: ' if pt else 'Ruling voice: ') if k == dom else ''
    y = heading(surf, f.f_text, lead + name, x, my + 322, w, next(c for a, c, _ in TRAITS if a == k)); y = para(surf, f.f_sub, ABOUT[k][0 if pt else 1], x, y, w, INK, 22)
    if k == dom and n: y = para(surf, f.f_sub, f"Agora ela ocupa {n} das 4 falas que você pode dizer." if pt else f'Right now it fills {n} of the 4 lines you can say.', x, y + 4, w, INK_RED, 22)
    para(surf, f.f_italic, f'Os traços disputam a mesma mente: subir um derruba os opostos, e a soma ({sum(t.values())}) nunca passa de {CAP}.' if pt else f'The traits fight for one mind: raising one topples its opposites, and the sum ({sum(t.values())}) never exceeds {CAP}.', x, my + 470, w, (92, 66, 42), 21, 3)


def draw_skills(v, surf, state, mx, my, mpos):
    pt = state.lang == 'pt'; i = 0 if pt else 1; f = v.res; x, w = mx + 614, 330; v.buys = []; p = state.points
    plaque(surf, f.f_italic, (f'{p} ponto{"s" if p != 1 else ""} para gastar' if pt else f'{p} point{"s" if p != 1 else ""} to spend'), mx + 370, my + 508)
    y = para(surf, f.f_italic, 'Lucidez vem do que você vive: passos do dia, noites, pistas e falas convincentes. Cada 100 vira um ponto.' if pt else 'Lucidity comes from what you live through: daily steps, nights, clues and convincing lines. Every 100 becomes a point.', x, my + 98, w, INK, 20, 4)
    pygame.draw.rect(surf, (178, 158, 124), (x, y + 6, w, 8)); pygame.draw.rect(surf, (150, 108, 36), (x, y + 6, int(w * state.insight / skills.STEP), 8)); pygame.draw.rect(surf, INK, (x, y + 6, w, 8), 1); y += 22
    for k in skills.ORDER:
        lv = skills.level(state, k); surf.blit(f.f_text.render(skills.NAMES[k][i], True, INK_RED), (x, y))
        for q in range(skills.TOP):
            c = (x + 136 + q * 17, y + 15); d = [(c[0], c[1] - 7), (c[0] + 6, c[1]), (c[0], c[1] + 7), (c[0] - 6, c[1])]
            if q < lv: pygame.draw.polygon(surf, (150, 108, 36), d)
            pygame.draw.polygon(surf, INK, d, 1)
        if lv < skills.TOP:
            b = Button((x + w - 98, y + 1, 98, 28), (f'+1 ({skills.price(state, k)} pt)'), f.f_ui_sm, fg=C_GOLD if skills.can_buy(state, k) else C_MUTED, align='center'); b.draw(surf, mpos); v.buys.append((k, b))
        y = para(surf, f.f_ui_sm, skills.TEXT[k][i], x, y + 31, w, INK, 18, 3) + 6


def mark(surf, ok, x, y):
    c = (26, 104, 56) if ok else (128, 100, 70)
    if ok: pygame.draw.lines(surf, c, False, [(x, y + 10), (x + 4, y + 15), (x + 12, y + 4)], 3)
    else: pygame.draw.circle(surf, c, (x + 6, y + 10), 5, 1)


def draw_fate(v, surf, state, mx, my, mpos):
    pt = state.lang == 'pt'; f = v.res; x, w = mx + 614, 330; t = state.traits; L = lambda a, b: a if pt else b; bond = state.rel_stat
    day6 = (state.day >= 6, L(f'Dia 6 em diante (hoje: {state.day})', f'Day 6 onward (today: {state.day})'))
    groups = [(L('Confissão pública', 'Public confession'), L('Na praça, na delegacia ou com Sônia.', 'In the square, at the station or with Sonya.'),
               [day6, (t['pride'] <= 85, L(f"Orgulho até 85% (agora {t['pride']}%)", f"Pride up to 85% (now {t['pride']}%)")),
                (state.redemption >= 75, L(f'Redenção 75% (agora {state.redemption}%)', f'Redemption 75% (now {state.redemption}%)')), (t['guilt'] >= 80, L(f"Culpa 80% (agora {t['guilt']}%)", f"Guilt 80% (now {t['guilt']}%)"))]),
              (L('Pacto com Porfíri', 'Pact with Porfiry'), L('Proponha a ele, numa conversa.', 'Offer it to him, in conversation.'),
               [day6, (bond('Porfiry') >= 75, L(f"Vínculo 75% (agora {bond('Porfiry')}%)", f"Bond 75% (now {bond('Porfiry')}%)")), (bond('Porfiry', 'susp') <= 45, L(f"Desconfiança dele até 45% (agora {bond('Porfiry', 'susp')}%)", f"His distrust up to 45% (now {bond('Porfiry', 'susp')}%)"))])]
    y = my + 94
    for title, sub, rows in groups:
        y = heading(surf, f.f_text, title, x, y, w); y = para(surf, f.f_italic, sub, x, y, w, INK, 21)
        for ok, txt in rows: mark(surf, ok, x + 2, y); surf.blit(f.f_sub.render(txt, True, INK), (x + 24, y - 1)); y += 23
        if rows is groups[0][2]: y = para(surf, f.f_ui_sm, L('Com 70% de vínculo com Sônia, bastam 60% de redenção e de culpa. Com 100% de redenção, a culpa não conta. No dia 7, basta ter contado a verdade a ela.', 'With a 70% bond with Sonya, 60% redemption and guilt are enough. At 100% redemption, guilt does not matter. On day 7, having told her the truth is enough.'), x, y, w, (92, 66, 42), 18)
        y += 8
    y = heading(surf, f.f_text, L('Captura', 'Arrest'), x, y, w); para(surf, f.f_sub, L(f'Se a suspeita chegar a 100% (agora {state.suspicion}%) ou o sétimo dia acabar sem decisão.', f'If suspicion reaches 100% (now {state.suspicion}%) or the seventh day ends undecided.'), x, y, w, INK, 21)
    sc, verdict, _ = canon_report(state); lx, ly, lw = mx + 176, my + 88, 384; surf.blit(leather(lw, 456, (26, 20, 16, 238), 10), (lx, ly)); pygame.draw.rect(surf, BRASS, (lx + 5, ly + 5, lw - 10, 446), 1)
    s = f.f_title.render(L(f'Cânone: {sc}%', f'Canon: {sc}%'), True, C_GOLD); surf.blit(s, s.get_rect(midtop=(lx + lw // 2, ly + 14))); s = f.f_italic.render(verdict, True, BRASS_HI); surf.blit(s, s.get_rect(midtop=(lx + lw // 2, ly + 52)))
    y = para(surf, f.f_ui_sm, L('Mede o quanto a sua história segue a do livro. Não muda o final nem a dificuldade: aparece no conto e, a partir de 75%, vale uma conquista.', 'Measures how closely your story follows the book. It changes neither ending nor difficulty: it shows in your tale and, from 75%, earns an achievement.'), lx + 22, ly + 86, lw - 44, C_TEXT, 20, 5) + 10
    for ok, txt in canon_checks(state):
        if ok: pygame.draw.lines(surf, (120, 206, 140), False, [(lx + 24, y + 10), (lx + 28, y + 15), (lx + 36, y + 4)], 2)
        else: pygame.draw.circle(surf, C_MUTED, (lx + 30, y + 10), 5, 1)
        y = para(surf, f.f_ui_sm, txt, lx + 48, y, lw - 70, C_TEXT if ok else C_MUTED, 18, 2) + 4
