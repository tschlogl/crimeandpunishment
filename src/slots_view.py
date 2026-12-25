"""Tela de jornadas salvas: automatico, inicio do dia, jornada anterior e seis lugares para salvar a mao."""
import datetime, pygame
from game_state import GameState, SCENES, match_asset, loc_label
from save_system import SAVE_PATH, SLOTS, read_save, save_game, load_game, backup_save
from ornament import frame, plate
from old_photo import cached
from ui_widgets import C_GOLD, C_TEXT, C_MUTED, C_SUSP, C_REDEMP, draw_panel
from profile_view import CloseSeal

W, H = 1280, 720
TURN = (('Manhã', 'Morning'), ('Tarde', 'Afternoon'), ('Entardecer', 'Evening'), ('Noite', 'Night'))
FIXED = {'auto': ('Automático', 'Autosave'), 'dawn': ('Início do dia', 'Start of the day'), 'prev': ('Jornada anterior', 'Previous journey')}


def title(k, pt): return FIXED[k][0 if pt else 1] if k in FIXED else (f'Jornada {k}' if pt else f'Journey {k}')


class SlotsView:
    def __init__(self, res, i18n): self.res, self.i18n, self.kind, self.back, self.cards, self.btn_close, self.info = res, i18n, 'load', 'MENU', [], None, {}

    def open(self, kind, back):
        self.kind, self.back = kind, back; self.info = {}
        for k, p in SLOTS.items():
            d = read_save(p); self.info[k] = (d, datetime.datetime.fromtimestamp(p.stat().st_mtime).strftime('%d/%m %H:%M')) if d else (('BAD', '') if p.exists() else None)

    def draw(self, surf, mpos):
        pt = self.i18n.lang == 'pt'; f = self.res; s = pygame.Surface((W, H), pygame.SRCALPHA); s.fill((10, 9, 8, 228)); surf.blit(s, (0, 0)); draw_panel(surf, (60, 28, W - 120, H - 56), (22, 19, 16, 252)); frame(surf, (60, 28, W - 120, H - 56))
        surf.blit(f.f_title.render(('CARREGAR JOGO' if pt else 'LOAD GAME') if self.kind == 'load' else ('SALVAR JOGO' if pt else 'SAVE GAME'), True, C_GOLD), (92, 46))
        tip = ('O jogo salva sozinho a cada conversa, viagem e período.' if pt else 'The game saves by itself after every talk, trip and period.'); t = f.f_italic.render(tip, True, C_MUTED); surf.blit(t, (W - 150 - t.get_width(), 54))
        self.btn_close = CloseSeal((W - 118, 46, 36, 36), f.f_sub, (34, 26, 22), (175, 145, 95)); self.btn_close.draw(surf, mpos); self.cards = []
        for i, k in enumerate(SLOTS): self._card(surf, k, pygame.Rect(92 + (i % 3) * 368, 100 + (i // 3) * 192, 356, 180), mpos, pt)

    def _thumb(self, loc):
        n = match_asset(SCENES, loc, 'bg_garret.png'); return cached(('slot', n), lambda: pygame.transform.smoothscale(pygame.image.load(str(self.res.path('cenarios/' + n))).convert(), (150, 84)))

    def _card(self, surf, k, r, mpos, pt):
        f, inf = self.res, self.info.get(k); usable = bool(inf and inf[0] != 'BAD') if self.kind == 'load' else k not in FIXED; hov = usable and r.collidepoint(mpos); plate(surf, r, hov)
        surf.blit(f.f_text.render(title(k, pt), True, C_GOLD if usable else C_MUTED), (r.x + 16, r.y + 8)); self.cards.append((k, r, usable))
        if not inf or inf[0] == 'BAD':
            txt = ('Vazio' if pt else 'Empty') if not inf else ('Arquivo danificado' if pt else 'Damaged file'); t = f.f_italic.render(txt, True, C_MUTED if not inf else C_SUSP); surf.blit(t, t.get_rect(center=(r.centerx, r.centery + 14))); return
        d, when = inf; loc = d.get('location', ''); im = self._thumb(loc); surf.blit(im, (r.x + 16, r.y + 44)); pygame.draw.rect(surf, (120, 98, 56), (r.x + 16, r.y + 44, 150, 84), 1); t = f.f_ui_sm.render(when, True, C_MUTED); surf.blit(t, (r.right - 16 - t.get_width(), r.y + 14))
        x = r.x + 180; turn = TURN[min(3, d.get('turn_idx', 0))][0 if pt else 1]; surf.blit(f.f_sub.render(f"{'Dia' if pt else 'Day'} {d.get('day', 1)}, {turn}", True, C_TEXT), (x, r.y + 42))
        for j, (lb, v, c) in enumerate(((self.i18n.t('hud.suspicion').title(), d.get('suspicion', 0), C_SUSP), (self.i18n.t('hud.redemption').title(), d.get('redemption', 0), C_REDEMP), ('Rublos' if pt else 'Rubles', d.get('rubles', 0), C_GOLD))): surf.blit(f.f_ui_sm.render(f"{lb}: {v}{'%' if j < 2 else ''}", True, c), (x, r.y + 66 + j * 20))
        surf.blit(f.f_ui_sm.render(loc_label(loc, pt), True, C_TEXT), (r.x + 16, r.y + 138))


def _load(g, k):
    from game_actions import refresh_env
    st = GameState(g.i18n.lang)
    if not load_game(st, SLOTS[k]): g.notify('O arquivo salvo está danificado.' if g.i18n.lang == 'pt' else 'The save file is damaged.'); return
    if k != 'auto': backup_save()
    g.dia_token += 1; g.v_dia.waiting = False; g.v_srch.run = None; g.state = st; st.load_lang(g.i18n.lang); g.mode = 'EXP'; refresh_env(g, True)
    if g.mode == 'EXP': save_game(st)


def _save(g, k):
    save_game(g.state, SLOTS[k]); g.res.play_sfx('sfx_campainha'); g.notify(('Salvo em: ' if g.i18n.lang == 'pt' else 'Saved to: ') + title(k, g.i18n.lang == 'pt') + '.'); g.v_slots.open('save', g.v_slots.back)


def handle(g, ev):
    v = g.v_slots; pt = g.i18n.lang == 'pt'
    if (v.btn_close and v.btn_close.clicked(ev)) or (ev.type == pygame.KEYDOWN and ev.key == pygame.K_ESCAPE): g.mode = v.back; return
    k = next((k for k, r, ok in v.cards if ok and ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1 and r.collidepoint(ev.pos)), None)
    if not k: return
    if v.kind == 'save':
        if v.info.get(k): g.ask('Substituir esta jornada?' if pt else 'Replace this journey?', f'{title(k, pt)} será trocada pelo momento atual. Não há como desfazer.' if pt else f'{title(k, pt)} will be replaced by the present moment. This cannot be undone.', 'SUBSTITUIR' if pt else 'REPLACE', lambda: _save(g, k))
        else: _save(g, k)
    elif g.state: g.ask('Carregar esta jornada?' if pt else 'Load this journey?', 'O momento atual fica guardado em "Jornada anterior".' if pt else 'The present moment is kept under "Previous journey".', 'CARREGAR' if pt else 'LOAD', lambda: _load(g, k))
    else: _load(g, k)
