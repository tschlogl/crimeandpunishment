import pygame
from ui_widgets import C_GOLD, Button, wrap_text, draw_panel
from profile_view import CloseSeal
from manuscript import get_epigraph

INK, INK_RED, PAGE = (38, 26, 18), (138, 34, 30), (232, 220, 194)
EMO_MAP = {'pride':'raiva','rationalism':'neutro','empathy':'aliviado','guilt':'triste','paranoia':'desconfiado'}

class JournalView:
    def __init__(self, res, i18n):
        self.res, self.i18n, self.btn_close, self.btn_mode, self.btn_export, self.scroll, self.book_mode = res, i18n, None, None, None, 0, False
    def draw(self, surf, state, mpos):
        w, h = surf.get_size(); s = pygame.Surface((w, h), pygame.SRCALPHA); s.fill((10,9,8,225)); surf.blit(s, (0,0))
        bx, by, bw, bh = 74, 68, w - 148, h - 100; bg = self.res.image('ui/bg_livro_aberto.png', (bw, bh))
        if bg: surf.blit(bg, (bx, by)); pygame.draw.rect(surf, C_GOLD, (bx, by, bw, bh), 1, border_radius=12)
        else: draw_panel(surf, (bx, by, bw, bh), (48, 28, 20, 255)); pygame.draw.rect(surf, PAGE, (bx+18, by+16, bw-36, bh-32), border_radius=8)
        lx, rx, pw_pg, py, ph = (bx + 242, bx + 588, 302, by + 84, bh - 150) if bg else (bx + 46, bx + bw // 2 + 28, (bw - 36) // 2 - 58, by + 34, bh - 64)
        pt = (state.lang == 'pt'); hdr = ('MANUSCRITO' if pt else 'MANUSCRIPT') if self.book_mode else self.i18n.t('jrn.title')
        surf.blit(self.res.f_title.render(hdr, True, INK), (lx, py))
        surf.blit(self.res.f_italic.render(f'Day {state.day} - {state.date_str().replace(chr(8226), "-")}', True, INK_RED), (lx, py + 34))
        traits = getattr(state, 'traits', {'rationalism':50}); dom = max(traits, key=traits.get)
        art = self.res.image(f'personagens/raskolnikov/raskolnikov_sem_chapeu_{EMO_MAP.get(dom,"neutro")}.png', (155, 200), True)
        if art: surf.blit(art, art.get_rect(midbottom=(lx + 80, py + 272)))
        for i, txt in enumerate([self.i18n.t(f'prof.arch_{dom}'), state.location, f'{self.i18n.t("jrn.folio")}: {len(getattr(state,"chronicle",state.journal))}']):
            for j, l in enumerate(wrap_text(txt, self.res.f_italic, pw_pg - 165)[:2]):
                surf.blit(self.res.f_italic.render(l, True, INK if i else INK_RED), (lx + 166, py + 82 + i * 56 + j * 22))
        yq = py + 288
        for ql in wrap_text(self.i18n.t(f'jrn.quote_{dom}'), self.res.f_italic, pw_pg)[:4]:
            surf.blit(self.res.f_italic.render(ql, True, (78, 56, 38)), (lx, yq)); yq += 24
        m_lbl = ('DIÁRIO' if pt else 'DIARY') if self.book_mode else ('MANUSCRITO' if pt else 'MANUSCRIPT')
        e_lbl = 'EXPORTAR' if pt else 'EXPORT'
        self.btn_mode = Button((rx, py - 4, 134, 32), m_lbl, self.res.f_ui_sm, fg=C_GOLD, align='center')
        self.btn_export = Button((rx + 142, py - 4, 118, 32), e_lbl, self.res.f_ui_sm, fg=C_GOLD, align='center')
        self.btn_close = CloseSeal((bx + bw - 54, by + 16, 36, 36), self.res.f_sub, INK_RED, (242, 226, 198))
        self.btn_mode.draw(surf, mpos); self.btn_export.draw(surf, mpos); self.btn_close.draw(surf, mpos)
        lines = []
        if self.book_mode:
            cur_d = None
            for it in getattr(state, 'chronicle', []):
                if it.get('day') != cur_d:
                    cur_d = it.get('day', 1); lines.append((True, f'--- Chapter {cur_d} ---'))
                    for l in wrap_text(f'"{get_epigraph(cur_d, state.lang)}"', self.res.f_italic, pw_pg): lines.append((False, l))
                who, tx = it.get('who', ''), it.get('txt', ''); pref = '' if who == 'NARRATOR' else f'{who}: - '
                for i_l, l in enumerate(wrap_text(pref + tx, self.res.f_italic, pw_pg)): lines.append((i_l == 0 and who != 'NARRATOR', l))
        else:
            for entry in reversed(state.journal):
                for i_l, l in enumerate(wrap_text(entry.replace(chr(8226), '-'), self.res.f_italic, pw_pg)): lines.append((i_l == 0, l))
                lines.append((False, ''))
        max_sc = max(0, len(lines) - 13); self.scroll = max(0, min(self.scroll, max_sc)); yf = py + 42
        for is_hdr, l in lines[self.scroll : self.scroll + 13]:
            if l: surf.blit(self.res.f_italic.render(l, True, INK_RED if is_hdr else INK), (rx, yf))
            yf += 27
        pg = self.res.f_italic.render(f'{self.scroll // 13 + 1}/{max(1, (len(lines) + 12) // 13)}', True, (115, 92, 68))
        surf.blit(pg, (rx + pw_pg - pg.get_width(), py + ph - 12))
